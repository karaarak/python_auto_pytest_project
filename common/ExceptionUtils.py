#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : ExceptionUtils.py
@Software: PyCharm
"""

from common.LoggerUtils import log


class ResponseCodeError(Exception):
    def __init__(self, message, status_code, reason):
        super(ResponseCodeError, self).__init__(message)
        self.message = message
        self.status_code = status_code
        self.reason = reason
        self._error = f'错误[5001]：{self.message}，响应状态码：{self.status_code}，响应状态信息：{self.reason}'
        log.error(self._error)

    def __str__(self):
        return self._error


class ResponseOtherError(Exception):
    def __init__(self, message, reason):
        super(ResponseOtherError, self).__init__(message)
        self.message, self.reason = message, reason
        self._error = f'错误[5002]：{self.message}，异常信息：{self.reason}'
        log.error(self._error)

    def __str__(self):
        return self._error


class ResponseInvalidError(Exception):
    def __init__(self, message, reason):
        super(ResponseInvalidError, self).__init__(message)
        self.message, self.reason = message, reason
        self._error = f'错误[5003]：{self.message}，异常信息：{self.reason}'
        log.error(self._error)

    def __str__(self):
        return self._error


class StringLengthException(Exception):
    def __init__(self, message, length):
        super(StringLengthException, self).__init__(message)
        self.message, self.length = message, length
        self._error = f'错误[9001]：{self.message}，字符串的长度为：{self.length}'
        log.error(self._error)

    def __str__(self):
        return self._error


class ParameterError(Exception):
    def __init__(self, message):
        super(ParameterError, self).__init__(message)
        self.message = message
        self._error = f'错误[9002]：{self.message}'
        log.error(self._error)

    def __str__(self):
        return self._error


class UIElementNotFound(Exception):
    def __init__(self, message):
        super(UIElementNotFound, self).__init__(message)
        self.message = message
        self._error = f'错误[9003]：{self.message}'
        log.error(self._error)

    def __str__(self):
        return self._error


class QuerySetIsEmpty(Exception):
    def __init__(self, message):
        super(QuerySetIsEmpty, self).__init__(message)
        self.message = message
        self._error = f'错误[9004]：{self.message}'
        log.error(self._error)

    def __str__(self):
        return self._error


class UpdateDataBaseError(Exception):
    def __init__(self, message):
        super(UpdateDataBaseError, self).__init__(message)
        self.message = message
        self._error = f'错误[9005]：{self.message}'
        log.error(self._error)

    def __str__(self):
        return self._error


if __name__ == '__main__':

    try:
        num = input('请输入一个字符串：')
        if len(num) > 5:
            raise StringLengthException('字符串的长度超过5', len(num))
        print(111)
    except StringLengthException as ex:
        print('有异常出现，异常信息是：%s' % ex)
