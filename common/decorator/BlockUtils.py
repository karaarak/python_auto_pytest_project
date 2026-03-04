#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : BlockUtils.py
@Software: PyCharm
"""

import functools
import threading
from typing import Dict, Any

"""
装饰器合集
1.单例模式装饰器
2.多线程会话状态所装饰器
"""
# 可用于单例类继承

class ClzSingleton(type):
    __instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls.__instances:
            # 如果类没有被创建过，则new一个新对象实例并存储在字典中
            cls.__instances[cls] = super().__call__(*args, **kwargs)
        return cls.__instances[cls]


# 通过装饰器完成单例模式
def singleton(cls):
    # 使用字典存储类对象的实例
    __instances: Dict[Any, Any] = {}

    def _singleton(*args, **kwargs):
        if cls not in __instances:
            # 如果类没有被创建过，则new一个新对象实例并存储在字典中
            __instances[cls] = cls(*args, **kwargs)
        return __instances[cls]

    return _singleton


# 通过装饰器完成状态锁模式
def ensure_lock(func):
    __lock = threading.Lock()

    @functools.wraps(func)
    def _wrapper(*args, **kwargs):
        # 利用上下文会话管理器，保证上锁和释放锁
        with __lock:
            return func(*args, **kwargs)

    return _wrapper