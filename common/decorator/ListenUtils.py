#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:33:13
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : ListenUtils.py
@Software: PyCharm
"""

import functools
import time

from common.LoggerUtils import log

"""
装饰器合集
1.失败重试装饰器
2.接口请求耗时装饰器
3.接口请求响应日志记录装饰器
"""


# 通过装饰器完成重试机制
def retry(retries: int = 3, delay: float = 1):
    # 校验重试的参数，参数值不正确时使用默认参数
    if retries < 1 or delay <= 0:
        retries = 3
        delay = 1

    def _decorator(func):
        @functools.wraps(func)
        def _wrapper(*args, **kwargs):
            for i in range(retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if i == retries:
                        log.info(f"Error: {repr(e)}")
                        log.info(f"{func.__name__}()：执行失败，已重试：{retries}次！")
                        break
                    else:
                        log.info(
                            f"Error: {func.__name__}()：{repr(e)}，{delay}秒后，将进行第[{i + 1}/{retries}]次重新执行！")
                        time.sleep(delay)

        return _wrapper

    return _decorator


# 通过装饰器完成函数执行超时记录
def execution_duration(number: int = 60):
    def _decorator(func):
        def _wrapper(*args, **kwargs):
            _result = func(*args, **kwargs)
            _run_time = _result.get("response_time")
            # 计算时间戳（毫秒级），如果时间大于number，则打印提示日志
            if _run_time > number:
                _log_message = f"\n================================================\n" \
                               f"测试用例执行时间超出：{number}s\n" \
                               f"测试用例实际执行时间：{_run_time}ms\n" \
                               f"测试用例请求方式反馈：{kwargs.get('method')}\n" \
                               f"测试用例请求地址反馈：{kwargs.get('url')}\n" \
                               f"测试用例请求数据反馈：{kwargs.get('params') or kwargs.get('json') or kwargs.get('data')}" \
                               f"\n================================================\n"
                log.info(_log_message)
            return _result

        return _wrapper

    return _decorator


# 通过装饰器完成日志记录
def request_decorator(switch: bool = True):
    def _decorator(func):
        @functools.wraps(func)
        def _wrapper(*args, **kwargs):
            _result = func(*args, **kwargs)
            # 判断日志开关状态
            if switch:
                _log_message = f"\n================================================\n" \
                               f"接口请求：\n" \
                               f"请求地址：{kwargs.get('url')}\n" \
                               f"请求头部：{kwargs.get('headers')}\n" \
                               f"请求方式：{kwargs.get('method')}\n" \
                               f"请求参数类型：{kwargs.get('params_type')}\n" \
                               f"请求参数内容：{kwargs.get('params_data')}\n" \
                               f"接口请求：\n" \
                               f"响应代码：{kwargs['response'].get('response_code')}\n" \
                               f"响应内容：{kwargs['response'].get('response_json')}\n" \
                               f"响应耗时：{kwargs['response'].get('response_time')}" \
                               f"\n================================================\n"
                log.info(_log_message)
            return _result

        return _wrapper

    return _decorator
