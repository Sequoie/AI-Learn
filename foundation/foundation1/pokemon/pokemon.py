"""保留原有五个角色，统一命中判定与状态结算。"""

from __future__ import annotations
import random
from .element import Element


class Pokemon:
    def __init__(
        self,
        name: str,
        hp: int,
        atk: int,
        def_val: int,
        dodge: float,
        element: Element,
        skills: tuple[str, str],
    ) -> None:
        self.name = name
        self.hp = self.max_hp = hp
        self.base_atk = atk
        self.def_val = def_val
        self.base_dodge = dodge
        self.element = element
        self.skills = skills
        self.fire_layers = 0
        self.burn = 0
        self.poison = False
        self.seed_turns = 0
        self.seed_owner: Pokemon | None = None
        self.skip = False
        self.shield = False
        self.charging = False
        self.slow = 0

    @property
    def current_atk(self) -> float:
        return self.base_atk * (1 + self.fire_layers / 10)

    def is_alive(self) -> bool:
        return self.hp > 0

    def lose(self, amount: int) -> int:
        actual = min(amount, self.hp)
        self.hp -= actual
        print(f"{self.name} 损失 {actual} HP，剩余 {self.hp}/{self.max_hp}")
        return actual

    def heal(self, amount: int) -> None:
        if self.is_alive() and self.hp < self.max_hp:
            actual = min(self.max_hp - self.hp, amount)
            self.hp += actual
            print(f"{self.name} 恢复 {actual} HP")

    def hit(
        self,
        target: Pokemon,
        power: float,
        *,
        counter: bool = False,
        extra_dodge: float = 0,
    ) -> bool:
        if not self.is_alive() or not target.is_alive():
            return False
        chance = 0 if target.slow else target.base_dodge + extra_dodge
        if random.random() < chance:
            print(f"{target.name} 闪避")
            if target.element == Element.ELECTRIC and not counter:
                print("闪避反击！")
                target.hit(self, 1, counter=True)
            return False
        damage = max(
            0.0,
            self.current_atk * power * self.element.get_multiplier(target.element)
            - target.def_val,
        )
        if target.element == Element.WATER and random.random() < 0.5:
            damage *= 0.7
        if target.shield:
            damage *= 0.5
        if target.lose(max(1, int(damage))):
            if self.element == Element.FIRE:
                self.fire_layers = min(4, self.fire_layers + 1)
            if target.element == Element.ICE and random.random() < 0.3:
                self.slow = 2
                print(f"{self.name} 减速，两回合无法闪避")
        return True

    def attack(self, skill_index: int, target: Pokemon) -> None:
        if not self.is_alive() or not target.is_alive():
            return
        if self.skip:
            self.skip = False
            print(f"{self.name} 无法行动")
            return
        if self.charging:
            skill_index = 2
        if skill_index not in (1, 2):
            raise ValueError("技能编号应为 1 或 2")
        print(f"{self.name} 使用了{self.skills[skill_index - 1]}")
        self.use_skill(skill_index, target)

    def use_skill(self, index: int, target: Pokemon) -> None:
        raise NotImplementedError

    def on_turn_end(self) -> None:
        if self.poison and self.is_alive():
            self.lose(self.max_hp // 10)
        if self.burn and self.is_alive():
            self.lose(10)
            self.burn -= 1
        if self.seed_turns and self.seed_owner and self.is_alive():
            self.seed_owner.heal(self.lose(self.max_hp // 10))
            self.seed_turns -= 1
        if self.element == Element.GRASS:
            self.heal(self.max_hp // 10)
        self.slow = max(0, self.slow - 1)


class Bulbasaur(Pokemon):
    def __init__(self) -> None:
        super().__init__(
            "妙蛙种子", 100, 35, 10, 0.1, Element.GRASS, ("种子炸弹", "寄生种子")
        )

    def use_skill(self, index: int, target: Pokemon) -> None:
        if index == 2:
            target.seed_owner = self
            target.seed_turns = 3
        elif self.hit(target, 1) and random.random() < 0.15:
            target.poison = True
            print("种子炸弹使对手中毒")


class Squirtle(Pokemon):
    def __init__(self) -> None:
        super().__init__("杰尼龟", 80, 25, 20, 0.2, Element.WATER, ("水枪", "护盾"))

    def use_skill(self, index: int, target: Pokemon) -> None:
        if index == 2:
            self.shield = True
        else:
            self.hit(target, 1.4)


class Charmander(Pokemon):
    def __init__(self) -> None:
        super().__init__("小火龙", 80, 35, 15, 0.1, Element.FIRE, ("火花", "蓄能爆炎"))

    def use_skill(self, index: int, target: Pokemon) -> None:
        if index == 2 and not self.charging:
            self.charging = True
            print("蓄力中，下次行动释放")
            return
        self.charging = False
        heavy = index == 2
        if self.hit(
            target, 3 if heavy else 1, extra_dodge=0.2 if heavy else 0
        ) and random.random() < (0.8 if heavy else 0.1):
            target.burn = 2
            print("烧伤持续两回合")


class VulpixIce(Pokemon):
    def __init__(self) -> None:
        super().__init__(
            "阿罗拉六尾", 85, 30, 12, 0.15, Element.ICE, ("细雪", "绝对零度")
        )

    def use_skill(self, index: int, target: Pokemon) -> None:
        if (
            self.hit(target, 1 if index == 1 else 1.5)
            and index == 2
            and random.random() < 0.4
        ):
            target.skip = True
            print("冰冻，对手跳过下一次行动")


class PikaChu(Pokemon):
    def __init__(self) -> None:
        super().__init__(
            "皮卡丘", 80, 35, 5, 0.3, Element.ELECTRIC, ("十万伏特", "电光一闪")
        )

    def use_skill(self, index: int, target: Pokemon) -> None:
        if index == 1:
            if self.hit(target, 1.4) and random.random() < 0.1:
                target.skip = True
                print("麻痹，对手跳过下一次行动")
        else:
            self.hit(target, 1)
            if random.random() < 0.1:
                self.hit(target, 1)
