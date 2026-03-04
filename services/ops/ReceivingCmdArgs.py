#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 10:12:37
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : ReceivingCmdArgs.py
@Software: PyCharm
"""

import argparse


class ReceivingCmdArgs(object):

    @staticmethod
    def receiving():
        parsers = argparse.ArgumentParser(description="接受命令行参数对象")
        # parsers.add_argument('--env', type=str, dest='env', required=True, help="本次任务执行的环境")
        parsers.add_argument('--path', type=str, dest='path', required=True, help="本次任务执行的Excel文件路径")
        parsers.add_argument('--sheet', type=str, dest='sheet', required=True, help="本次任务执行的Excel文件Sheet名称")
        parsers.add_argument('--delay', type=str, dest="delay", required=True, help="本次任务执行时每次重试间隔秒数")
        parsers.add_argument('--reruns', type=str, dest="reruns", required=True, help="本次任务执行时失败重试次数")
        parsers.add_argument('--maxfail', type=str, dest="maxfail", required=True,
                             help="本次任务执行时允许的累计最大失败次数")
        parsers.add_argument('--taskmk', type=str, dest="taskmk", required=True, help="本次任务执行的自定义标记")
        parsers.add_argument('--tasktp', type=str, dest="tasktp", required=True, help="本次任务执行的业务类别")
        parsers.add_argument('--taskid', type=str, dest="taskid", required=True, help="本次任务执行的唯一标识")
        parsers.add_argument('--username', type=str, dest="username", required=True, help="用户名")
        parsers.add_argument('--password', type=str, dest="password", required=True, help="密码")
        parsers.add_argument('--company', type=str, dest="company", required=True, help="机构名")
        args = parsers.parse_args()
        return args.__dict__


if __name__ == '__main__':
    rc = ReceivingCmdArgs()
    print(rc.receiving())
