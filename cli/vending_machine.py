# -*- coding: utf-8 -*-
"""自动贩卖机核心逻辑：商品管理、投币、选购、找零、交易记录。"""

from datetime import datetime


class Product:
    """商品：编号、名称、价格（元）、库存。"""

    def __init__(self, code, name, price, stock):
        self.code = code
        self.name = name
        self.price = round(float(price), 2)
        self.stock = int(stock)

    def __repr__(self):
        return (f"Product(code={self.code!r}, name={self.name!r}, "
                f"price={self.price}, stock={self.stock})")


class VendingMachine:
    """贩卖机状态与业务规则。"""

    # 接受的硬币 / 纸币面额（元）
    ACCEPTED_COINS = {0.5, 1, 2, 5, 10, 20}

    def __init__(self):
        self._products = {}        # code -> Product
        self._balance = 0.0        # 当前已投金额（元）
        self._transactions = []    # 交易记录

    # ---------- 商品管理 ----------
    def add_product(self, code, name, price, stock):
        """新增商品；编号已存在时追加库存。"""
        if code in self._products:
            self._products[code].stock += stock
        else:
            self._products[code] = Product(code, name, price, stock)

    def restock(self, code, amount):
        """对已有商品补货。"""
        if code not in self._products:
            raise KeyError(f"商品 {code} 不存在")
        self._products[code].stock += amount

    def list_products(self):
        return list(self._products.values())

    def get_product(self, code):
        return self._products.get(code)

    # ---------- 投币 ----------
    @property
    def balance(self):
        return round(self._balance, 2)

    def insert_money(self, amount):
        """投入面额，返回 (是否成功, 提示信息)。"""
        try:
            amount = round(float(amount), 2)
        except (TypeError, ValueError):
            return False, "金额无效，请输入数字"
        if amount <= 0:
            return False, "金额必须大于 0"
        if amount not in self.ACCEPTED_COINS:
            return False, f"不支持面额 {amount} 元，支持：{sorted(self.ACCEPTED_COINS)}"
        self._balance = round(self._balance + amount, 2)
        return True, f"已投入 {amount} 元，当前余额 {self.balance} 元"

    # ---------- 购买 ----------
    def purchase(self, code):
        """选购商品，返回 dict：success / message / change。"""
        product = self._products.get(code)
        if product is None:
            return {"success": False, "message": f"商品编号 {code} 不存在"}
        if product.stock <= 0:
            return {"success": False, "message": f"{product.name} 已售罄"}
        if self._balance < product.price:
            return {"success": False,
                    "message": f"余额不足，{product.name} 单价 {product.price} 元，"
                               f"当前余额 {self.balance} 元"}

        self._balance = round(self._balance - product.price, 2)
        product.stock -= 1
        change = self.balance
        record = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "code": product.code,
            "name": product.name,
            "price": product.price,
            "change": change,
        }
        self._transactions.append(record)
        # 出货后余额保留在机内，可继续购买或通过 refund 找零
        return {"success": True,
                "message": f"已出货：{product.name}，扣款 {product.price} 元",
                "change": change}

    # ---------- 找零 ----------
    def refund(self):
        """退还机内余额，返回找零金额。"""
        change = self.balance
        self._balance = 0.0
        return change

    # ---------- 记录 ----------
    def transactions(self):
        return list(self._transactions)
