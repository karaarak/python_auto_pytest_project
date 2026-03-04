#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 13:53:34
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : test_page_wyy.py
@Software: PyCharm
"""

import json
from typing import Dict

import allure
import pytest

from common.LoggerUtils import log
from conftest import get_data
from services.ast.BusinessAssert01805 import BusinessAssert01805
from services.pages.BasePage import BasePage
from services.pages.BusinessPage01805 import BusinessPage01805
from services.store.DataStore import DataStore


@allure.epic("智能服务终端系统(IST柜面)")
@allure.story("网易云音乐")
class TestWyy(object):
    @pytest.mark.wyy
    @pytest.mark.parametrize("testdata", get_data())
    def test_case(self, testdata: Dict[str, str or dict], base_page: BasePage, data_store: DataStore, wait_before_test):
        if "imp_database" in testdata: del testdata["imp_database"]
        f"""
        测试用例执行逻辑：
        :param testdata: 测试用例数据
                         - 外层数据结构为：List[Dict[str, str]]
                         - 内层数据结构为：Dict[str, str]
                         - {json.dumps(obj=testdata, ensure_ascii=False)}
        :param base_page: 基类页面对象
        :param data_store: 会话共享数据
        :return:
        """

        log.info(f"执行[{__name__}.testcase()]开始")
        base_page.test_case_name = "网易云音乐"

        # 1 获取测试数据、设置allure报告标识
        testNo: str = testdata.get("案例编号")
        cardnum: str = testdata.get("折号")

        allure.dynamic.title(f"01805_补登折-{testNo}")
        taskId: str = data_store.get_store("global_task_id")
        feature: str = data_store.get_store("ist01805_feature")
        if feature and len(feature) > 1:
            allure.dynamic.feature(feature)
        log.info(f"测试案例数据[{testNo}]：{testdata}")

        # 2 实例化页面，业务断言
        business_page: BusinessPage01805 = BusinessPage01805(base_page=base_page)
        business_assert: BusinessAssert01805 = BusinessAssert01805(taskid=taskId, testdata=testdata, )

        try:
            # 进入【网易云音乐】页面
            base_page.open_transaction_page("01805")

            datagram: dict = {"cardnum": cardnum}

            # 3 UI部分
            glblSrlNo = business_page.business_main(datagram=datagram)

            # 4 数据库插入
            business_assert.insert_imp(testcaseStatus="成功", glblSrlNo=glblSrlNo)

        except Exception:
            # 确保进入【网易云音乐】菜单时没有【意外警告】消息框
            base_page.close_tabitem()

            def freeze_insert_imp() -> dict:
                return business_assert.insert_imp(testcaseStatus="失败")

            testdata["imp_database"] = freeze_insert_imp
            raise

        log.info(f"执行[{__name__}.testcase()]结束")


if __name__ == '__main__':
    pytest.main(["test_page_wyy.py", "-v", "-s", "-W",
                 "ignore:Module already imported:pytest.PytestWarning"])  # python main.py --path E:\PythonProjects\istui_script\testdata\网易云音乐.xlsx --sheet Sheet1 --reruns 0 --delay 2 --maxfail 5 --taskmk ist01805 --tasktp 对私业务 --env CB-SIT3  --taskid 01-009 --username 700466  --password SZrz_2024  --company CN0010191-上海银行浦东分行
