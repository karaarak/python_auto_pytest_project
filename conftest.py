#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/13 16:27:54
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : conftest.py
@Software: PyCharm
"""
import os
import time
from datetime import datetime, time as dt_time, timedelta
from typing import List, Callable

import pytest
from _pytest.python import Function
from _pytest.runner import CallInfo
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from common.LoggerUtils import log
from common.OpenpyxlUtils import OpenpyxlExcelTool
from common.ShellUtils import ShellUtils
from config.Configure import Path, Setting
from services.ops.Command import Update
from services.pages.BasePage import BasePage
from services.store.DataStore import DataStore
from services.store.TestCaseStore import TestCaseStore

st: Setting = Setting()
ds: DataStore = DataStore()
ts: TestCaseStore = TestCaseStore()


# 会话级别钩子函数（会在所有测试函数执行完成后触发）
def pytest_sessionfinish(session, exitstatus):
    meta: dict = ts.get_store("meta")
    if not meta:
        return
    excel_tool: OpenpyxlExcelTool = meta.get("excel_tool")
    excel_sheet: str = meta.get("excel_sheet")
    excel_column: int = meta.get("excel_column")
    excel_object: Workbook = meta.get("excel_object")
    if not all([excel_tool, excel_sheet, excel_column, excel_object]):
        return
    sheet_object: Worksheet = excel_tool.acquire_sheet_object(excel_object=excel_object, sheet_name=excel_sheet)

    data = ts.del_store("meta")
    if not data:
        return
    for idx, (testNo, testData) in enumerate(data.items(), start=1):
        if idx == 1:
            for kid, title in enumerate(testData.keys(), start=1):
                excel_tool.modify_cell_value(excel_object=excel_object, sheet_object=sheet_object, row_index=1,
                    col_index=excel_column + kid, value=str(title))
        for vid, value in enumerate(testData.values(), start=1):
            excel_tool.modify_cell_value(excel_object=excel_object, sheet_object=sheet_object,
                row_index=int(testNo) + 1, col_index=excel_column + vid, value=str(value))
    excel_tool.save_excel(excel_object=excel_object)


# 函数级别钩子函数（会在每一次测试函数执行完成后触发）
def pytest_runtest_makereport(item: Function, call: CallInfo):
    if call.when == "call":
        failed_retry_count = getattr(item, "failed_retry_count", 0)
        if call.excinfo and str(failed_retry_count) == ds.get_store("global_test_reruns"):
            test_funcargs: dict = getattr(item, "funcargs", {})
            test_data = test_funcargs.get("testdata")
            if test_data and "imp_database" in test_data:
                test_func: Callable = test_data["imp_database"]
                del test_data["imp_database"]
                try:
                    test_func()
                except Exception as e:
                    log.error(f"执行数据库导入函数时出错: {e}")

        setattr(item, "failed_retry_count", failed_retry_count + 1)


@pytest.fixture(scope="session")
def base_page() -> BasePage:
    bp: BasePage = BasePage(test_case_name="登录经办员")
    bp.login()
    return bp


@pytest.fixture(scope="module")
def data_store() -> DataStore:
    yield ds


@pytest.fixture(scope="session")
def test_case_store() -> TestCaseStore:
    yield ts


def get_data(excel_path: str = None, excel_sheet: str = None) -> List:
    if excel_path is None or excel_sheet is None:
        excel_path: str = ds.get_store("global_excel_path")
        excel_sheet: str = ds.get_store("global_excel_sheet")
    excel_tool = OpenpyxlExcelTool(file_path=os.path.join(Path.TESTDATA_PATH, excel_path), read_only=False)
    excel_object = excel_tool.acquire_excel_object()
    excel_data = excel_tool.acquire_sheet_data(excel_object=excel_object, sheet_name=excel_sheet)
    excel_data_execute = [row for row in excel_data if row.get("是否执行") == "Y"]
    if not excel_data_execute:
        raise ValueError("没有找到需要执行的测试数据（是否执行='Y'）")
    ts.set_store(key="meta", value={"excel_path": excel_path, "excel_sheet": excel_sheet, "excel_tool": excel_tool,
        "excel_object": excel_object, "excel_column": len(excel_data_execute[0])})
    return excel_data_execute


# 智能计算需要等待的时间（秒）
def get_wait_seconds() -> float:
    now = datetime.now()
    current = now.time()

    # 定义暂停时段（支持跨天）
    pause_periods = [(dt_time(4, 0), dt_time(4, 30)), (dt_time(8, 0), dt_time(8, 30)), (dt_time(11, 20), dt_time(13, 20)),
        # (dt_time(17, 20), dt_time(19, 0)),
        # (dt_time(20, 20), dt_time(21, 0)),
        (dt_time(17, 0), dt_time(0, 10))]

    # 检查当前是否处于暂停时段
    for start, end in pause_periods:
        if start < end:  # 不跨天
            if start <= current < end:
                end_time = datetime.combine(now.date(), end)
                return (end_time - now).total_seconds()
        else:  # 处理跨天情况
            if current >= start or current < end:
                next_day = now + timedelta(days=1)
                end_time = datetime.combine(next_day.date(), end)
                return (end_time - now).total_seconds()
    return 0.0


# 发版时间内暂停执行
@pytest.fixture(autouse=False, scope="function")
def wait_before_test():
    import pyautogui
    """每个测试用例执行前等待至非暂停时段"""
    wait_seconds = get_wait_seconds()
    if wait_seconds > 0:
        print(f"柜面发版时间内暂停执行！等待： {wait_seconds:.0f} 秒...")

        interval = 240

        start_time = time.time()
        while time.time() - start_time < wait_seconds:
            start_x, start_y = pyautogui.position()
            print(f"移动前坐标：（{start_x},{start_y}）")
            pyautogui.moveRel(100, 0, duration=0.1)
            end_x, end_y = pyautogui.position()
            print(f"移动后坐标：（{end_x},{end_y}）")
            pyautogui.moveRel(-100, 0, duration=0.1)
            pyautogui.press('esc')
            time.sleep(interval)

        # 重启柜面进程、更新客户端插件
        bp: BasePage = BasePage(test_case_name="登录经办员")
        ShellUtils.kill_application(app=st.setting_terminal["istname"])
        log.info(f"********** 重启柜面进程 **********")
        restat_time = datetime.now().strftime("%H:%M:%S")
        ShellUtils.open_application(app=st.setting_terminal["istname"], src=st.setting_terminal["istroot"])
        time.sleep(15)
        Update().start_update_plugins()
        bp.ist_windows = bp.find_window_control(Name=bp.title, searchDepth=1, ClassName="SWT_Window0")
        bp.ist_windows.Maximize()
        bp.ist_windows.SetTopmost()
        bp.ist_pane = bp.find_pane_control(ClassName="SWT_Window0")
        bp.add_allure_step(stepName=f"在【{restat_time}】时重启柜面进程", stepImge=False)
        bp.login(isCloseWindow=True)
