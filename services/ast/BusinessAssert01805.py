#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 09:51:14
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : BusinessAssert01805.py
@Software: PyCharm
"""
import json as jsonobj

from common.LoggerUtils import log
from services.ast.HTTPClient import HTTPClient


class BusinessAssert01805(HTTPClient):
    def __init__(self, taskid: str, testdata: dict, *args, **kwargs):
        """
        [网易云音乐]业务断言
        :param testdata: 测试数据
        :param args:
        :param kwargs:
        """
        super().__init__(*args, **kwargs)
        self.taskid: str = taskid
        self.testdata: dict = testdata

    # 数据落库
    def insert_imp(self, testcaseStatus: str = "成功", glblSrlNo: str = None) -> dict:
        """
        将[网易云音乐]业务数据添加到[IMP]数据库
        :param testcaseStatus: 测试数据执行状态
        :param glblSrlNo: 全局流水号
        :return:
        """
        testNo: str = self.testdata.get("案例编号")
        cardnum: str = self.testdata.get("折号")
        testcaseData: str = jsonobj.dumps(self.testdata, ensure_ascii=False)
        dbSql: str = (f"INSERT INTO imp.imp_ist_ui_bdz"
                      f"(taskId, env, testNo, "
                      f"account, glblSrlNo , testcaseData, testcaseStatus)"
                      f"VALUES('{self.taskid}', '{self.env}', '{testNo}',"
                      f" '{cardnum}', '{glblSrlNo}','{testcaseData}', '{testcaseStatus}')")

        log.info(f"新增[网易云音乐-imp_ist_ui_bdz]数据执行SQL：{dbSql}")

        return self.sit2_imp_database(to_allure="新增[网易云音乐-imp_ist_ui_bdz]数据", sql=dbSql)
