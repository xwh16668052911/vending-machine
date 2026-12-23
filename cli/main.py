# -*- coding: utf-8 -*-
"""自动贩卖机控制台交互入口。"""

from vending_machine import VendingMachine


def show_products(vm):
    products = vm.list_products()
    if not products:
        print("暂无商品")
        return
    print("\n编号 | 名称   | 单价(元) | 库存")
    print("-" * 34)
    for p in products:
        print(f"{p.code:^4} | {p.name:<6} | {p.price:^8.2f} | {p.stock}")


def main():
    vm = VendingMachine()
    # 初始商品
    vm.add_product("A1", "可乐", 3.5, 10)
    vm.add_product("A2", "矿泉水", 2.0, 15)
    vm.add_product("A3", "薯片", 5.0, 8)
    vm.add_product("B1", "巧克力", 6.5, 6)
    vm.add_product("B2", "咖啡", 8.0, 5)

    actions = {
        "1": "浏览商品",
        "2": "投币",
        "3": "选择商品购买",
        "4": "退币找零",
        "5": "查看交易记录",
        "0": "退出",
    }

    while True:
        print("\n===== 自动贩卖机 =====")
        for k, v in actions.items():
            print(f"{k}. {v}")
        print(f"当前余额：{vm.balance} 元")

        choice = input("请输入选项：").strip()

        if choice == "1":
            show_products(vm)

        elif choice == "2":
            amount = input("请输入面额（0.5/1/2/5/10/20 元）：").strip()
            _, msg = vm.insert_money(amount)
            print(msg)

        elif choice == "3":
            show_products(vm)
            code = input("请输入要购买的商品编号：").strip().upper()
            result = vm.purchase(code)
            print(result["message"])
            if result["success"] and result["change"] > 0:
                print(f"机内剩余余额 {result['change']} 元，可继续购买或选择退币找零")

        elif choice == "4":
            change = vm.refund()
            print(f"已退还 {change} 元")

        elif choice == "5":
            records = vm.transactions()
            if not records:
                print("暂无交易记录")
            else:
                print("\n时间            | 编号 | 名称   | 单价 | 找零余额")
                for r in records:
                    print(f"{r['time']} | {r['code']} | {r['name']} | "
                          f"{r['price']} | {r['change']}")

        elif choice == "0":
            change = vm.refund()
            if change > 0:
                print(f"退出前退还余额 {change} 元")
            print("再见！")
            break

        else:
            print("无效选项，请重新输入")


if __name__ == "__main__":
    main()
