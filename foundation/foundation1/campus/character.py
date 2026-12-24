# character.py
from .story import DIALOGUES, GIFT_EFFECTS
import random


class Character:
    def __init__(self, name: str, role: str, affinity: int = 0) -> None:
        self.name = name
        self.role = role
        self.affinity = affinity

    def talk(self) -> None:
        """和角色聊天，增加好感"""
        dialogue_list = DIALOGUES[self.name]
        dialogue = random.choice(dialogue_list)  # 随机选择一条对话
        print(f"\n{self.name}：『{dialogue['text']}』")
        print("A:", dialogue["optionA"])
        print("B:", dialogue["optionB"])
        choice = input("请选择 A/B：").upper()
        # 假设选择 optionA 增加较多好感
        if choice == "A":
            self.change_affinity(5)
        elif choice == "B":
            self.change_affinity(1)
        else:
            print("无效输入，好感度未变化")

    def give_gift(self, gift: str) -> None:
        """送礼物，根据字典增加好感"""
        if gift not in GIFT_EFFECTS:
            print("请从礼物清单中选择")
            return
        print(f"\n你送给 {self.name} 一份 {gift}。")
        effects = GIFT_EFFECTS.get(gift, {})
        value = effects.get(self.name, effects.get("default", 0))
        self.change_affinity(value)

    def change_affinity(self, value: int) -> None:
        """更新好感度，显示变化过程"""
        old_affinity = self.affinity  # 记录修改前的好感度
        self.affinity = max(0, min(100, self.affinity + value))
        value = self.affinity - old_affinity
        if value >= 0:
            print(f"{self.name} 的好感度 +{value}：{old_affinity} -> {self.affinity}")
        else:
            print(f"{self.name} 的好感度 {value}：{old_affinity} -> {self.affinity}")

    def check_ending(self) -> bool:
        """检查是否达到结局"""
        if self.affinity >= 100:
            print(f"\n恭喜！你和 {self.name} 的故事进入了结局线！")
            return True
        return False
