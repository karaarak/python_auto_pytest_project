#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 09:48:56
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : HTTPClient.py
@Software: PyCharm
"""

import json

from common.ExceptionUtils import UpdateDataBaseError
from common.LoggerUtils import log
from common.decorator.BlockUtils import singleton
from services.ast.HTTPClient import HTTPClient


@singleton
class ReturnDetails(HTTPClient):

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

    def __str__(self):
        reason: dict = {"reportUrl": self.reportUrl, "reportDetails": self.reportDetails}
        return json.dumps(reason, ensure_ascii=False)

    def __call__(self, taskid: str, reportUrl: str, reportDetails: dict, taskStatus: str = "已完成", *args, **kwargs):
        try:
            reportDetails["rate"] = "%.2f" % (int(reportDetails["passed"]) / int(reportDetails["total"]) * 100) + "%"
        except ZeroDivisionError:
            reportDetails["rate"] = "0.00%"
        endTime: str = self.generate_datetime().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        dbSql: str = f"update imp_ist_ui_task_info " \
                     f"set taskReportUrl='{reportUrl}', " \
                     f"taskReportDetails='{json.dumps(obj=reportDetails, ensure_ascii=False)}', " \
                     f"taskStatus='{taskStatus}', " \
                     f"endTime='{endTime}' " \
                     f"WHERE taskId='{taskid}' "
        log.info(f"更新[任务详情表-imp_ist_ui_task_info]执行SQL：{dbSql}")
        response: dict = self.http.request(url=self.Sit2_impExecuteSql, method="POST", data={"sql": dbSql})

        resp: dict = response.get("response_json")
        if resp["code"] != "000000" or "成功" not in resp["message"]:
            raise UpdateDataBaseError(f"更新[任务详情表-imp_ist_ui_task_info]异常，{resp.get('message')}")

        log.info(f"更新[任务详情表-imp_ist_ui_task_info]执行结果：{resp}")
        return resp
