if __name__ == "__main__" and not __package__:
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("pokemon.game", run_name="__main__")
    raise SystemExit

from collections.abc import Callable
import random
from .pokemon import Pokemon, Bulbasaur, Squirtle, Charmander, VulpixIce, PikaChu

ROSTER: tuple[Callable[[], Pokemon], ...] = (
    Bulbasaur,
    Squirtle,
    Charmander,
    VulpixIce,
    PikaChu,
)


def select(prompt: str, options: list[str], count: int = 1) -> list[int]:
    for i, name in enumerate(options, 1):
        print(i, name)
    while True:
        try:
            ids = [int(v) - 1 for v in input(prompt).split()]
            if len(ids) == len(set(ids)) == count and all(
                0 <= i < len(options) for i in ids
            ):
                return ids
        except ValueError:
            print("请输入数字")
        print(f"请选择 {count} 个不同的有效编号，用空格分隔")


def draft_phase() -> tuple[list[Pokemon], list[Pokemon]]:
    choices = [factory() for factory in ROSTER]
    ids = select(
        "选择三名队员，例如 1 3 5 > ",
        [f"{p.name}（{p.element.value}）" for p in choices],
        3,
    )
    return [choices[i] for i in ids], [f() for f in random.sample(ROSTER, 3)]


def act(actor: Pokemon, target: Pokemon, manual: bool) -> None:
    if not actor.is_alive() or not target.is_alive():
        return
    if actor.skip or actor.charging:
        skill = 2
    elif manual:
        skill = select("选择技能 > ", list(actor.skills))[0] + 1
    else:
        skill = random.randint(1, 2)
    actor.attack(skill, target)
    target.shield = False


def battle_loop() -> None:
    team, bot = draft_phase()
    print("电脑队伍", [p.name for p in bot])
    player = enemy = None
    for turn in range(1, 201):
        if not player or not player.is_alive():
            player = team[select("选择出战队员 > ", [p.name for p in team])[0]]
        if not enemy or not enemy.is_alive():
            enemy = random.choice(bot)
        print(
            f"第 {turn} 回合  我方 {player.name} {player.hp} HP  对方 {enemy.name} {enemy.hp} HP"
        )
        act(player, enemy, True)
        act(enemy, player, False)
        player.on_turn_end()
        enemy.on_turn_end()
        team = [p for p in team if p.is_alive()]
        bot = [p for p in bot if p.is_alive()]
        if not team or not bot:
            print(
                "平局" if not team and not bot else "玩家胜利" if team else "电脑胜利"
            )
            return
    print("回合上限，平局")


if __name__ == "__main__":
    battle_loop()
