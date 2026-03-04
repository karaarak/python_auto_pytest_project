#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:08:01
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : renewal.py
@Software: PyCharm
"""
import os
import traceback

from config.Configure import Path
from common.YamlUtils import YamlUtils
from common.FileUtils import FileUtils
from common.LoggerUtils import log
from common.ShellUtils import ShellUtils
from services.ast.ReturnDetails import ReturnDetails
from services.ops.Customization import AllureCustomization
from services.ops.ReceivingCmdArgs import ReceivingCmdArgs
from services.store.DataStore import DataStore


def renewal_generate_report(args: dict, kwargs: dict):
    """
    执行中断时在断点处生成已执行数据的测试报告
    :param args: 命令行参数
    :param kwargs: 业务标记映射
    :return:
    """
    # 1.缓存数据
    data_store = DataStore()
    global_env: str = args["env"]
    global_test_mark: str = args["taskmk"]
    global_task_id: str = args["taskid"]
    global_task_ip: str = ShellUtils.acquire_localhost()

    tasktp_map: dict = kwargs
    data_store.set_store("global_env", global_env)
    data_store.set_store("global_test_mark", global_test_mark)
    data_store.set_store("global_task_id", global_task_id)
    data_store.set_store("tasktp_map", tasktp_map)

    # 2.读取配置文件、实例化报告客制化类
    yaml_utils: YamlUtils = YamlUtils(Path.CONFIG_SETTING_PATH)
    yaml_utils.update_value("environment.env", global_env.upper())

    yaml_items: dict = yaml_utils.load_yaml_data()
    environment: dict = yaml_items.get("environment", {})
    if not environment:
        raise ValueError("配置文件缺少必需的 environment 配置")
    task_name = tasktp_map.get(global_test_mark, global_test_mark)
    customization: AllureCustomization = AllureCustomization(
        taskip=global_task_ip,
        taskid=global_task_id,
        tasknm=task_name,
        environment=environment
    )
    last_build_name: str = customization.last_build_name
    last_build_data: dict = customization.last_build_data

    # 3.构建本次报告目录
    if not os.path.exists(Path.OUTPUT_REPORTS_HTML_PATH):
        FileUtils.create_directory(Path.OUTPUT_REPORTS_HTML_PATH)
    if not os.path.exists(Path.OUTPUT_REPORTS_TEMP_PATH):
        FileUtils.create_directory(Path.OUTPUT_REPORTS_TEMP_PATH)
    html = os.path.join(Path.OUTPUT_REPORTS_HTML_PATH, str(last_build_name))
    temp = os.path.join(Path.OUTPUT_REPORTS_TEMP_PATH, str(last_build_name))

    # 4.实例化命令执行器生成Allure-html报告
    try:
        ShellUtils.execute_command(f"allure generate {temp} -o {html} --clean")
    except Exception as e:
        log.error(f"生成Allure报告失败: {e}")
        raise

    # 5.定制Allure-html报告
    customization.modify_allure_environment()
    customization.modify_allure_title()
    customization.modify_allure_name()
    customization.modify_history_trend_data()
    if last_build_data:
        customization.merge_history_trend_file(data=last_build_data)

    # 6.反馈执行详情
    details: dict = customization.get_report_details()
    serverUrl: str = details["serverUrl"]
    reportDetails: dict = details["data"]
    log.info(f"记录执行任务详情-明细：{serverUrl}")
    log.info(f"记录执行任务详情-地址：{reportDetails}")
    ReturnDetails()(
        reportUrl=serverUrl,
        reportDetails=reportDetails,
        taskid=global_task_id,
        taskStatus="已取消且取消前的状态为执行中"
    )


if __name__ == '__main__':
    try:
        log.info("********** Allure Report - 执行恢复开始 **********")
        # 接收命令行参数
        arguments: dict = ReceivingCmdArgs.receiving()
        # 执行标记映射业务名称
        parameter: dict = {
            "wyy": "网易云音乐"
        }
        # 执行pytest框架
        renewal_generate_report(args=arguments, kwargs=parameter)
        log.info("********** Allure Report - 执行恢复结束 **********")
    except Exception:
        log.info("********** Allure Report - 执行恢复异常 **********")
        log.info(f"{traceback.format_exc()}")
        log.info("********** Allure Report - 执行恢复异常 **********")