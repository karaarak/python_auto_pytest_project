#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : AssertUtils.py
@Software: PyCharm
"""

from typing import Dict

import allure
from allure import attachment_type as AT

from common.LoggerUtils import log


class AssertUtils(object):
    def __init__(self, response: Dict[str, str]) -> None:
        """
        初始化断言工具类，从封装后的requests响应对象中获取需要断言的字段
        :param response:
        """
        self.response_text = response.get("response_text")
        self.response_json = response.get("response_json")
        self.response_code = response.get("response_code")
        self.response_info = response.get("response_info")
        self.response_time = response.get("response_time")

    def assert_status_code(self, expected_value: int):
        """
        断言响应状态代码
        :param expected_value: 预期响应状态代码
        :return:
        """
        html_table: str = f"""
        <table>
        <tr>
            <td style="width: 200px; text-align: center;">预期值</td>
            <td style="width: 200px; text-align: center;">断言值</td>
            <td style="width: 200px; text-align: center;">实际值</td>
        </tr>
        """
        try:
            assert int(expected_value) == int(self.response_code), "断言响应状态代码失败"
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: green;">等于</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应状态代码成功", body=html_table, attachment_type=AT.HTML)
            log.info(f"断言响应状态代码成功，预期响应状态代码：{expected_value} == 实际响应状态代码：{self.response_code}")
        except Exception as e:
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: red;">不等于</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应状态代码失败", body=html_table, attachment_type=AT.HTML)
            log.error(
                f"断言响应状态代码失败，预期响应状态代码：{expected_value} != 实际响应状态代码：{self.response_code}")
            raise

    def assert_status_message(self, expected_value: str):
        """
        断言响应状态信息
        :param expected_value: 预期响应状态代码
        :return:
        """
        html_table: str = f"""
        <table>
        <tr>
            <td style="width: 200px; text-align: center;">预期值</td>
            <td style="width: 200px; text-align: center;">断言值</td>
            <td style="width: 200px; text-align: center;">实际值</td>
        </tr>
        """
        try:
            assert self.response_info.upper() == expected_value.upper(), "断言响应状态信息失败"
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: green;">等于</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应状态信息成功", body=html_table, attachment_type=AT.HTML)
            log.info(f"断言响应状态信息成功，预期响应状态信息：{expected_value} == 实际响应状态信息：{self.response_code}")
        except Exception as e:
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: red;">不等于</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应状态信息失败", body=html_table, attachment_type=AT.HTML)
            log.error(
                f"断言响应状态信息失败，预期响应状态信息：{expected_value} != 实际响应状态信息：{self.response_info}")
            raise

    def assert_contains_text(self, expected_value: str):
        """
        断言响应信息是否包含预期值
        :param expected_value: 预期值
        :return:
        """
        html_table: str = f"""
        <table>
        <tr>
            <td style="width: 200px; text-align: center;">预期值</td>
            <td style="width: 200px; text-align: center;">断言值</td>
            <td style="width: 200px; text-align: center;">实际值</td>
        </tr>
        """
        try:
            assert self.response_text.__contains__(expected_value), "断言响应信息包含预期值失败"
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: green;">包含</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应信息包含预期值成功", body=html_table, attachment_type=AT.HTML)
            log.info(f"断言响应信息包含预期值成功，预期值：{expected_value} == 实际响应信息：{self.response_text}")
        except Exception as e:
            html_table += f"""
            <tr>
                <td style="width: 200px; text-align: center;">{expected_value}</td>
                <td style="width: 200px; text-align: center; color: red;">不包含</td>
                <td style="width: 200px; text-align: center;">{self.response_code}</td>
            </tr>
            </table>
            """
            allure.attach(name="断言响应信息包含预期值失败", body=html_table, attachment_type=AT.HTML)
            log.info(f"断言响应信息包含预期值失败，预期值：{expected_value} == 实际响应信息：{self.response_text}")
            raise
