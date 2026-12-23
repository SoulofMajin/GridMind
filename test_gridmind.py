import json
from pathlib import Path
import unittest
from gridmind import Duel, cake


class TestGrid(unittest.TestCase):
    def test_cake(self):
        c = cake()
        self.assertEqual((len(c["path"]), c["path"][-1]), (9, 24))
        self.assertFalse(set(c["path"]) & set(c["walls"]))

    def test_reference(self):
        for size, score in [(3, 2), (4, 0)]:
            game = Duel(size)
            self.assertEqual(max(game.values(game.start).values()), score)
            with self.assertRaises(ValueError):
                game.step(game.start, game.start[1])

    def test_export(self):
        data = json.loads(Path("policies.js").read_text().split("=", 1)[1].strip()[:-1])
        for item in data["games"]:
            n = item["result"]["n"]
            game = Duel(n, item["start"][0] // n)
            states = game.states()
            self.assertEqual(len(states), len(item["nodes"]))
            correct = [0, 0]
            for s, i in states.items():
                moves, q, dqn, best = item["nodes"][i]
                values = game.values(s)
                self.assertEqual(set(map(int, moves)), set(values))
                self.assertEqual(values[best], max(values.values()))
                for k, action in enumerate([q, dqn]):
                    self.assertIn(action, values)
                    correct[k] += len(values) > 1 and values[action] == values[best]
                for a in values:
                    child, sign, r = game.step(s, a)
                    self.assertEqual(moves[str(a)], [states.get(child, -1), sign, r])
            self.assertEqual(
                correct, [item["result"][a]["correct"] for a in ("Q", "DQN")]
            )
