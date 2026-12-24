import random
from unittest import TestCase
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from campus.game import Game
from campus.character import Character
from petshop.shop import (
    MyAnimalShop,
    AnimalNotFoundException,
    InsufficientBalanceException,
)
from pokemon.game import draft_phase, act
from pokemon.pokemon import PikaChu, Squirtle, Charmander, Bulbasaur, VulpixIce


class Projects(TestCase):
    def setUp(self) -> None:
        self.out = StringIO()
        output = redirect_stdout(self.out)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_routes(self) -> None:
        for i, name in enumerate(["学姐", "小白", "姐姐"]):
            g = Game()
            with patch(
                "builtins.input", side_effect=["x"] + ["2"] * i + ["1", "3", "4"]
            ):
                g.start()
            self.assertIs(g.current_target, g.characters[name])
            self.assertIn(name + " 的好感度", self.out.getvalue())

    def test_decline(self) -> None:
        g = Game()
        with patch("builtins.input", side_effect=["2"] * 3):
            g.start()
        self.assertIsNone(g.current_target)

    def test_affinity(self) -> None:
        c = Character("学姐", "社团")
        c.give_gift("奇怪的石头")
        self.assertEqual(c.affinity, 0)
        c.give_gift("不存在")
        with patch("builtins.input", return_value="A"):
            c.talk()
        self.assertEqual(c.affinity, 5)
        for _ in range(5):
            c.give_gift("奶茶")
        self.assertTrue(c.check_ending())
        self.assertEqual(c.affinity, 100)

    def test_stock(self) -> None:
        shop = MyAnimalShop(300)
        with self.assertRaises(ValueError):
            shop.buy_new_pet("cat", -1)
        with self.assertRaises(InsufficientBalanceException):
            shop.buy_new_pet("dog", 3)
        self.assertEqual(shop.balance, 300)
        shop.buy_new_pet("cat", 2)
        with self.assertRaises(AnimalNotFoundException):
            shop.sell("dog")
        shop.sell("cat")
        self.assertEqual((shop.balance, shop.profit, len(shop)), (350, 200, 1))

    def test_customer(self) -> None:
        shop = MyAnimalShop(150)
        shop.receive_guest("小白")
        self.assertEqual(shop.receive_guest(" 小白 ").arrive_times, 2)
        shop.buy_new_pet("dog", 1)
        self.assertIn("已接种", str(shop.sell("dog")))
        self.assertEqual(shop.profit, 100)

    def test_draft(self) -> None:
        with patch("builtins.input", side_effect=["x", "0 1 2", "1 1 2", "1 4 5"]):
            a, b = draft_phase()
        for team in (a, b):
            self.assertEqual(len({p.name for p in team}), 3)

    def test_seed(self) -> None:
        a, b = Bulbasaur(), Squirtle()
        a.hp = 40
        a.attack(2, b)
        for _ in range(4):
            b.on_turn_end()
        self.assertEqual((a.hp, b.hp), (64, 56))
        a.hp = 0
        a.on_turn_end()
        self.assertFalse(a.is_alive())

    def test_charge(self) -> None:
        a, b = Charmander(), Bulbasaur()
        with patch.object(random, "random", return_value=0.95):
            a.attack(2, b)
            self.assertEqual(b.hp, 100)
            a.attack(1, b)
            self.assertEqual(b.hp, 0)
            self.assertEqual(a.fire_layers, 1)

    def test_counter_limit(self) -> None:
        a, b = PikaChu(), PikaChu()
        with patch.object(random, "random", return_value=0):
            a.attack(1, b)
        self.assertEqual((a.hp, b.hp), (80, 80))

    def test_shield(self) -> None:
        a, b = Squirtle(), PikaChu()
        a.attack(2, b)
        with (
            patch.object(random, "random", return_value=0.99),
            patch("builtins.input", return_value="2"),
        ):
            act(b, a, True)
        self.assertEqual(a.hp, 55)
        self.assertFalse(a.shield)

    def test_freeze(self) -> None:
        a, b = VulpixIce(), Bulbasaur()
        with patch.object(random, "random", side_effect=[0.99, 0.1]):
            a.attack(2, b)
        self.assertTrue(b.skip)
        b.attack(1, a)
        self.assertFalse(b.skip)
        self.assertEqual(a.hp, a.max_hp)
