"""直接在 PyCharm 运行，或以命令行参数 1–4 选择项目。"""

import sys
from collections.abc import Callable
from campus.game import Game
from nabia.longmen_vs_nabiya import main_battle_loop
from petshop.my_pet_shop import main as open_shop
from pokemon.game import battle_loop


def main() -> None:
    projects: dict[str, tuple[str, Callable[[], object]]] = {
        "1": ("娜比娅偷吃事件", main_battle_loop),
        "2": ("校园·if 恋", Game().start),
        "3": ("宝可梦对战", battle_loop),
        "4": ("宠物商店", open_shop),
    }
    key = sys.argv[1] if len(sys.argv) > 1 else ""
    while key not in projects:
        for number, (name, _) in projects.items():
            print(number, name)
        key = input("输入项目编号，0 退出 > ").strip()
        if key == "0":
            return
    projects[key][1]()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n已退出")
