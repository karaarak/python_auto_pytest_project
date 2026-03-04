#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : ShellUtils.py
@Software: PyCharm
"""

import socket
import subprocess
from pathlib import Path
from typing import Optional


class ShellUtils(object):

    @staticmethod
    def execute_command(command: str) -> str:
        """
        执行终端DOS命令
        :param command: cmd dos 命令
        :return:
        """
        if not command or len(command) <= 1:
            raise ValueError("参数：command不可为空")

        output, errors = subprocess.Popen(args=command, shell=True, stdout=subprocess.PIPE,
                                          stderr=subprocess.PIPE).communicate()
        try:
            output_msg: str = output.decode("UTF-8")
        except UnicodeDecodeError as ude:
            output_msg: str = output.decode("GBK")

        return output_msg

    @staticmethod
    def acquire_localhost() -> str:
        """
        查询本机IP地址
        :return:
        """
        socket_object = None
        try:
            socket_object = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            socket_object.connect(('8.8.8.8', 80))
            local_host_ip = socket_object.getsockname()[0]
        finally:
            socket_object.close()

        return local_host_ip

    @staticmethod
    def open_application(app: str, src: str) -> str:
        """
        启动本地应用程序
        :param app: 应用程序名称
        :param src: 应用程序目录
        :return:
        """
        app_root = Path(src)
        app_path = app_root / app
        if not app_path.exists() or not app_path.is_file():
            raise FileNotFoundError(f"应用程序启动失败，无法找到[{app_path}]路径")

        popend = subprocess.Popen(args=app, cwd=app_root, shell=True, start_new_session=True,
            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS)
        if popend.stderr is not None:
            raise NotImplementedError(f"应用程序启动失败，{popend.stderr.read()}")

        return str(popend.pid)

    @staticmethod
    def kill_application(app: Optional[str] = None, pid: Optional[str] = None) -> bool:
        """
        终止进程：
        :param app: 通过进程名称终止进程 - 成功: 已终止进程 "aui.exe"，其 PID 为 30148。 | 错误: 没有找到进程 "aui.exe"。
        :param pid: 通过进程ID终止进程 - 成功: 已终止 PID 为 36500 的进程。  | 错误: 没有找到进程 "36500"。
        :return:
        """
        cmd: str = f"taskkill /f /im {app}" if app else f"taskkill /f /pid {pid}"
        popend: subprocess.Popen = subprocess.Popen(args=cmd, shell=True, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        output_msg, errors_msg = popend.communicate()

        if not ("成功: 已终止" in output_msg or "错误: 没有找到进程" in errors_msg):
            raise NotImplementedError(f"意外错误，终止进程{app or pid}失败")

        return True

    @staticmethod
    def check_application(app: Optional[str] = None) -> bool:
        """
        终止进程：
        :param app: 通过进程名称终止进程 - 成功: 已终止进程 "aui.exe"，其 PID 为 30148。 | 错误: 没有找到进程 "aui.exe"。
        :param pid: 通过进程ID终止进程 - 成功: 已终止 PID 为 36500 的进程。  | 错误: 没有找到进程 "36500"。
        :return:
        """
        cmd: str = f'tasklist /FI "IMAGENAME eq {app}"'
        popend: subprocess.Popen = subprocess.Popen(args=cmd, shell=True, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        output_msg, errors_msg = popend.communicate()

        if not (app in output_msg):
            return False
        return True


if __name__ == '__main__':
    # temp = r"E:\PythonWorkSpace\ISTUIAutomation\output\reports\temp\20240926151936-20102-自贸区活期账户开户"
    # html = r"E:\PythonWorkSpace\ISTUIAutomation\output\reports\html\2024092615193622-20102-自贸区活期账户开户"
    # ShellUtils.execute_command(f"allure generate {temp} -o {html} --clean")
    print(ShellUtils.acquire_localhost())
    status = ShellUtils.check_application(app="smartimgscan.exe")
    if not status:
        # ShellUtils.kill_application(app="smartimgscan.exe")
        ShellUtils.open_application(app="smartimgscan.exe", src=r"E:\\信创影像控件v1.9.1")

    # ShellUtils.kill_application(pid="36500")  # 成功: 已终止 PID 为 36500 的进程。  | 错误: 没有找到进程 "36500"。  # ShellUtils.kill_application(app="aui.exe")  # 成功: 已终止进程 "aui.exe"，其 PID 为 30148。 | 错误: 没有找到进程 "aui.exe"。  # ShellUtils.open_application(app="aui.exe", src=r"E:\NewDesk\IST_CB_SIT3")  # NotADirectoryError  # ShellUtils.kill_application(app="smartimgscan.exe")  # ShellUtils.open_application(app="smartimgscan.exe",src=r"E:\\信创影像控件v1.9.1")
