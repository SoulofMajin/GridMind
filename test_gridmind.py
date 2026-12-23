import json
import unittest
from pathlib import Path
from gridmind import Duel, cake


class Tests(unittest.TestCase):
    def test_cake(self):
        path = cake()["path"]
        self.assertEqual((len(path), path[-1]), (9, 24))

    def test_final_square(self):
        game = Duel(2)
        self.assertEqual(game.step((2, 1, 5, 2), 3), (None, 0, 2))
        self.assertEqual(game.legal((3, 1, 13, 2)), [])

    def test_pass_and_enemy(self):
        game = Duel(3)
        s = (1, 0, 2, 1)
        with self.assertRaises(ValueError):
            game.step(s, 0)
        self.assertEqual(game.step((4, 0, 18, 1), 3), ((3, 0, 26, 1), 1, 0))

    def test_unlimited_revisits(self):
        for n in (3, 4):
            game = Duel(n)
            s = game.start
            p, q = s[:2]
            for v in [p - n, q - n, p, q] * 30:
                s, sign, reward = game.step(s, v)
                self.assertIsNotNone(s)
                self.assertEqual(reward, 0)
            self.assertEqual((s[2] | s[3]).bit_count(), 4)
            for _ in range(500):
                v = game.approach(s)
                child, _, _ = game.step(s, game.legal(s)[0] if v is None else v)
                self.assertEqual(
                    child is None,
                    (s[2] | s[3]).bit_count() == n * n - 1
                    and v is not None
                    and not s[2] & (1 << v),
                )
                if child is None:
                    break
                s = child
            self.assertIsNone(child)

    def test_export(self):
        data = Path(__file__).with_name("policies.js").read_text()
        for item in json.loads(data.split("=", 1)[1].strip()[:-1])["games"]:
            game = Duel(item["result"]["n"])
            self.assertEqual(len(item["weights"][0][0]), len(game.features(game.start)))
            for key, v in item["table"].items():
                self.assertIn(v, game.legal(tuple(map(int, key.split(",")))))
