#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:57:23
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : TestCaseStore.py
@Software: PyCharm
"""

from typing import Any

from common.decorator.BlockUtils import singleton


@singleton
class TestCaseStore(object):
    """
    1.利用单例模式‘测试数据存储’类永远只有1个
    2.利用该数据机构实现数据转存和案例数据关联
    """

    def __init__(self):
        super().__init__()
        self.data: dict = {}

    def set_store(self, key: str, value: Any) -> dict:
        self.data[str(key)] = value
        return self.data

    def get_store(self, key: str) -> dict:
        return self.data.get(str(key))

    def del_store(self, key: str) -> dict:
        if key in self.data:
            del self.data[str(key)]
        return self.data
