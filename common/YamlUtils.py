#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : YamlUtils.py
@Software: PyCharm
"""

import json
import os
from functools import lru_cache
from typing import Any, Dict, Union, Optional

import yaml

from common.decorator.BlockUtils import singleton


@singleton
class YamlUtils(object):
    __instance: Optional[object] = None

    def __new__(cls, *args, **kwargs) -> object:
        if not cls.__instance:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def __init__(self, file_path: str, *args, **kwargs):
        """
        YamlUtils类的初始化方法
        :param file_path: yaml配置文件路径
        :param args:
        :param kwargs:
        """
        super().__init__(*args, **kwargs)
        self.file_path: str = file_path
        self.config_data: dict = self.load_yaml_data()

    def __str__(self, *args, **kwargs):
        return json.dumps(self.config_data, ensure_ascii=False)

    @lru_cache(maxsize=1)
    def load_yaml_data(self) -> Dict[str, Union[list, dict, str, int]]:
        """
        将配置文件中的数据写入self.config_data变量
        :return: 按照文件内容返回实际类型（List、Dict）
        """
        try:
            with open(file=self.file_path, mode="r", encoding="UTF-8") as file:
                return yaml.safe_load(file)
        except FileNotFoundError as ffe:
            raise FileNotFoundError(f"配置文件[{self.file_path}]不存在：{ffe}")

    def get_value(self, path: str) -> Any:
        """
        获取self.config_data变量中path路径对应的数据，如果某一层级是数字则认为配置文件中对应的层级是列表
        :param path: 路径
        :return:
        """
        keys: list = path.split(".")
        current_dict: dict = self.config_data
        for k in keys:
            if k in current_dict:
                current_dict: Any = current_dict[k]
            elif k.isdigit() and (0 <= int(k) < len(current_dict)):
                current_dict: Any = current_dict[int(k)]
            else:
                return None
        return current_dict

    def update_value(self, path: str, value: Union[list, dict, str, int]) -> Any:
        """
        更新self.config_data变量中path路径对应的数据
        :param path: 路径
        :param value: 新值
        :return:
        """
        keys: list = path.split(".")
        current_dict: dict = self.config_data
        for k in keys[:-1]:
            if k not in current_dict:
                current_dict[k]: dict = {}
            current_dict: Any = current_dict[k]

        current_dict[keys[-1]]: Any = value

        return self.config_data

    def delete_value(self, path: str) -> Any:
        """
        删除self.config_data变量中path路径对应的数据
        :param path: 路径
        :return:
        """
        keys: list = path.split(".")
        current_dict: dict = self.config_data
        for k in keys[:-1]:
            if k in current_dict:
                current_dict: Any = current_dict[k]
            else:
                return

        if keys[-1] in current_dict:
            del current_dict[keys[-1]]

        return self.config_data

    def save_yaml_data(self):
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"配置文件[{self.file_path}]不存在")

        with open(file=self.file_path, mode="w", encoding="UTF-8") as file:
            yaml.safe_dump(self.config_data, file, default_flow_style=False)


if __name__ == '__main__':
    _yaml = YamlUtils(file_path="../config/setting.yaml")
    print(_yaml)
    # _result = _yaml.get_value("logger")
    # _result = _yaml.get_value("logger.file_name_prefix")
    # print(_result)

    _result = _yaml.update_value("logger.backup_count", 1)
    # _result = _yaml.delete_value("logger.backup_co1unt")
    # _yaml.save_yaml_data() # 需要主动保存，否则仅会在内存中修改
    # print(_result)

    _yaml = YamlUtils(file_path="../config/setting.yaml")
    print(_yaml.load_yaml_data())
