"""长门先手。攻击消耗防御，回合用尽则平局。"""

from typing import Literal
import random
import time

Action = Literal["attack", "defend", "special"]
NabiyaAction = Literal["attack", "defend"]
BattleResult = Literal["nagato", "nabiya", "draw"]
NAGATO_MAX_HP, NABIYA_MAX_HP = 115, 105
NAGATO_ATTACK_DICE, NAGATO_DEFEND_DICE = 3, 2
NABIYA_ATTACK_DICE, NABIYA_DEFEND_DICE = 3, 2
SPECIAL_ATTACK_DAMAGE = 24
SPECIAL_ATTACK_SUCCESS_RATE = 0.45
CRITICAL_HIT_THRESHOLD = 15
NAGATO_LOW_HP_THRESHOLD = 30
NABIYA_SPECIAL_HP_THRESHOLD = 20
NABIYA_DEFEND_HP_THRESHOLD = 40
MAX_BATTLE_TURNS = 50


def display_status(character_name: str, current_hp: int, max_hp: int) -> None:
    if max_hp <= 0:
        raise ValueError("生命上限必须为正")
    print(f"[{character_name}]HP: {current_hp} / {max_hp}")


def roll_dice(num_dice: int) -> int:
    if num_dice < 0:
        raise ValueError("骰子数量不能为负")
    total = 0
    while num_dice > 0:
        total += random.randint(1, 6)
        num_dice -= 1
    return total


def choose_nagato_action(nagato_hp: int, nabiya_hp: int) -> Action:
    if nagato_hp < NAGATO_LOW_HP_THRESHOLD:
        return "defend"
    elif nabiya_hp < NABIYA_SPECIAL_HP_THRESHOLD:
        return "special"
    else:
        return "attack"


def calculate_attack_damage(num_dice: int) -> int:
    return roll_dice(num_dice)


def calculate_defense_value(num_dice: int) -> int:
    return roll_dice(num_dice)


def check_critical_hit(base_damage: int) -> bool:
    return base_damage >= CRITICAL_HIT_THRESHOLD


def nabiya_ai_action(nabiya_hp: int) -> NabiyaAction:
    return "defend" if nabiya_hp <= NABIYA_DEFEND_HP_THRESHOLD else "attack"


def calculate_final_damage(base_damage: int, defense_bonus: int) -> int:
    if min(base_damage, defense_bonus) < 0:
        raise ValueError("伤害和防御不能为负")
    return max(0, base_damage - defense_bonus)


def apply_damage(current_hp: int, base_damage: int, defense_bonus: int = 0) -> int:
    return max(0, current_hp - calculate_final_damage(base_damage, defense_bonus))


def is_battle_over(nagato_hp: int, nabiya_hp: int) -> bool:
    return min(nagato_hp, nabiya_hp) <= 0


def get_battle_result(nagato_hp: int, nabiya_hp: int) -> BattleResult:
    if nagato_hp > 0 >= nabiya_hp:
        return "nagato"
    if nabiya_hp > 0 >= nagato_hp:
        return "nabiya"
    return "draw"


def main_battle_loop(
    pause_seconds: float = 0.0, max_turns: int = MAX_BATTLE_TURNS
) -> BattleResult:
    if pause_seconds < 0 or max_turns < 1:
        raise ValueError("暂停时间不能为负，至少需要一回合")
    nagato, nabiya = NAGATO_MAX_HP, NABIYA_MAX_HP
    guard = enemy_guard = 0
    turn = 1
    while not is_battle_over(nagato, nabiya) and turn <= max_turns:
        print(f"第 {turn} 回合")
        display_status("长门", nagato, NAGATO_MAX_HP)
        display_status("娜比娅", nabiya, NABIYA_MAX_HP)
        action = choose_nagato_action(nagato, nabiya)
        if action == "defend":
            guard = calculate_defense_value(NAGATO_DEFEND_DICE)
            print("长门防御", guard)
        else:
            if action == "special":
                damage = (
                    SPECIAL_ATTACK_DAMAGE
                    if random.random() < SPECIAL_ATTACK_SUCCESS_RATE
                    else 0
                )
                print("特殊攻击命中" if damage else "特殊攻击落空")
            else:
                damage = calculate_attack_damage(NAGATO_ATTACK_DICE)
                if check_critical_hit(damage):
                    damage *= 2
                    print("暴击！")
            new_hp = apply_damage(nabiya, damage, enemy_guard)
            print("娜比娅损失", nabiya - new_hp, "HP")
            nabiya, enemy_guard = new_hp, 0
        if is_battle_over(nagato, nabiya):
            break
        if nabiya_ai_action(nabiya) == "attack":
            new_hp = apply_damage(
                nagato, calculate_attack_damage(NABIYA_ATTACK_DICE), guard
            )
            print("长门损失", nagato - new_hp, "HP")
            nagato = new_hp
        else:
            enemy_guard = calculate_defense_value(NABIYA_DEFEND_DICE)
            print("娜比娅防御", enemy_guard)
        guard = 0
        turn += 1
        if pause_seconds:
            time.sleep(pause_seconds)
    result = get_battle_result(nagato, nabiya)
    print({"nagato": "长门胜利", "nabiya": "娜比娅胜利", "draw": "平局"}[result])
    return result
