#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:11:21
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : Command.py
@Software: PyCharm
"""

import ctypes
import time
from typing import Union, Optional

import uiautomation as auto

from config.Configure import Setting


class Update(Setting):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    # 检查【WindowControl】控件
    def check_window_control(self, control) -> bool:
        try:
            if not control:
                return False
            elif not control.Exists(maxSearchSeconds=float(self.delay)):
                return False
            elif not control.IsEnabled:
                return False
            else:
                return control
        except Exception:
            return False

    # 查找【WindowControl】控件
    def find_update_window_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.WindowControl, bool]:
        if isloop:
            for i in range(self.retry // 2):
                update_window_control = auto.WindowControl(*args, maxSearchSeconds=self.delay, **kwargs)
                if self.check_window_control(control=update_window_control):
                    return update_window_control

            return False

        update_window_control = auto.WindowControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return self.check_window_control(control=update_window_control)

    # 开始更新
    def start_update_plugins(self) -> None:
        update_window = self.find_update_window_control(Name="自动更新", searchDepth=1, ClassName="#32770",
            LocalizedControlType="对话框", )
        # 如果 update_window 存在就需要更新
        if update_window:
            """
            - "自动更新" 对话框
                - "" 窗格
                    - "" 窗格
                        + "" 窗格
                        - "" 窗格             ——> footer (PaneControl)
                            - "" 窗格
                                + "开始更新(U)"   ——> start_button (ButtonControl)
            """
            footer = update_window.GetFirstChildControl().GetFirstChildControl().GetLastChildControl()
            start_button = footer.GetFirstChildControl().GetChildren()[0]
            if "开始更新" in start_button.Name:
                invoke = start_button.GetInvokePattern()
                invoke.Invoke(waitTime=self.delay + 5)
            else:
                raise NotImplementedError("更新客户端插件失败，未发现[开始更新]按钮")

    def start_smartimgscan_plugins(self) -> None:
        smmartimgNameList = ["smartimgscan", "信创影像控件"]

        for name in smmartimgNameList:
            # 关闭可能出现的更新错误弹窗
            smartimgscan_control = self.find_update_window_control(Name=name, ClassName="#32770", isloop=False,
                LocalizedControlType="对话框")

            if smartimgscan_control:
                smartimgscan_control.SetTopmost(waitTime=1)
                fix_btn = smartimgscan_control.ButtonControl()
                fix_btn.GetInvokePattern().Invoke(waitTime=1)
                break


class Command(Setting):
    """
    代码设计思想：
    1.读取setting.yaml配置文件中的容错机制（retry最大尝试数、delay每次尝试间隔）
    2.避免定义冲突将auto内置为类实例（方便定义和使用uiautomation库）
    3.通过ctypes实现屏幕滚动（负数向下滚动、整数向上滚动）
    4.将IST柜面设置为顶层（防止遮挡）
    5.为定位控件方法设置容错（可见、可交互则认为定位成功，如果主动拒绝容错则将间隔时间乘2）
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ist_auto = auto
        self.MOUSEEVENT_WHERE = 0x0800
        self.user32 = ctypes.windll.user32
        self.ist_windows = self.find_window_control(Name=self.title, searchDepth=1, ClassName="SWT_Window0")
        self.ist_windows.SetTopmost()
        self.ist_windows.Maximize()
        self.ist_pane = self.find_pane_control(ClassName="SWT_Window0")
        # 弃用，无法使用GetClickablePoint函数返回可点击点
        # self.ist_document = self.find_document_control(Name="赞同科技智能柜台")
        self.ist_document = self.find_document_control(Name="主应用")

    def check_control_status(self, control, seed: float = 0, isExists: bool = True, isEnabled: bool = True,
                             isOffScreen: bool = True, isClickPoint: bool = True) -> bool:
        """
        检查控件状态是否存在、启用、屏幕内可见、存在可点击点
        :param control: 控件
        :param seed: 等待时间种子数
        :param isExists: 是否检查控件存在
        :param isEnabled: 是否检查控件启用
        :param isOffScreen: 是否检查控件在屏幕内
        :param isClickPoint: 是否检查可点击点
        :return:
        """
        if not control:
            return False
        # 检查控件是否存在
        if isExists and not control.Exists(maxSearchSeconds=self.delay + seed):
            return False
        # 检查控件是否启用
        if isEnabled and not control.IsEnabled:
            return False
        # 检查控件是否可见
        if isOffScreen and control.IsOffscreen:
            return False
        # 检查控件是否存在可点击点
        if isClickPoint:
            clickable_point: tuple = control.GetClickablePoint()
            if not clickable_point or not clickable_point[-1] in (True,):
                return False
        # 检查控件的可点击点是否存在遮挡
        # print("----clickable_point", clickable_point)
        # x, y, z = clickable_point
        # if self.ist_auto.ControlFromPoint(x, y).ControlTypeName != control.ControlTypeName:
        #     return False

        return True

    # 查找【WindowControl】控件
    def find_window_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.WindowControl, bool]:
        if isloop:
            for i in range(self.retry):
                window_control: auto.WindowControl = self.ist_auto.WindowControl(*args, maxSearchSeconds=self.delay,
                                                                                 **kwargs)
                if self.check_control_status(control=window_control, isOffScreen=False, isClickPoint=False):
                    return window_control
            return False

        window_control: auto.WindowControl = self.ist_auto.WindowControl(*args, maxSearchSeconds=self.delay * 2,
                                                                         **kwargs)
        return window_control if self.check_control_status(control=window_control, seed=2, isOffScreen=False,
                                                           isClickPoint=False) else False

    # 查找【PaneControl】控件
    def find_pane_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.PaneControl, bool]:
        if isloop:
            for i in range(self.retry):
                pane_control: auto.PaneControl = self.ist_windows.PaneControl(*args, maxSearchSeconds=self.delay,
                                                                              **kwargs)
                if self.check_control_status(control=pane_control, isOffScreen=False, isClickPoint=False):
                    return pane_control
            return False

        pane_control: auto.PaneControl = self.ist_windows.PaneControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return pane_control if self.check_control_status(control=pane_control, seed=2, isOffScreen=False,
                                                         isClickPoint=False) else False

    # 查找【DocumentControl】控件
    def find_document_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.DocumentControl, bool]:
        if isloop:
            for i in range(self.retry):
                doc_control: auto.DocumentControl = self.ist_windows.DocumentControl(*args, maxSearchSeconds=self.delay,
                                                                                     **kwargs)
                if self.check_control_status(control=doc_control, isOffScreen=False, isClickPoint=False):
                    return doc_control
            return False

        doc_control: auto.DocumentControl = self.ist_windows.DocumentControl(*args, maxSearchSeconds=self.delay * 2,
                                                                             **kwargs)
        return doc_control if self.check_control_status(control=doc_control, seed=2, isOffScreen=False,
                                                        isClickPoint=False) else False

    def find_toolbar_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.ToolBarControl, bool]:
        if isloop:
            for i in range(self.retry):
                toolbar_control: auto.ToolBarControl = self.ist_auto.ToolBarControl(*args, maxSearchSeconds=self.delay,
                                                                                    **kwargs)
                if self.check_control_status(control=toolbar_control, isOffScreen=False, isClickPoint=False):
                    return toolbar_control
            return False

        toolbar_control: auto.ToolBarControl = self.ist_auto.ToolBarControl(*args, maxSearchSeconds=self.delay * 2,
                                                                            **kwargs)
        return toolbar_control if self.check_control_status(control=toolbar_control, seed=2, isOffScreen=False,
                                                            isClickPoint=False) else False

    # 查找【TextControl】控件
    def find_text_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.TextControl, bool]:
        if isloop:
            for i in range(self.retry):
                text_control: auto.TextControl = self.ist_pane.TextControl(*args, maxSearchSeconds=self.delay, **kwargs)
                if self.check_control_status(control=text_control, isOffScreen=False):
                    return text_control
            return False

        text_control: auto.TextControl = self.ist_pane.TextControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return text_control if self.check_control_status(control=text_control, seed=2, isOffScreen=False) else False

    # 查找【MenuItemControl】控件
    def find_menuitem_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.MenuItemControl, bool]:
        if isloop:
            for i in range(self.retry):
                menuitem_control: auto.MenuItemControl = self.ist_windows.MenuItemControl(*args,
                                                                                          maxSearchSeconds=self.delay,
                                                                                          **kwargs)
                if self.check_control_status(control=menuitem_control, isOffScreen=False):
                    return menuitem_control
            return False

        menuitem_control: auto.MenuItemControl = self.ist_windows.MenuItemControl(*args,
                                                                                  maxSearchSeconds=self.delay * 2,
                                                                                  **kwargs)
        return menuitem_control if self.check_control_status(control=menuitem_control, seed=2,
                                                             isOffScreen=False) else False

    # 查找【MenuItemControl】控件
    def find_Table_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.TableControl, bool]:
        if isloop:
            for i in range(self.retry):
                Table_control: auto.TableControl = self.ist_pane.TableControl(*args, maxSearchSeconds=self.delay,
                                                                              **kwargs)
                if self.check_control_status(control=Table_control, isOffScreen=False):
                    return Table_control
            return False

        Table_control: auto.TableControl = self.ist_pane.TableControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return Table_control if self.check_control_status(control=Table_control, seed=2, isOffScreen=False) else False

    # 查找【TabItemControl】控件
    def find_tabitem_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.TabItemControl, bool]:
        if isloop:
            for i in range(self.retry):
                tab_control: auto.TabItemControl = self.ist_pane.TabItemControl(*args, maxSearchSeconds=self.delay,
                                                                                **kwargs)
                if self.check_control_status(control=tab_control, isOffScreen=False):
                    return tab_control
            return False

        tab_control: auto.TabItemControl = self.ist_pane.TabItemControl(*args, maxSearchSeconds=self.delay * 2,
                                                                        **kwargs)
        return tab_control if self.check_control_status(control=tab_control, seed=2, isOffScreen=False) else False

    # 查找【TabControl】控件
    def find_tab_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.TabControl, bool]:
        if isloop:
            for i in range(self.retry):
                tab_control: auto.TabControl = self.ist_pane.TabControl(*args, maxSearchSeconds=self.delay, **kwargs)
                if self.check_control_status(control=tab_control, isOffScreen=False):
                    return tab_control
            return False

        tab_control: auto.TabControl = self.ist_pane.TabControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return tab_control if self.check_control_status(control=tab_control, seed=2, isOffScreen=False) else False

    # 查找【EditControl】控件
    def find_edit_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.EditControl, bool]:
        if isloop:
            for i in range(self.retry):
                edit_control: auto.EditControl = self.ist_pane.EditControl(*args, maxSearchSeconds=self.delay, **kwargs)
                if self.check_control_status(control=edit_control, isOffScreen=False):
                    return edit_control
            return False

        edit_control: auto.EditControl = self.ist_pane.EditControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return edit_control if self.check_control_status(control=edit_control, seed=2, isOffScreen=False) else False

    # 查找【ButtonControl】控件
    def find_button_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.ButtonControl, bool]:
        if isloop:
            for i in range(self.retry):
                btn_control: auto.ButtonControl = self.ist_pane.ButtonControl(*args, maxSearchSeconds=self.delay,
                                                                              **kwargs)
                if self.check_control_status(control=btn_control, isOffScreen=False):
                    return btn_control
            return False

        btn_control: auto.ButtonControl = self.ist_pane.ButtonControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return btn_control if self.check_control_status(control=btn_control, seed=2, isOffScreen=False) else False

    # 柜面待办消息
    def find_window_todo_task(self, *args, isloop: bool = True, **kwargs) -> Union[auto.TextControl, bool]:
        if isloop:
            for i in range(self.retry):
                text_control: auto.TextControl = self.ist_pane.TextControl(*args, maxSearchSeconds=self.delay, **kwargs)
                if self.check_control_status(control=text_control):
                    return text_control
            return False

        text_control: auto.TextControl = self.ist_pane.TextControl(*args, maxSearchSeconds=self.delay * 2, **kwargs)
        return text_control if self.check_control_status(control=text_control, seed=2) else False

    # 模拟鼠标滚动
    def mouse_scroll(self, delta: int, direction: str = "vertical", clickPointText: Optional[str] = None,
                     foundIndex: int = 1, funcName: Optional[str] = None, controlName: Optional[str] = None,
                     tag_foundIndex: int = 1, seed: float = 0.1) -> None:
        """
        模拟鼠标滚动操作（支持垂直/水平方向）

        :param delta: 滚动值（正数向右/下，负数向左/上）
        :param direction: 滚动方向 - "vertical"(垂直，默认) 或 "horizontal"(水平)
        :param clickPointText: 基准控件的文本（作为滚动起始点）
        :param foundIndex: 基准控件的索引（当有多个同名控件时）
        :param funcName: 查找目标控件的方法名（用于滚动到特定控件）
        :param controlName: 目标控件的名称
        :param tag_foundIndex: 目标控件的索引（当有多个同名控件时）
        :param seed: 操作间的等待时间（秒）
        """
        # if not funcName:
        #     self.user32.mouse_event(self.MOUSEEVENT_WHERE, 0, 0, delta, 0)
        #     time.sleep(seed)
        #     return
        #
        # text_control = self.find_text_control(Name=clickPointText, foundIndex=foundIndex, isloop=True).GetPattern(10000)
        # text_control.Invoke(waitTime=seed)
        # for x in range(self.retry):
        #     self.user32.mouse_event(self.MOUSEEVENT_WHERE, 0, 0, -120 if delta < 0 else 120, 0)
        #     control = getattr(self, funcName)(Name=controlName, tag_foundIndex=tag_foundIndex, isloop=False)
        #     if control:
        #         break

        MOUSEEVENTF_WHEEL = 0x0800  # 垂直滚动
        MOUSEEVENTF_HWHEEL = 0x01000  # 水平滚动

        # 1. 确定滚动类型和方向
        is_horizontal = direction.lower() == "horizontal"
        event_type = MOUSEEVENTF_HWHEEL if is_horizontal else MOUSEEVENTF_WHEEL

        if not funcName:
            self.user32.mouse_event(event_type, 0, 0, delta, 0)
            time.sleep(seed)
            return

        text_control = self.find_text_control(Name=clickPointText, foundIndex=foundIndex, isloop=True).GetPattern(10000)
        text_control.Invoke(waitTime=seed)
        for x in range(self.retry):
            self.user32.mouse_event(event_type, 0, 0, -120 if delta < 0 else 120, 0)
            control = getattr(self, funcName)(Name=controlName, tag_foundIndex=tag_foundIndex, isloop=False)
            if control:
                break

    # 查找【_HeaderControl】控件
    def find_head_control(self, *args, isloop: bool = True, **kwargs) -> Union[auto.HeaderControl, bool]:
        if isloop:
            for i in range(self.retry):
                head_control: auto.HeaderControl = self.ist_windows.HeaderControl(*args, maxSearchSeconds=self.delay,
                                                                                  **kwargs)
                if self.check_control_status(control=head_control, isOffScreen=False, isClickPoint=False):
                    return head_control
            return False

        head_control: auto.HeaderControl = self.ist_windows.HeaderControl(*args, maxSearchSeconds=self.delay * 2,
                                                                          **kwargs)
        return head_control if self.check_control_status(control=head_control, seed=2, isOffScreen=False,
                                                         isClickPoint=False) else False


if __name__ == '__main__':
    # cmd = Command()
    # edit = cmd.find_edit_control(Name="请输入用户工号")
    # edit.GetValuePattern().SetValue("666")

    upe = Update()
    upe.start_update_plugins()  # cmd.ist_windows.SetTopmost(False)
