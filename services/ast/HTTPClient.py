#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 09:48:56
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : HTTPClient.py
@Software: PyCharm
"""

import datetime
import json
import random
import string
from typing import Optional

from dateutil.relativedelta import relativedelta
from faker import Faker
from xpinyin import Pinyin

from common.RequestsUtils import RequestsUtils
from config.Configure import Setting


class HTTPClient(Setting):

    def __new__(cls, *args, **kwargs) -> object:
        if cls is HTTPClient:
            raise TypeError(f"{cls.__name__}类作为基类，不允许被实例化，请继承使用")
        return super().__new__(cls)

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.pinyin: Pinyin = Pinyin()
        self.http: RequestsUtils = RequestsUtils()
        self.faker: Faker = Faker(locale="zh-CN")

    def __str__(self):
        reason: dict = {"request": "HTTP Requests Library Wrapper", "faker": "Virtual Data Generation Library Wrapper",
            "pinyin": "Chinese Conversion Pinyin Library Wrapper", "setting": "Configuring File Data Loader", }
        return json.dumps(reason, ensure_ascii=False)

    @classmethod
    def generate_random_num(cls, k: int, minNum: int = 0, maxNum: int = 9) -> str:
        """
        随机数生成
        :param k: 随机数长度
        :param minNum: 随机数最小数字
        :param maxNum: 随机数最大数字
        :return: str
        """
        if minNum == 0 and maxNum == 9:
            nums = string.digits
        else:
            nums = "".join([str(n) for n in range(maxNum) if n >= minNum])
        return "".join(random.choices(nums, k=k))[::-1]

    @classmethod
    def generate_datetime(cls, year: int = None, month: int = None, day: int = None, hour: int = None,
                          minute: int = None, second: int = None) -> datetime:
        """
        根据当前日期时间自定义修改年、月、日、时、分、秒和格式
        :param year:    非必填项，年份控制
        :param month:   非必填项，月份控制
        :param day:     非必填项，日份控制
        :param hour:    非必填项，小时控制
        :param minute:  非必填项，分钟控制
        :param second:  非必填项，秒数控制
        :return: 默认以XXXX-XX-XX XX:XX:XX格式返回当前日期时间
        """
        # 获取当前日期时间
        current_datetime = datetime.datetime.now().replace()
        if year:
            current_datetime = current_datetime + relativedelta(years=year)
        if month:
            current_datetime = current_datetime + relativedelta(months=month)
        if day:
            current_datetime = current_datetime + relativedelta(days=day)
        if hour:
            current_datetime = current_datetime + relativedelta(hours=hour)
        if minute:
            current_datetime = current_datetime + relativedelta(minutes=minute)
        if second:
            current_datetime = current_datetime + relativedelta(seconds=second)

        return current_datetime

