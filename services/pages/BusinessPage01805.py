#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:55:33
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : BusinessPage01805.py
@Software: PyCharm
"""

from common.decorator.BlockUtils import singleton
from services.pages.BasePage import BasePage
from services.utils.auxiliaryMethods import update_simulator_file


@singleton
class BusinessPage01805(object):

    def __init__(self, base_page: BasePage, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_page: BasePage = base_page

    def business_main(self, datagram: dict) -> str:
        """
        网易云音乐
        :param: datagram: 数据字典
        :return: glblSrlNo: 全局流水号
        """
        glblSrlNo = ""
        # 选择介质类型
        self.base_page.select_item(name="介质类型", value="1-存折", stepImge=False)
        update_simulator_file(passbookNum=datagram["cardnum"])
        self.base_page.click_edit(name="账号", stepImge=False)
        self.base_page.click_TabItem(name="读折", stepImge=False, seed=3)
        # 点击提交
        self.base_page.click_button(name="提交", seed=2)
        # 关闭打印预览
        self.base_page.close_print()

        text = self.base_page.find_text_control(Name="[01805]补登折已完成")
        if text:
            # 定位[01001]个人开户已完成元素，并点击【退出-ButtonControl】元素
            glblSrlNo = self.base_page.get_global_serial_no(name="[01805]补登折已完成", value="退出", seed=2)
        return glblSrlNo


if __name__ == '__main__':
    page = BasePage(test_case_name="1")
    runs = BusinessPage01805(page)
