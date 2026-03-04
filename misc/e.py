#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/11/28 09:21:17
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : e.py
@Software: PyCharm
"""


import re
from datetime import datetime
from io import BytesIO

import numpy as np
import pandas as pd
from django import forms
from adrf.views import APIView as AsyncAPIView
from adrf.requests import AsyncRequest
import os
from django.http import FileResponse
import aiofiles
from openpyxl.styles import Alignment
from service.Response import DiyResponse, Code, Status
from toolbox import settings

pattern_dbCrdtFlg = re.compile(r'dbCrdtFlg=(\d+)')
pattern_status_word = re.compile(r"rvin (\w+?)\&\&")
pattern = r'(acctgScenCode in [\(（])([\d\s,，]+)([\)）])'


class ExcelUploadForm(forms.Form):
    excel_file1 = forms.FileField(label='第一个Excel文件')
    excel_file2 = forms.FileField(label='第二个Excel文件')


class AsyncExcelUploadView(AsyncAPIView):
    view_alias = "授权账务场景匹配"

    async def post(self, request: AsyncRequest):
        form = ExcelUploadForm(request.POST, request.FILES)

        if not form.is_valid():
            return DiyResponse(
                code=Code.CODE999,
                status=Status.FAILURE,
                message='表单验证失败',
                data=[]
            )
        if not os.path.exists(settings.YHJ_UPLOADED_DIR):
            os.makedirs(settings.YHJ_UPLOADED_DIR)

        file1 = request.FILES.get('excel_file1')
        file2 = request.FILES.get('excel_file2')

        results = await self.save_files_async([file1, file2])
        for result in results:
            if result.get('saved') == False:
                return DiyResponse(
                    code=Code.CODE200,
                    status=Status.SUCCESS,
                    message='文件上传失败',
                    data=results
                )
        if '状态字控制表' not in file1.name or '授权中心业务需求登记表' not in file2.name:
            return DiyResponse(
                code=Code.CODE999,
                status=Status.FAILURE,
                message='请检查文件名称是否正确或按顺序上传！',
            )
        file_path = os.path.join(settings.YHJ_UPLOADED_DIR / file1.name)
        status_data = await self.extract_status_word_data(file_path)
        result_credit, result_debit, status_list = await self.status_word_data_list(status_data)
        result = await self.filter_data_to_dicts(
            file_path=os.path.join(settings.YHJ_UPLOADED_DIR / file2.name),
            filter_column="授权点分类-性质",
            target_value="状态字类",
            output_columns=None
        )

        data_list, change_result = await self.test_and_verify(result, result_credit, result_debit, status_list)
        debit_dicts = {k: v for d in result_debit for k, v in d.items()}
        credit_dicts = {k: v for d in result_credit for k, v in d.items()}
        debit_list = []
        for status in change_result:
            if status in debit_dicts:
                scen_codes = debit_dicts[status]
                if not (len(scen_codes) == 1 and scen_codes[0] == 36):
                    scen_str = ",".join(f"{code:02}" for code in scen_codes)
                    debit_list.append({
                        '交易字段表达式-自动化': f"stStrg rvin {status}&&acctgScenCode in ({scen_str})&&dbCrdtFlg=0",
                        '检验结果': '授权规则汇总表缺少此状态字'
                    })

            if status in credit_dicts:
                scen_codes = credit_dicts[status]
                if not (len(scen_codes) == 1 and scen_codes[0] == 36):
                    scen_str = ",".join(f"{code:02}" for code in scen_codes)
                    debit_list.append({
                        '交易字段表达式-自动化': f"stStrg rvin {status}&&acctgScenCode in ({scen_str})&&dbCrdtFlg=1",
                        '检验结果': '授权规则汇总表缺少此状态字'
                    })

        data_list += debit_list
        df = pd.DataFrame(data_list)
        excel_file = BytesIO()
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='授权规则汇总表')
            workbook = writer.book
            worksheet = writer.sheets['授权规则汇总表']
            for row in worksheet.iter_rows(min_row=1, max_row=worksheet.max_row,
                                           min_col=1, max_col=worksheet.max_column):
                for cell in row:
                    cell.alignment = Alignment(wrap_text=True,
                                               vertical=cell.alignment.vertical,
                                               horizontal=cell.alignment.horizontal)

        excel_file.seek(0)
        current_time = datetime.now().strftime("%Y%m%d%H%M%S")
        file_name = f"{current_time}.xlsx"
        response = FileResponse(
            excel_file,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            filename=file_name
        )
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'

        return response

    async def save_files_async(self, files):
        results = []
        for file in files:
            result = await self.save_file_async(file)
            results.append(result)
        return results

    async def save_file_async(self, file):
        if not file:
            return {'name': None, 'saved': False, 'message': '文件为空'}
        file_path = os.path.join(settings.YHJ_UPLOADED_DIR, file.name)
        if os.path.exists(file_path):
            return {
                'name': file.name,
                'saved': True,
                'message': '文件已存在，未重新保存'
            }
        try:
            async with aiofiles.open(file_path, 'wb') as f:
                for chunk in file.chunks():
                    await f.write(chunk)
            return {
                'name': file.name,
                'saved': True,
                'message': '文件保存成功',
                'path': file_path
            }
        except Exception as e:
            return {
                'name': file.name,
                'saved': False,
                'message': f'保存文件时出错: {str(e)}'
            }

    async def test_and_status(self, result, status_list):
        verify_list = []
        for excel_data in result:
            expr = re.sub(pattern, replace_sorted, safe_get_str(excel_data, '交易字段表达式'))
            status_match = pattern_status_word.search(expr)
            value_status = status_match.group(1) if status_match else None
            verify_list.append(value_status)
        change_result = [item for item in status_list if item not in set(verify_list)]
        return change_result

    async def test_and_verify(self, result, result_credit, result_debit, status_list):
        verify_list = []
        for excel_data in result:
            raw = excel_data.get('交易字段表达式', '')
            print(f"值: {raw} | 类型: {type(raw)}")
            expr = re.sub(pattern, replace_sorted, safe_get_str(excel_data, '交易字段表达式'))
            db_match = pattern_dbCrdtFlg.search(expr)
            value_regex = db_match.group(1) if db_match else None
            status_match = pattern_status_word.search(expr)
            value_status = status_match.group(1) if status_match else None
            verify_list.append(value_status)
            if value_regex is not None and value_status is not None:
                is_credit = int(value_regex) == 1
                source_list = result_credit if is_credit else result_debit
                matched = next((item for item in source_list if str(value_status) in item), None)
                if matched:
                    scen_codes = matched[str(value_status)]
                    scen_str = ",".join(f"{code:02}" for code in scen_codes)
                    flg_val = "1" if is_credit else "0"
                    new_expr = re.sub(pattern, replace_sorted,
                                      f"stStrg rvin {value_status}&&acctgScenCode in ({scen_str})&&dbCrdtFlg={flg_val}")
                    excel_data['交易字段表达式-自动化'] = new_expr
                    excel_data['检验结果'] = '验证通过' if new_expr == expr else '验证不通过'
                else:
                    excel_data['检验结果'] = '状态字控制表不存在此状态字'
            else:
                excel_data['检验结果'] = '状态字控制表不存在此状态字'
        return result, [item for item in status_list if item not in set(verify_list)]

    async def status_word_data_list(self, status_data):
        result_credit = []
        result_debit = []
        status_list = []
        for data in status_data:
            credit_nums = []
            debit_nums = []
            status_word = data.get('status_word')
            status_list.append(status_word)
            for key in data.get('data'):
                num_match = re.search(r'[（(](\d+)[)）]', key)
                if num_match:
                    num = int(num_match.group(1))
                    if key.endswith('.1'):
                        credit_nums.append(num)
                    else:
                        debit_nums.append(num)
            if credit_nums:
                credit_entry = {status_word: credit_nums}
                result_credit.append(credit_entry)
            if debit_nums:
                debit_entry = {status_word: debit_nums}
                result_debit.append(debit_entry)

        return result_credit, result_debit, status_list

    async def clean_text(self, text):
        """清除文本中的换行符和多余空格"""
        if pd.isna(text):
            return ""
        text = str(text)
        text = text.replace('\n', ' ').replace('\r', ' ').replace('<br/>', ' ')
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    async def extract_status_word_data(self, file_path, symbols=['◎']):
        df = pd.read_excel(file_path, sheet_name='状态字控制表', header=[1, 2])
        # 获取状态字编号列（二级表头的第一列)
        new_columns = []
        for col in df.columns:
            if isinstance(col, tuple):
                cleaned_col = (await self.clean_text(col[0]), await self.clean_text(col[1]))
                new_columns.append(cleaned_col)
            else:
                new_columns.append(await self.clean_text(col))
        df.columns = pd.MultiIndex.from_tuples(new_columns)
        status_word_col = df.columns[3]
        results = []
        for idx, row in df.iterrows():
            status_word = row[status_word_col]
            if pd.isna(status_word):
                continue
            row_data = {}
            for col in df.columns[1:]:
                value = row[col]
                if value in symbols:
                    level1 = col[0]  # 主业务类型
                    level2 = col[1]  # 借贷方向
                    if '是否允许开户' not in level1:
                        key = f"{level1} - {level2}"
                        row_data[key] = value
            if row_data:
                results.append({
                    "status_word": status_word,
                    "data": row_data
                })

        return results

    async def filter_data_to_dicts(self, file_path, filter_column, target_value, output_columns=None):
        """
        将指定列匹配目标值的数据行转换为字典列表

        参数:
        file_path: str - 数据文件路径（支持.csv/.xlsx/.xls/.json）
        filter_column: str - 需要筛选的列名
        target_value: any - 要匹配的筛选值
        output_columns: list - 需要包含的列（None表示所有列）

        返回:
        list - 包含符合条件记录的字典列表
        """
        # 根据文件扩展名选择读取方式
        file_ext = file_path.split('.')[-1].lower()

        try:
            if file_ext in ['csv']:
                df = pd.read_csv(file_path)
            elif file_ext in ['xlsx', 'xls']:
                df = pd.read_excel(file_path, sheet_name='授权规则汇总表')
                df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
            elif file_ext in ['json']:
                df = pd.read_json(file_path)
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}")
            # 检查列是否存在
            if filter_column not in df.columns:
                raise KeyError(f"列 '{filter_column}' 不存在于数据文件中")
                # 筛选数据
            filtered_df = df[df[filter_column] == target_value]
            # 选择输出列
            if output_columns:
                missing_cols = [col for col in output_columns if col not in df.columns]
                if missing_cols:
                    raise KeyError(f"输出列不存在: {', '.join(missing_cols)}")
                filtered_df = filtered_df[output_columns]
            # 转换为字典列表
            return filtered_df.to_dict(orient='records')

        except Exception as e:
            # 封装异常处理
            print(f"数据处理失败: {str(e)}")
            return []


def replace_sorted(match):
    inner_str = match.group(2)
    # 将所有中文逗号替换为英文逗号，再按英文逗号分割
    normalized_str = inner_str.replace('，', ',')  # 替换中文逗号
    numbers = [num.strip() for num in normalized_str.split(',')]
    sorted_numbers = sorted(map(int, numbers))
    sorted_str = ','.join(map(str, sorted_numbers))  # 确保输出用英文逗号
    return match.group(1) + sorted_str + match.group(3)


# 创建保护函数
def safe_get_str(data, key, default=''):
    value = data.get(key, default)
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return default
    return str(value) if not isinstance(value, str) else value