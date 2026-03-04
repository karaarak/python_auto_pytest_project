#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 13:36:04
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : assertion_manager.py
@Software: PyCharm
"""

import json
import os
from datetime import datetime

from common.LoggerUtils import log
from config.Configure import Path


class AssertionManager:
    # 默认文件名为 pending_assertions.json
    # 但允许用户通过 set_storage_path 自定义路径
    _state_path = os.path.join(os.getcwd(), "pending_assertions.json")

    @classmethod
    def set_storage_path(cls, path):
        """设置状态文件的绝对路径或相对于当前目录的路径"""
        if os.path.isabs(path):
            cls._state_path = path
        else:
            cls._state_path = os.path.join(os.getcwd(), path)

        # 确保目录存在
        os.makedirs(os.path.dirname(cls._state_path), exist_ok=True)
        log.info(f"状态文件路径已设置为: {cls._state_path}")

    @classmethod
    def get_storage_path(cls):
        """获取当前状态文件的完整路径"""
        return cls._state_path

    @classmethod
    def save_pending_assertion(cls, test_name, data):
        """保存待执行的断言"""
        # 确保目录存在（特别是第一次使用时）
        if not os.path.exists(os.path.dirname(cls._state_path)):
            os.makedirs(os.path.dirname(cls._state_path), exist_ok=True)

        pending = cls.load_all()
        entry = {"test_name": test_name, "data": data, "timestamp": datetime.now().isoformat()}
        pending.append(entry)

        with open(cls._state_path, 'w') as f:
            json.dump(pending, f, indent=2)
        log.info(f"已保存 {test_name} 的待执行断言")

    @classmethod
    def load_all(cls):
        """加载所有待执行断言"""
        try:
            # 确保文件存在
            if os.path.exists(cls._state_path):
                with open(cls._state_path, 'r') as f:
                    return json.load(f)
        except json.JSONDecodeError as e:
            log.error(f"状态文件格式错误: {str(e)}")
        except Exception as e:
            log.error(f"加载状态文件失败: {str(e)}")
        return []

    @classmethod
    def clear(cls):
        """清除状态文件"""
        try:
            if os.path.exists(cls._state_path):
                os.remove(cls._state_path)
                log.info(f"已清除状态文件: {cls._state_path}")
        except Exception as e:
            log.error(f"清除状态文件失败: {str(e)}")


if __name__ == '__main__':
    print(Path.TESTDATA_PATH)
    AssertionManager().set_storage_path(path=Path.TESTCASE_PATH + "\\" + "pending_assertions.json")
    AssertionManager().save_pending_assertion(test_name="a", data="1")
