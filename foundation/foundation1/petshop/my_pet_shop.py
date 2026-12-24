if __name__ == "__main__" and not __package__:
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("petshop.my_pet_shop", run_name="__main__")
    raise SystemExit

from .shop import MyAnimalShop


def main() -> None:
    while True:
        try:
            shop = MyAnimalShop(int(input("开店资金（元）> ")))
            break
        except ValueError:
            print("请输入非负整数")
    while True:
        print(shop)
        command = input(
            "进货，每只 150 元。输入 dog 2 或 cat 1，输入「购买完毕」开门 > "
        ).strip()
        if command == "购买完毕":
            break
        try:
            species, qty = command.split()
            shop.buy_new_pet(species, int(qty))
        except ValueError as exc:
            print("请检查品种、数量和余额", exc)
    for i in range(1, 4):
        while True:
            try:
                print(shop.receive_guest(input(f"第 {i} 位顾客姓名 > ")))
                break
            except ValueError as exc:
                print(exc)
        while True:
            print(shop)
            choice = input(
                "dog 250 元，cat 350 元，输入品种或「购买完毕」离店 > "
            ).strip()
            if choice == "购买完毕":
                break
            try:
                print("已售出", shop.sell(choice))
            except ValueError as exc:
                print(exc)
    print("今日结算", shop)
    for guest in shop.customers.values():
        print(guest)


if __name__ == "__main__":
    main()
