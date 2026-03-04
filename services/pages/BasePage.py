#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:36:43
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : BasePage.py
@Software: PyCharm
"""

import os
import random
import re
import string
import time
from typing import List, Union, Any, Literal

import allure
import pyautogui
import uiautomation as auto
from allure import attachment_type as AT

from common.DateTimeUtils import generate_datetime
from common.ExceptionUtils import UIElementNotFound, ParameterError
from common.FileUtils import FileUtils
from common.LoggerUtils import log
from common.ShellUtils import ShellUtils
from common.decorator.BlockUtils import singleton
from config.Configure import Path
from services.ops.Command import Command
from services.store.DataStore import DataStore


@singleton
class BasePage(Command):

    def __init__(self, test_case_name: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.test_case_name: str = test_case_name
        self.test_case_flag: str = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))

    # 添加Allure报告中步骤信息
    def add_allure_step(self, stepName: str, stepImge: bool = True, stepInfo: List[tuple] = None) -> None:
        """
        添加Allure报告中步骤信息
        :param stepName: 步骤名称
        :param stepImge: 步骤是否需要截图
        :param stepInfo: 步骤描述信息 -> 支持多组 [(name, value), (name, value), (name, value) ... ]
        :return:
        """
        step = "附截图：-> " + stepName if stepImge else stepName
        with allure.step(step):
            log.info(stepName)
            if stepInfo:
                for v in stepInfo:
                    allure.attach(name=str(v[0]), body=str(v[1]), attachment_type=AT.TEXT)
            if stepImge:
                time.sleep(0.1)
                path: str = self.save_screenshot()
                allure.attach.file(source=path, name=stepName, attachment_type=AT.PNG)
            pass

    # 点击按钮
    def click_button(self, name: str, error: bool = True, seed: float = 0, isloop: bool = True, now_image: bool = True,
                     stepImge: bool = True, **kwargs) -> Union[auto.ButtonControl, bool]:
        """
        点击按钮
        :param name: 按钮控件名称
        :param error: 找不到元素时是否抛出异常
        :param seed: 等待时间增加种子数
        :param isloop: 控件是否启用容错查找
        :param stepImge: 步骤是否需要截图
        :param kwargs:
        :return:
        """
        btn_control = self.find_button_control(Name=name, isloop=isloop, **kwargs)
        if not btn_control:
            if not error: return btn_control
            error_message: str = f"意外错误：[{name}]元素找不到"
            self.add_allure_step(stepName=error_message, stepImge=stepImge)
            raise UIElementNotFound(error_message)

        # invoke = btn_control.GetInvokePattern()
        # invoke.Invoke(waitTime=0)
        if now_image:
            btn_control.Click(waitTime=0)
            self.add_allure_step(stepName=f"在[{name}]元素上操作[点击]成功", stepImge=stepImge)
            time.sleep(self.delay + seed)
        else:
            btn_control.Click(waitTime=0)
            time.sleep(self.delay + seed)
            self.add_allure_step(stepName=f"在[{name}]元素上操作[点击]成功", stepImge=stepImge)

        return btn_control


    # 点击编辑框
    def click_edit(self, name: str, error: bool = True, seed: float = 0, isloop: bool = True, stepImge: bool = True,
                   **kwargs) -> Union[auto.EditControl, bool]:
        """
        点击编辑框
        :param name: 编辑框控件名称
        :param error: 找不到元素时是否抛出异常
        :param seed: 等待时间增加种子数
        :param isloop: 控件是否启用容错查找
        :param stepImge: 步骤是否需要截图
        :param kwargs:
        :return:
        """
        edit_control = self.find_edit_control(Name=name, isloop=isloop, **kwargs)
        if not edit_control:
            if not error: return edit_control
            error_message: str = f"意外错误：[{name}]元素找不到"
            self.add_allure_step(stepName=error_message, stepImge=stepImge)
            raise UIElementNotFound(error_message)

        edit_control.Click(waitTime=self.delay + seed)
        self.add_allure_step(stepName=f"在[{name}]元素上操作[点击]成功", stepImge=stepImge)

        return edit_control

    # 点击tabitem类型控件
    def click_TabItem(self, name: str, error: bool = True, seed: float = 0, isloop: bool = True, stepImge: bool = True,
                      **kwargs) -> Union[auto.TabItemControl, bool]:
        """
        点击tabitem_control
        :param name: tabitem控件名称
        :param error: 找不到元素时是否抛出异常
        :param seed: 等待时间增加种子数
        :param isloop: 控件是否启用容错查找
        :param stepImge: 步骤是否需要截图
        :param kwargs:
        :return:
        """
        tabitem_control = self.find_tabitem_control(Name=name, isloop=isloop, **kwargs)
        if not tabitem_control:
            if not error: return tabitem_control
            error_message: str = f"意外错误：[{name}]元素找不到"
            self.add_allure_step(stepName=error_message, stepImge=stepImge)
            raise UIElementNotFound(error_message)

        tabitem_control.Click(waitTime=self.delay + seed)
        self.add_allure_step(stepName=f"在[{name}]元素上操作[点击]成功", stepImge=stepImge)

        return tabitem_control

    # 下拉框选择
    def select_item(self, name: str, value: str, isText: bool = True, seed: float = 0, isloop: bool = True,
                    isEsc: bool = False, isClick: bool = True, ifSendKey: bool = True, stepImge: bool = True,
                    doubleEnter: bool = False, isFail: bool = False, ifDown: bool = False, **kwargs) -> Union[
        auto.TextControl, auto.EditControl, bool]:
        """
        下拉框选择
        :param name: 下拉框控件名称
        :param value: 下拉框选择备选项
        :param isText: 是否从下拉框左侧的文本控件定位
        :param seed: 等待时间增加种子数
        :param isloop: 控件是否启用容错查找
        :param stepImge: 步骤是否需要截图
        :param doubleEnter: 是否需要输入两次回车
        :param kwargs:
        :param ifDown: 判断是否需要按向下热键
        :return:
        """
        if isText:
            control = self.find_text_control(Name=name, isloop=isloop, **kwargs)
            if not control:
                error_message: str = f"意外错误：[{name}]元素找不到"
                self.add_allure_step(stepName=error_message, stepImge=stepImge)
                raise UIElementNotFound(error_message)

            control = control.GetNextSiblingControl().EditControl()
        else:
            control = self.find_edit_control(Name=name, isloop=isloop, **kwargs)
            if not control:
                error_message: str = f"意外错误：[{name}]元素找不到"
                self.add_allure_step(stepName=error_message, stepImge=stepImge)
                raise UIElementNotFound(error_message)
        if isEsc:
            control.SendKeys("{ESC}", waitTime=self.delay + seed)

        for _ in range(self.retry):
            if isFail:
                control.GetValuePattern().SetValue("", waitTime=self.delay + seed)
                control.Click(waitTime=self.delay + seed)
                control.SendKeys(value, waitTime=self.delay + seed)
                self.add_allure_step(stepName=f"在[{name}]元素中选择[{value}]截图", stepImge=True,
                    stepInfo=[("下拉框选择", value)])
                control.SendKeys('{ENTER}', waitTime=self.delay + seed)
                time.sleep(0.1)
                return value != control.GetValuePattern().Value

            if value == control.GetValuePattern().Value:
                break
            control.GetValuePattern().SetValue("", waitTime=self.delay + seed)
            if isClick:
                control.Click(waitTime=self.delay + seed)
            control.SendKeys(value, waitTime=self.delay + seed)
            if ifSendKey:
                control.SendKeys('{ENTER}', waitTime=self.delay + seed)
            if ifDown:
                control.SendKeys('{DOWN}', waitTime=self.delay + seed)
                control.SendKeys('{ENTER}', waitTime=self.delay + seed)
                try:
                    control01 = self.find_text_control(Name=name, isloop=False, **kwargs)
                    control_text = control01.GetNextSiblingControl().TextControl(searchDepth=3, Timeout=1).Name
                    # control_text02 = control01.GetNextSiblingControl().EditControl(searchDepth=3,
                    #                                                                Timeout=1).GetValuePattern().Value
                    if control_text == value:
                        break
                except:
                    pass
            if _ == self.retry - 1:
                raise ParameterError(f"意外错误：[{name}]元素输入[{value}]失败")

            time.sleep(0.2)

        if doubleEnter:
            control.SendKeys('{ENTER}', waitTime=self.delay + seed)

        # 选择下拉框选项成功-截图
        self.add_allure_step(stepName=f"在[{name}]元素中选择[{value}]成功", stepImge=stepImge,
            stepInfo=[("下拉框选择", value)])
        return control


    # 截图
    def save_screenshot(self) -> str:
        """
        截图generate_datetime
        :return:
        """
        dir_date: str = generate_datetime().strftime("%Y-%m-%d")
        dir_path: str = os.path.join(Path.OUTPUT_IMGS_PATH, self.env, dir_date)
        FileUtils.create_directory(dir_path)
        save_path: str = os.path.join(dir_path, self.test_case_name)
        FileUtils.create_directory(save_path)
        file_name: str = generate_datetime().strftime(f"%Y%m%d%H%M%S_{self.test_case_flag}.png")
        abs_save_path: str = os.path.join(save_path, file_name)
        self.ist_windows.CaptureToImage(savePath=abs_save_path)
        log.info(f"步骤截图文件绝对路径：{abs_save_path}")
        return abs_save_path

    # 登录
    def login(self, isCloseWindow: bool = False) -> None:
        """
        登录柜面系统
        :param isCloseWindow: 是否关闭窗口
        :return:
        """
        if isCloseWindow:
            self.close_tabitem()
        
        # 从 DataStore 获取用户名和密码
        data_store = DataStore()
        username: str = data_store.get_store("global_username") or ""
        password: str = data_store.get_store("global_password") or ""
        
        if not username or not password:
            raise ValueError("用户名或密码未设置，请通过命令行参数 --username 和 --password 传入")
        
        # 输入用户名
        edit_control = self.find_edit_control(Name="请输入用户工号", isloop=True)
        if edit_control:
            edit_control.GetValuePattern().SetValue("", waitTime=self.delay)
            edit_control.Click(waitTime=self.delay)
            edit_control.SendKeys(username, waitTime=self.delay)
            edit_control.SendKeys('{ENTER}', waitTime=self.delay)
            self.add_allure_step(stepName=f"输入用户名[{username}]成功", stepImge=True)
        
        # 输入密码
        password_control = self.find_edit_control(Name="请输入密码", isloop=True)
        if password_control:
            password_control.GetValuePattern().SetValue("", waitTime=self.delay)
            password_control.Click(waitTime=self.delay)
            password_control.SendKeys(password, waitTime=self.delay)
            password_control.SendKeys('{ENTER}', waitTime=self.delay)
            self.add_allure_step(stepName="输入密码成功", stepImge=True)
        
        time.sleep(self.delay * 2)

    # 打开交易页面
    def open_transaction_page(self, transaction_code: str) -> None:
        """
        打开交易页面
        :param transaction_code: 交易代码
        :return:
        """
        # 查找并点击交易代码对应的菜单项
        text_control = self.find_text_control(Name=transaction_code, isloop=True)
        if text_control:
            text_control.Click(waitTime=self.delay)
            self.add_allure_step(stepName=f"打开交易页面[{transaction_code}]成功", stepImge=True)
            time.sleep(self.delay * 2)
        else:
            raise UIElementNotFound(f"意外错误：交易代码[{transaction_code}]找不到")

    # 关闭标签页
    def close_tabitem(self) -> None:
        """
        关闭当前标签页
        :return:
        """
        try:
            # 查找关闭按钮或标签页
            close_btn = self.find_button_control(Name="关闭", isloop=False)
            if close_btn:
                close_btn.Click(waitTime=self.delay)
                self.add_allure_step(stepName="关闭标签页成功", stepImge=False)
            else:
                # 尝试按ESC键关闭
                pyautogui.press('esc')
                time.sleep(self.delay)
        except:
            log.info("关闭标签页失败或标签页不存在")

    # 关闭打印预览
    def close_print(self) -> None:
        """
        关闭打印预览窗口
        :return:
        """
        try:
            # 查找打印预览窗口的关闭按钮
            close_btn = self.find_button_control(Name="关闭", isloop=False)
            if close_btn:
                close_btn.Click(waitTime=self.delay)
                self.add_allure_step(stepName="关闭打印预览成功", stepImge=True)
            else:
                # 尝试按ESC键关闭
                pyautogui.press('esc')
                time.sleep(self.delay)
        except:
            log.info("关闭打印预览失败或打印预览窗口不存在")

    # 获取全局流水号
    def get_global_serial_no(self, name: str, value: str, seed: float = 0) -> str:
        """
        获取全局流水号并点击退出按钮
        :param name: 文本控件名称（包含流水号的控件）
        :param value: 退出按钮名称
        :param seed: 等待时间增加种子数
        :return: 全局流水号
        """
        glblSrlNo = ""
        try:
            # 查找包含流水号的文本控件
            text_control = self.find_text_control(Name=name, isloop=True)
            if text_control:
                # 尝试从文本控件中提取流水号
                text_content = text_control.Name
                # 查找流水号（通常是数字格式）
                pattern = r'\d{10,}'  # 匹配10位以上的数字
                matches = re.findall(pattern, text_content)
                if matches:
                    glblSrlNo = matches[0]
                
                # 点击退出按钮
                exit_btn = self.find_button_control(Name=value, isloop=True)
                if exit_btn:
                    exit_btn.Click(waitTime=self.delay + seed)
                    self.add_allure_step(stepName=f"点击[{value}]按钮成功，全局流水号：{glblSrlNo}", stepImge=True)
                    time.sleep(self.delay + seed)
        except Exception as e:
            log.error(f"获取全局流水号失败: {e}")
        
        return glblSrlNo


if __name__ == "__main__":
    bp = BasePage(test_case_name="666")
    bp.login()
