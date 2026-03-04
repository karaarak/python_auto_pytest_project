#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : DateTimeUtils.py
@Software: PyCharm
"""

import datetime

from dateutil.relativedelta import relativedelta


def generate_datetime(year: int = None, month: int = None, day: int = None,
                      hour: int = None, minute: int = None, second: int = None) -> datetime:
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
    current_datetime = datetime.datetime.now().replace(microsecond=0)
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



if __name__ == '__main__':
    # print('自定义参数获取日期时间：', generate_datetime(year=8, month=1, day=1, hour=1, minute=1, second=1))
    # print('自定义参数获取日期时间：', generate_datetime(year=0, month=1, day=0))
    # print('默认返回：', type(generate_datetime()), generate_datetime())
    time_stamp = generate_datetime().strftime('%Y%m%d')
    print('自定义格式获取日期时间：', type(time_stamp), time_stamp)