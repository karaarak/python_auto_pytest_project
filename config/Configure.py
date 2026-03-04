#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 09:33:45
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : Configure.py
@Software: PyCharm
"""

import os

from common.YamlUtils import YamlUtils


def root_path() -> str:
    """
    获取项目的跟路径
    :return:

    """
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ensure_path_sep(path: str = None) -> str:
    """
    兼容 windows 和 linux 不同环境的操作系统路径
    :param path: 项目根目录需要拼接的路径地址
    :return: 项目根目录 + 指定路径
    """
    if path is None:
        return root_path()

    if "/" in path:
        path = os.sep.join(path.split("/"))

    if "\\" in path:
        path = os.sep.join(path.split("\\"))

    return root_path() + path


class Path(object):
    ROOT_PATH: str = root_path()
    ROOT_NAME: str = os.path.basename(ROOT_PATH)
    COMMON_PATH: str = ensure_path_sep("/common")

    CONFIG_PATH: str = ensure_path_sep("/config")
    CONFIG_SETTING_PATH: str = ensure_path_sep("/config/setting.yaml")

    OUTPUT_PATH: str = ensure_path_sep("/output")
    OUTPUT_DOCS_PATH: str = ensure_path_sep("/output/docs")
    OUTPUT_IMGS_PATH: str = ensure_path_sep("/output/imgs")
    OUTPUT_LOGS_PATH: str = ensure_path_sep("/output/logs")
    OUTPUT_REPORTS_PATH: str = ensure_path_sep("/output/reports")
    OUTPUT_REPORTS_HTML_PATH: str = ensure_path_sep("/output/reports/html")
    OUTPUT_REPORTS_TEMP_PATH: str = ensure_path_sep("/output/reports/temp")
    OUTPUT_SITE_PATH: str = ensure_path_sep("/output/site")
    OUTPUT_TOOL_PATH: str = ensure_path_sep("/output/tool")

    SERVICES_PATH: str = ensure_path_sep("/services")
    TESTCASE_PATH: str = ensure_path_sep("/testcase")
    TESTDATA_PATH: str = ensure_path_sep("/testdata")
    IMAGE_PATH: str = ensure_path_sep("/testcase/01001-个人开户/截图.jpg")


class Setting(object):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 配置文件
        self.setting = YamlUtils(Path.CONFIG_SETTING_PATH).load_yaml_data()
        self.setting_api: dict = self.setting["api"]
        self.setting_logger: dict = self.setting["logger"]
        self.setting_terminal: dict = self.setting["terminal"]
        self.setting_environment: dict = self.setting["environment"]
        self.setting_uiautomation: dict = self.setting["uiautomation"]
        self.setting_image: dict = self.setting["image"]
        self.setting_ip: dict = self.setting["ip"]

        # 环境
        self.env: str = self.setting_environment["env"]
        self.name: str = self.setting_environment["name"]
        self.title: str = self.name + self.env

        # 柜面程序
        self.istroot: str = self.setting_terminal["istroot"]
        self.istname: str = self.setting_terminal["istname"]
        self.istpath: str = os.path.join(self.istroot, self.istname)

        # 容错机制
        self.retry: int = int(self.setting_uiautomation["retry"])
        self.delay: float = float(self.setting_uiautomation["delay"])

        # 截图.jpg
        self.image: str = str(self.setting_image["image_name"])

        # sit路由
        self.sit_ip: str = str(self.setting_ip.get(self.env, ""))


if __name__ == '__main__':
    print(Path.ROOT_PATH)
    print(Setting().image)
    print(Setting().sit_ip)
