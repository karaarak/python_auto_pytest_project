#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@DateTime: 2025/8/15 13:40:44
@Author  : huangxinyun
@Site    : python_auto_pytest_project
@File    : auxiliaryMethods.py
@Software: PyCharm
"""

import json
import re
from decimal import Decimal, ROUND_DOWN

from config.Configure import Setting

# 加载相关配置信息
setting: dict = Setting().setting
environment: dict = setting["environment"]
terminal: dict = setting["terminal"]
filePath: str = terminal["istroot"]
env: str = environment.get("env").replace("-", "_")
if env not in filePath:
    filePath += env


def format_amount(amount_str: str, currency: str, if_need: bool = True):
    """
    格式化金额，根据货币类型自动添加千分位和处理小数位。
    :param if_need: 判读是否需要按币种处理金额
    :param amount_str: 原始金额（字符串形式，可能带有千分位分隔符）
    :param currency: 货币类型（如 'JPY' 表示日元）
    :return: 格式化后的金额字符串
    """
    # 移除千分位分隔符并将字符串转为Decimal类型
    try:
        amount = Decimal(str(amount_str).replace(',', ''))
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid amount value: {amount_str}")
    if if_need:
        # 根据货币类型处理金额格式
        if 'JPY' in currency:  # 日元，取整并添加千分位
            formatted_amount = f"{amount.quantize(Decimal('1'), rounding=ROUND_DOWN):,}"
        else:  # 其他货币，保留两位小数并添加千分位
            formatted_amount = f"{amount.quantize(Decimal('0.01'), rounding=ROUND_DOWN):,}"
        return formatted_amount
    else:
        print(amount)
        return f"{amount.__str__()}"


# 更新柜面配置文件中卡号或存折号信息，输入卡号或存折号时柜面通过模拟器自动输入
def update_simulator_file(cardNum: str = None, passbookNum: str = None, voucherNum: str = None, stripe_card: str = None,
                          pvoucherNum: str = None, ppassbookNum: str = None):
    """

    :param cardNum: 卡号
    :param passbookNum: 存折号
    :return:
    """
    parameter_dict = {"card": {"jsonName": r"\fic.json", "replaceStr": f'"A":"{cardNum}","B":"{cardNum}=',
        "templateStr": r'"A":"([^"]*)","B":"([^"]*)='},
        "passbook": {"jsonName": r"\msf.json", "replaceStr": f'"Track2":"{passbookNum}=',
            "templateStr": r'"Track2":"([^"]*)='},
        "stripe_card": {"jsonName": r"\fic.json", "replaceStr": f'"A":"{stripe_card}","B":"{stripe_card}={voucherNum}',
            "templateStr": r'"A":"([^"]*)","B":"([^"]*)=([^"]*)'},
        "stripe_passbook": {"jsonName": r"\msf.json", "replaceStr": f'"Track2":"{ppassbookNum}={pvoucherNum}',
            "templateStr": r'"Track2":"([^"]*)=([^"]*)'}}

    # 卡号、折号配置文件不同
    if cardNum is not None:
        key = "card"
    elif passbookNum is not None:
        key = "passbook"
    elif voucherNum is not None and stripe_card is not None:
        key = "stripe_card"
    elif pvoucherNum is not None and ppassbookNum is not None:
        key = "stripe_passbook"
    else:
        raise UnboundLocalError("未传入对应参数")

    jsonName: str = parameter_dict[key]["jsonName"]
    replaceStr: str = parameter_dict[key]["replaceStr"]
    templateStr: str = parameter_dict[key]["templateStr"]
    # json文件对应路径
    jsonfilePath = filePath + r"\adaas\configurations\virtual" + jsonName

    try:
        with open(jsonfilePath, "r") as file:
            # 读取文件
            data = json.load(file)
            oldjsonStr = data["ReadInfo"]["return"]["resmsg"]
            # 替换内容
            newjsonStr = re.sub(templateStr, replaceStr, oldjsonStr)

        # 替换json文件中的卡号
        data["ReadInfo"]["return"]["resmsg"] = newjsonStr
        with open(jsonfilePath, "w+") as file:
            json.dump(data, file, indent=4)

    except Exception as e:
        raise e
    print(f"Successfully replaced the {jsonName} file.")
    return True


if __name__ == "__main__":
    # update_simulator_file(cardNum="6224490110777888")
    # update_simulator_file(passbookNum="317758271010064")
    update_simulator_file(pvoucherNum="000000000000661367", ppassbookNum="318613088410032")
