#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:57:06
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : DataStore.py
@Software: PyCharm
"""

from typing import Any

from common.decorator.BlockUtils import singleton


@singleton
class DataStore(object):
    """

    1.利用单例模式‘数据存储’类永远只有1个
    2.利用该数据机构实现数据转存和案例数据关联
    """

    def __init__(self):
        super().__init__()
        self.data: dict = {}

    def set_store(self, key: str, value: Any):
        self.data[key] = value

    def get_store(self, key):
        return self.data.get(key)

    def del_store(self, key):
        if key in self.data:
            del self.data[key]
        return True
