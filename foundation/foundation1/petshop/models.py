from dataclasses import dataclass
from datetime import date


@dataclass
class Customer:
    name: str
    arrive_times: int = 0
    visit_date: date | None = None

    def visit(self) -> None:
        self.arrive_times += 1
        self.visit_date = date.today()

    def __str__(self) -> str:
        return f"{self.name} · 到店 {self.arrive_times} 次 · 最近一次 {self.visit_date}"


@dataclass
class Animal:
    name: str
    age: int
    gender: str
    price: int
    cost: int = 150

    def __str__(self) -> str:
        return f"{self.name} · {self.age} 岁 · {self.gender} · 售价 {self.price} 元"


class Cat(Animal):
    def __init__(self, name: str, age: int, gender: str) -> None:
        super().__init__(name, age, gender, 350)


class Dog(Animal):
    def __init__(
        self, name: str, age: int, gender: str, is_vaccine_injected: bool = True
    ) -> None:
        super().__init__(name, age, gender, 250)
        self.is_vaccine_injected = is_vaccine_injected

    def __str__(self) -> str:
        return super().__str__() + (
            " · 已接种" if self.is_vaccine_injected else " · 未接种"
        )
