import random
from unittest import TestCase
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from . import longmen_vs_nabiya as b


class BattleTests(TestCase):
    def test_status(self) -> None:
        with redirect_stdout(StringIO()) as output:
            b.display_status("长门", 100, 115)
        self.assertEqual(output.getvalue().strip(), "[长门]HP: 100 / 115")
        with self.assertRaises(ValueError):
            b.display_status("长门", 100, 0)

    def test_dice(self) -> None:
        with patch.object(random, "randint", side_effect=[1, 3, 6, 4, 5]):
            self.assertEqual(b.roll_dice(3), 10)
            self.assertEqual(b.calculate_attack_damage(1), 4)
            self.assertEqual(b.calculate_defense_value(1), 5)
        with self.assertRaises(ValueError):
            b.roll_dice(-1)

    def test_actions(self) -> None:
        self.assertEqual(b.choose_nagato_action(29, 19), "defend")
        self.assertEqual(b.choose_nagato_action(30, 19), "special")
        self.assertEqual(b.choose_nagato_action(30, 20), "attack")
        self.assertEqual(b.nabiya_ai_action(40), "defend")
        self.assertEqual(b.nabiya_ai_action(41), "attack")
        self.assertFalse(b.check_critical_hit(14))
        self.assertTrue(b.check_critical_hit(15))

    def test_damage(self) -> None:
        self.assertEqual(b.apply_damage(100, 20, 5), 85)
        self.assertEqual(b.apply_damage(100, 5, 10), 100)
        self.assertEqual(b.apply_damage(10, 20), 0)
        for a, d in [(-1, 0), (0, -1)]:
            with self.assertRaises(ValueError):
                b.calculate_final_damage(a, d)

    def test_outcome(self) -> None:
        self.assertTrue(b.is_battle_over(0, 1))
        self.assertFalse(b.is_battle_over(1, 1))
        self.assertEqual(b.get_battle_result(0, 0), "draw")
        self.assertEqual(b.get_battle_result(0, 1), "nabiya")
        self.assertEqual(b.get_battle_result(1, 0), "nagato")

    def test_round_limit(self) -> None:
        with self.assertRaises(ValueError):
            b.main_battle_loop(max_turns=0)
        with self.assertRaises(ValueError):
            b.main_battle_loop(-1)
        with (
            redirect_stdout(StringIO()),
            patch.object(random, "randint", return_value=6),
            patch.object(random, "random", return_value=0),
        ):
            self.assertEqual(b.main_battle_loop(max_turns=1), "draw")
            self.assertEqual(b.main_battle_loop(), "nagato")
