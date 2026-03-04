#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:09:14
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : main.py
@Software: PyCharm
"""
import os
import subprocess
import time
import traceback

import pytest

from common.FileUtils import FileUtils
from common.LoggerUtils import log
from common.ShellUtils import ShellUtils
from common.YamlUtils import YamlUtils
from config.Configure import Path
from services.ast.ReturnDetails import ReturnDetails
from services.ops.Command import Update
from services.ops.Customization import AllureCustomization
from services.ops.ReceivingCmdArgs import ReceivingCmdArgs
from services.store.DataStore import DataStore


def start_pytest(args: dict, kwargs: dict) -> None:
    """
    pytest 测试执行入口
    :param args: 命令行参数
    :param kwargs: 业务标记映射
    :return:
    """
    # 1.缓存数据
    data_store = DataStore()
    # 安全获取参数，提供默认值
    global_env: str = args.get("env", "")
    global_excel_path: str = args.get("path", "")
    global_excel_sheet: str = args.get("sheet", "")
    global_test_delay: str = args.get("delay", "1")
    global_test_reruns: str = args.get("reruns", "0")
    global_test_maxfail: str = args.get("maxfail", "0")
    global_test_mark: str = args.get("taskmk", "")
    global_task_type: str = args.get("tasktp", "")
    global_task_id: str = args.get("taskid", "")
    global_username: str = args.get("username", "")
    global_password: str = args.get("password", "")
    global_company: str = args.get("company", "")
    global_task_ip: str = ShellUtils.acquire_localhost()
    
    # 验证必需参数
    required_params = {
        "env": global_env,
        "path": global_excel_path,
        "sheet": global_excel_sheet,
        "taskmk": global_test_mark
    }
    missing_params = [k for k, v in required_params.items() if not v]
    if missing_params:
        raise ValueError(f"缺少必需参数: {', '.join(missing_params)}")

    # 2.设置中转数据
    tasktp_map: dict = kwargs
    data_store.set_store("global_env", global_env)
    data_store.set_store("global_excel_path", global_excel_path)
    data_store.set_store("global_excel_sheet", global_excel_sheet)
    data_store.set_store("global_test_delay", global_test_delay)
    data_store.set_store("global_test_reruns", global_test_reruns)
    data_store.set_store("global_test_maxfail", global_test_maxfail)
    data_store.set_store("global_test_mark", global_test_mark)
    data_store.set_store("global_task_type", global_task_type)
    data_store.set_store("global_task_id", global_task_id)
    data_store.set_store("global_username", global_username)
    data_store.set_store("global_password", global_password)
    data_store.set_store("global_company", global_company.strip("'") if "'" in global_company else global_company)
    data_store.set_store(global_test_mark + "_feature", global_task_type)
    data_store.set_store("tasktp_map", tasktp_map)

    # 3.更新配置文件
    yaml_utils: YamlUtils = YamlUtils(Path.CONFIG_SETTING_PATH)
    yaml_items: dict = yaml_utils.load_yaml_data()
    terminal: dict = yaml_items.get("terminal", {})
    environment: dict = yaml_items.get("environment", {})
    if not terminal or not environment:
        raise ValueError("配置文件缺少必需的 terminal 或 environment 配置")
    yaml_utils.update_value("environment.env", global_env.upper())
    # istroot 直接使用配置文件中的路径，不添加环境后缀

    # 4.重启柜面进程
    istname = terminal.get("istname")
    istroot = terminal.get("istroot")
    if not istname or not istroot:
        raise ValueError("配置文件缺少 istname 或 istroot 配置")
    ShellUtils.kill_application(app=istname)
    ShellUtils.open_application(app=istname, src=istroot)
    time.sleep(15)
    Update().start_update_plugins()

    # 5.实例化报告客制化类
    task_name = tasktp_map.get(global_test_mark, global_test_mark)
    customization: AllureCustomization = AllureCustomization(taskip=global_task_ip, taskid=global_task_id,
                                                             tasknm=task_name,
                                                             environment=environment)
    last_build_name: str = customization.last_build_name
    last_build_data: dict = customization.last_build_data

    # 6.构建本次报告目录
    if not os.path.exists(Path.OUTPUT_REPORTS_HTML_PATH):
        FileUtils.create_directory(Path.OUTPUT_REPORTS_HTML_PATH)
    if not os.path.exists(Path.OUTPUT_REPORTS_TEMP_PATH):
        FileUtils.create_directory(Path.OUTPUT_REPORTS_TEMP_PATH)
    html = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(last_build_name))
    temp = os.path.join(Path.OUTPUT_REPORTS_TEMP_PATH, str(last_build_name))

    # 7.pytest自动检测pytest.ini配置文件中设定的用例检索机制，收集并执行测试用例，生成临时数据文件
    pytest_args = [
        "-v", "-s", "-m", global_test_mark,
        "-W", "ignore:Module already imported:pytest.PytestWarning",
        "--alluredir", temp,
        "--clean-alluredir",
        "--reruns", global_test_reruns,
        "--reruns-delay", global_test_delay,
        "--maxfail", global_test_maxfail
    ]
    exit_code = pytest.main(pytest_args)
    if exit_code != 0:
        log.warning(f"pytest执行完成，退出码: {exit_code}")

    # 8.实例化命令执行器生成Allure-html报告
    try:
        ShellUtils.execute_command(f"allure generate {temp} -o {html} --clean")
    except Exception as e:
        log.error(f"生成Allure报告失败: {e}")
        raise

    # 8.1.整合Allure-html报告（暂不实现）
    # shell.execute_command(f"allure generate {htmlx1} {htmlx2} {htmlx3} -o merged_report")

    # 9.定制Allure-html报告
    customization.modify_allure_environment()
    customization.modify_allure_title()
    customization.modify_allure_name()
    customization.modify_history_trend_data()
    if last_build_data:
        customization.merge_history_trend_file(data=last_build_data)

    # 10.反馈执行详情
    details: dict = customization.get_report_details()
    serverUrl: str = details["serverUrl"]
    reportDetails: dict = details["data"]
    log.info(f"记录执行任务详情-明细：{serverUrl}")
    log.info(f"记录执行任务详情-地址：{reportDetails}")
    ReturnDetails()(reportUrl=serverUrl, reportDetails=reportDetails, taskid=global_task_id)


if __name__ == '__main__':
    try:
        log.info("********** Pytest - 执行开始 **********")
        # 接收命令行参数
        arguments: dict = ReceivingCmdArgs.receiving()
        # 执行标记映射业务名称
        parameter: dict = {"wyy": "网易云音乐"}
        # 执行pytest框架
        start_pytest(args=arguments, kwargs=parameter)
        log.info("********** Pytest - 执行结束 **********")
    except Exception:
        log.info("********** Pytest - 执行异常 **********")
        log.info(f"{traceback.format_exc()}")
        log.info("********** Pytest - 执行异常 **********")

    # 清理进程(暂不实现)  # log.info("**********-开始清理进程-**********")
    # 注意：清理进程功能已注释，如需启用请谨慎使用
    # commands = [["taskkill", "/F", "/IM", "aui.exe"], ["taskkill", "/F", "/IM", "chrome.exe"],
    #             ["taskkill", "/F", "/IM", "cmd.exe"], ["taskkill", "/F", "/IM", "python.exe"]]
    # for cmd in commands:
    #     try:
    #         subprocess.run(cmd, check=True, capture_output=True)
    #     except subprocess.CalledProcessError as e:
    #         # 如果没找到进程忽略错误
    #         if e.returncode != 128:  # 128在Windows表示没有找到进程
    #             log.warning(f"清理进程失败: {cmd}, 错误码: {e.returncode}")

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
