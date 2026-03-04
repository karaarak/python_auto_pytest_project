#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/14 16:32:58
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : FileUtils.py
@Software: PyCharm
"""

import os.path
import shutil
import zipfile


class FileUtils(object):

    @staticmethod
    def create_directory(path: str) -> bool:
        """
        在指定路径下创建目录
        :param path: 路径
        :return: 如果目录创建成功，则返回True，如果目录已经存在，则返回False
        """
        if not os.path.exists(path):
            os.makedirs(path)
            return True
        return False

    @staticmethod
    def delete_directory(path: str) -> bool:
        """
        删除指定路径的目录
        :param path: 路径
        :return: 如果目录删除成功，则返回True，如果目录不存在，则返回False
        """
        if os.path.exists(path) and os.path.isdir(path):
            try:
                shutil.rmtree(path=path)
                return True
            except NotADirectoryError as nde:
                raise NotADirectoryError(f"参数[path]必须是一个存在的目录：{nde}")
        return False

    @staticmethod
    def create_file(path: str) -> bool:
        """
        在指定路径下创建文件
        :param path: 路径
        :return: 如果文件创建成功，则返True，如果文件已经存在，则返回FFalse
        """
        if not os.path.exists(path):
            with open(file=path, mode="w", encoding="utf-8") as file:
                file.write("")
                return True
        return False

    @staticmethod
    def delete_file(path: str) -> bool:
        """
        删除指定路径的文件
        :param path: 路径
        :return: 如果文件删除成功，则返回True，如果文件不存在，则返回False
        """
        if os.path.exists(path) and os.path.isfile(path):
            try:
                os.remove(path=path)
                return True
            except OSError as ose:
                raise OSError(f"参数[path]必须是一个存在的文件路径：{ose}")
        return False

    @staticmethod
    def get_latest_file_name(path: str, filter_name: str) -> str:
        """
        获取指定目录下最后创建的文件名称
        :param path: 路径
        :param filter_name: 筛选的文件名称
        :return: 如果路径不存在或路径下没有文件则抛出FileNotFoundError异常错误
        """
        if not os.path.exists(path) or not os.path.isdir(path):
            raise FileNotFoundError("目录不存在或非目录")

        # 获取目录中所有的文件
        files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f)) and f.__contains__(filter_name)]
        # files = [i for i in files if i.__contains__(filter_name)]
        if not files:
            raise FileNotFoundError("目录为空")

        # 按创建时间排序，获取最后创建的文件名称
        latest_file = max(files, key=lambda f: os.path.getctime(os.path.join(path, f)))
        return latest_file

    @staticmethod
    def get_latest_dir_name(path: str) -> str:
        """
        获取指定目录下最后创建的目录名称
        :param path: 路径
        :return:
        """
        latest_dir = None
        latest_time = 0

        # 遍历指定目录下的所有子目录
        for entry in os.scandir(path):
            if entry.is_dir(follow_symlinks=False):
                # 获取目录的创建时间
                dir_time = entry.stat().st_ctime

                # 比较时间，如果当前目创建的时间晚于之前记录的，则更新记录
                if dir_time > latest_time:
                    latest_time = dir_time
                    latest_dir = entry.name

        return latest_dir

    @staticmethod
    def copy_file(src_file: str, dst_path: str):
        """
        从源目录拷贝文件到指定目录，并可重命名
        :param src_file: 源目录
        :param dst_path: 指定目录
        :return:
        """
        # 判断源目录文件是否存在
        if not os.path.exists(path=src_file) or not os.path.isfile(path=src_file):
            raise FileNotFoundError("文件路径不存在或非文件")

        shutil.copy2(src=src_file, dst=dst_path)

        return dst_path

    @staticmethod
    def zip_files(zip_file_name: str, zip_dir_path: str) -> str:
        """
        将zip_dir_path路径下的所有文件，压缩到一个zip_file_name的压缩文件中
        :param zip_file_name: 最终压缩文件名称
        :param zip_dir_path:  需要压缩的文件目录
        :return:
        """
        parent_name: str = os.path.dirname(zip_dir_path)
        with zipfile.ZipFile(file=zip_file_name, mode="w", compression=zipfile.ZIP_STORED) as zip:
            for root, dirs, files in os.walk(zip_dir_path):
                for file in files:
                    if str(file).startswith("~$"):
                        continue
                    filepath = os.path.join(root, file)
                    writepath = os.path.relpath(filepath, parent_name)
                    zip.write(filepath, writepath)
            zip.close()
        return zip_file_name


if __name__ == '__main__':
    # print(FileUtils.get_latest_file_name(r"E:\PClearingFile\output\share_cbc\acct\rcv\NUCP", "abc"))

    src = r"/media\template\CRMS\工作簿.xlsx"
    dst = r"/media\input\CRMS\工作簿1231323.xlsx"
    print(FileUtils.copy_file(src, dst))
    print(os.path.exists(dst))
