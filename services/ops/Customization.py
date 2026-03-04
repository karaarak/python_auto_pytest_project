#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:12:03
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : Customization.py
@Software: PyCharm
"""
import ast
import json
import os
from typing import Tuple, Dict, Union

from common.FileUtils import FileUtils
from common.decorator.BlockUtils import singleton
from config.Configure import Path


@singleton
class AllureCustomization(object):

    def __init__(self, taskip: str, taskid: str, tasknm: str, environment: dict, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.taskip: str = taskip
        self.taskid: str = taskid
        self.tasknm: str = tasknm
        self.environment: Dict[str, str] = environment
        self.last_build_name, self.last_build_data = self.get_directory_details()

    def get_directory_details(self) -> Tuple:
        """
        获取allure-report当前共计构建次数 和 上一次构建记录
        :return:
        """
        if not os.path.exists(Path.OUTPUT_REPORTS_HTML_PATH):
            FileUtils.create_directory(Path.OUTPUT_REPORTS_HTML_PATH)

        # 获取当前构建的所有HTML报告并排序
        current_directory_name: str = self.taskid + "-" + self.tasknm
        all_allure_report_directory: list = os.listdir(Path.OUTPUT_REPORTS_HTML_PATH)
        if not all_allure_report_directory:
            return current_directory_name, None

        # 排序
        all_allure_report_directory.sort(key=lambda item: int(item.split("-")[0]))

        # 检查最后一次生成的目录是否为空
        last_directory_name: str = str(all_allure_report_directory[-1])
        if not os.listdir(os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, last_directory_name)):
            FileUtils.delete_directory(path=os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, last_directory_name))
            FileUtils.delete_directory(path=os.path.join(Path.OUTPUT_REPORTS_TEMP_PATH, last_directory_name))
            return current_directory_name, None

        # 获取最后一次执行的测试报告历史趋势的数据执行量
        last_history_trend_file_path = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, last_directory_name, "widgets",
            "history-trend.json")
        with open(file=last_history_trend_file_path, mode="r", encoding="UTF-8") as file:
            history_trend_data = json.load(file)

        # 将下次生成的目录序号 和 最新的历史趋势数据返回
        return current_directory_name, history_trend_data

    def modify_allure_environment(self) -> None:
        """
        通过外部数据源修改Allure报告中的环境栏目
        :return:
        """
        title_filepath: str = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name), "widgets",
            "environment.json")
        items: list = [{"name": k, "values": [v]} for k, v in self.environment.items()]
        with open(file=title_filepath, mode="w", encoding="UTF-8") as file:
            json.dump(obj=items, fp=file, ensure_ascii=False, indent=4)

    def modify_allure_title(self) -> None:
        """
        :return:
        """
        report_title_filepath: str = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name),
            "index.html")

        with open(file=report_title_filepath, mode="r+", encoding="UTF-8") as file:
            all_the_lines = file.readlines()
            file.seek(0)
            file.truncate()
            for line in all_the_lines:
                file.write(line.replace("Allure Report", self.environment["name"]))

    def modify_allure_name(self) -> None:
        """
        :return:
        """
        path: str = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name), "widgets", "summary.json")

        with open(file=path, mode="rb") as file:
            params = json.load(file)
            params["reportName"] = self.environment["name"]
            new_params = params

        with open(file=path, mode="w", encoding="UTF-8") as file:
            json.dump(obj=new_params, fp=file, ensure_ascii=False, indent=4)

    def modify_history_trend_data(self) -> None:
        """
        通过本次构建顺序号获取历史趋势数据，为当前测试报告构建跳转链接
        :return:
        """
        current_build_history_trend_file_path = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name),
            "widgets", "history-trend.json")
        project_name: str = Path.ROOT_NAME
        project_html: str = Path.OUTPUT_REPORTS_HTML_PATH.split(project_name)[-1]
        report_directory: str = project_name + project_html.replace("\\", "/")
        with open(file=current_build_history_trend_file_path, mode="r+", encoding="UTF-8") as file:
            history_trend_data = json.load(file)
            history_trend_data[0]["buildOrder"] = self.last_build_name
            history_trend_data[0]["serverUrl"] = f"http://{self.taskip}/reports/html/{str(self.last_build_name)}"
            history_trend_data[0][
                "reportUrl"] = f"http://localhost:63342/{report_directory}/{str(self.last_build_name)}/index.html"

        with open(file=current_build_history_trend_file_path, mode="w+", encoding="UTF-8") as file:
            json.dump(obj=history_trend_data, fp=file, ensure_ascii=False, indent=4)

    def merge_history_trend_file(self, data: dict) -> None:
        """
        将上次的历史趋势数据文件 和 本次的历史趋势数据文件 合并
        :param data: 最后一次构建的Allure报告中history-trend.json文件数据
        :return:
        """
        # 本次history-trend.json文件（历史趋势数据）
        new_history_trend_file = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name), "widgets",
            "history-trend.json")

        # 读取本次历史趋势数据
        with open(file=new_history_trend_file, mode="r", encoding="UTF-8") as file:
            new_history_data = ast.literal_eval(file.read())
            for i in range(len(data)):
                new_history_data.append(data[i])

        # 将合并后的数据写入本次历史趋势数据文件中
        with open(file=new_history_trend_file, mode="w", encoding="UTF-8") as file:
            json.dump(obj=new_history_data, fp=file, ensure_ascii=False, indent=4)

    @classmethod
    def merge_directory_details(self, merge_allure_report_path: str) -> str:
        # 获取当前构建的所有HTML报告并排序
        all_allure_report_directory: list = os.listdir(Path.OUTPUT_REPORTS_HTML_PATH)
        all_allure_report_directory.sort(key=int)
        if len(all_allure_report_directory) <= 1:
            return "Invalid"

        FileUtils.delete_directory(merge_allure_report_path)
        FileUtils.create_directory(merge_allure_report_path)

        allure_data_dir: str = os.path.join(merge_allure_report_path, "data")
        FileUtils.create_directory(allure_data_dir)

        for report_dir_index in all_allure_report_directory:
            source_data_dir = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(report_dir_index), "data")
            for file_name in os.listdir(source_data_dir):
                source_file = os.path.join(source_data_dir, file_name)
                target_file = os.path.join(allure_data_dir, file_name)
                FileUtils.copy_file(src_file=source_file, dst_path=target_file)
        allure_generate_command = f"allure generate {merge_allure_report_path} -o {merge_allure_report_path}"

        return allure_generate_command

    def get_report_details(self) -> Dict[str, Union[str, int]]:
        last_build_history_trend_file_path: str = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(self.last_build_name),
            "widgets", "history-trend.json")
        with open(file=last_build_history_trend_file_path, mode="r", encoding="UTF-8") as file:
            new_history_data: list = ast.literal_eval(file.read())

        return new_history_data[0]


if __name__ == '__main__':
    # AllureCustomization.merge_allure_directory("1")
    print(AllureCustomization.acquire_directory_details("收拾收拾"))
