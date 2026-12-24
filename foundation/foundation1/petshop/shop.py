from .models import Animal, Cat, Customer, Dog


class InsufficientBalanceException(ValueError):
    """进货金额超出当前余额。"""


class AnimalNotFoundException(ValueError):
    """该品种库存为零。"""


class MyAnimalShop:
    def __init__(self, balance: int) -> None:
        if balance < 0:
            raise ValueError("初始资金不能为负")
        self.balance = balance
        self.profit = 0
        self.inventory: dict[str, list[Animal]] = {"dog": [], "cat": []}
        self.customers: dict[str, Customer] = {}
        self.serial = 0

    def __len__(self) -> int:
        return sum(len(group) for group in self.inventory.values())

    def __str__(self) -> str:
        return f"猫 {len(self.inventory['cat'])} 只 · 狗 {len(self.inventory['dog'])} 只 · 余额 {self.balance} 元 · 毛利 {self.profit} 元"

    def buy_new_pet(self, species: str, number: int) -> None:
        if species not in self.inventory or number <= 0:
            raise ValueError("品种应为 cat 或 dog，数量必须是正整数")
        if number * 150 > self.balance:
            raise InsufficientBalanceException("余额不足")
        factory = Cat if species == "cat" else Dog
        for _ in range(number):
            self.serial += 1
            pet = factory(f"{species}-{self.serial}", 1, "未登记")
            self.inventory[species].append(pet)
            self.balance -= pet.cost

    def receive_guest(self, name: str) -> Customer:
        name = name.strip()
        if not name:
            raise ValueError("姓名不能为空")
        customer = self.customers.setdefault(name, Customer(name))
        customer.visit()
        return customer

    def sell(self, species: str) -> Animal:
        if species not in self.inventory:
            raise ValueError("请选择 dog 或 cat")
        if not self.inventory[species]:
            raise AnimalNotFoundException("该品种已售罄")
        pet = self.inventory[species].pop()
        self.balance += pet.price
        self.profit += pet.price - pet.cost
        return pet
