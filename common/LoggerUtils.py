#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : LoggerUtils.py
@Software: PyCharm
"""

import logging
import os
import time
import traceback
from datetime import datetime
from logging import handlers

from config.Configure import Path, Setting


class LoggerUtils(Setting):
    """
    日志收集工具类
    1.创建控制台处理器
    2.创建文件处理器
    3.创建格式器
    4.创建日志收集器并添加处理器
    """
    "用于存储该类的唯一实例"
    __instance = None

    "重写父类的__new__方法，实现单例模式"

    def __new__(cls, *args, **kwargs) -> object:
        if not cls.__instance:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def __init__(self, *args, **kwargs):
        """
        日志收集工具类的初始化函数
        """
        super().__init__(*args, **kwargs)
        self.__get_setting()
        self.file_fmt = None
        self.console_fmt = None
        self.file_handler = None
        self.console_handler = None
        self.log = logging.getLogger()
        # 创建handlers之前，将已经存在的移除，再重新创建，可以防止日志重复
        while self.log.hasHandlers():
            for handler in self.log.handlers:
                self.log.removeHandler(handler)
        # 设置日志信息等级
        self.log.setLevel(level='INFO')

    def __get_setting(self) -> None:
        self.timed_rotating, self.timed_rotating_fmt = {"周": ["W0", "%Y-%m-%d %Uw"], "天": ["D", "%Y-%m-%d"],
            "时": ["H", "%Y-%m-%d %H"], "分": ["M", "%Y-%m-%d %H:%M"], "秒": ["S", "%Y-%m-%d %H:%M:%S"], }.get(
            self.setting_logger["timed_rotating"])

        self.file_name_suffix = self.setting_logger["file_name_suffix"]
        self.file_name_prefix = self.setting_logger["file_name_prefix"]
        if self.file_name_suffix in ("True", True):
            self.file_name_prefix += " " + datetime.now().strftime(self.timed_rotating_fmt)

        self.file_root = Path.OUTPUT_LOGS_PATH
        self.file_path = os.path.join(self.file_root, self.file_name_prefix + ".log")
        self.backup_count = self.setting_logger["backup_count"]

    def console_handle(self):
        """
        创建控制台处理器
        :return:
        """
        self.console_handler = logging.StreamHandler()
        # 设置格式器
        self.console_handler.setFormatter(self.get_formatter[0])
        # 返回作用给日志器使用
        return self.console_handler

    def file_handle(self):
        """
        创建文件处理器
        :return:
        """
        try:
            # 判断是否已经生成日志文件存放目录
            if not os.path.exists(self.file_root):
                os.makedirs(self.file_root)
        except OSError:
            pass
        self.file_handler = handlers.TimedRotatingFileHandler(filename=self.file_path, # when 参数决定了何时轮转（分割）ri zhi日志文件
            # W每周轮转一次ri zh（间隔为0表示周一，1表示周二，以此类推）
            # D每天轮转一次
            # H每小时轮转一次
            # M每分钟轮转一次
            # S每秒钟轮转一次
            when=self.timed_rotating, # 保留的备份日志文件的数量
            # 当超过这个数量时，最旧的备份文件将会被删除
            # 默认值为0表示不保留备份
            backupCount=int(self.backup_count), encoding="utf-8")
        # 设置格式器
        self.file_handler.setFormatter(self.get_formatter[1])
        # 返回作用给日志器使用
        return self.file_handler

    @property
    def get_formatter(self):
        """
        创建格式器
        :return:
        """
        self.console_fmt = logging.Formatter(
            fmt='%(asctime)s -> %(filename)-20s [line:%(lineno)-3d] -> %(levelname)-5s -> %(message)s')
        self.file_fmt = logging.Formatter(
            fmt='%(asctime)s -> %(filename)-20s [line:%(lineno)-3d] -> %(levelname)-5s -> %(message)s')
        # 返回作用给控制台处理器、文件处理器使用
        return self.console_fmt, self.file_fmt

    # @singleton
    def get_log(self):
        """日志器添加处理器"""
        self.log.addHandler(self.console_handle())
        self.log.addHandler(self.file_handle())
        return self.log


log = LoggerUtils().get_log()

if __name__ == '__main__':
    log = LoggerUtils().get_log()
    log.info('提示信息')
    log.info('提示信息')
    log.info('提示信息')
    log.info('提示信息')
    log.error('错误信息')
    try:
        int('hello world')
    except ValueError as e:
        print('在此处进行异常的处理')
        # 将错误信息写入日志文件
        log.error(traceback.format_exc())

    time.sleep(3)
    print('测试是否被异常中断')
