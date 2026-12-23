import json, base64, struct
from pathlib import Path
import unittest
from gridmind import Duel, cake


class TestGrid(unittest.TestCase):
    def test_cake(self):
        c = cake()
        self.assertEqual((len(c["path"]), c["path"][-1]), (9, 24))
        self.assertFalse(set(c["path"]) & set(c["walls"]))

    def test_revisit(self):
        for size in (3, 4):
            game = Duel(size)
            s = game.start
            p, q = s[:2]
            for i in range(size * size):
                target = [p - size, q - size, p, q][i % 4]
                child, sign, reward = game.step(s, target)
                if child is None:
                    self.assertEqual(i + 1, size * size)
                    self.assertEqual(reward, 0)
                    break
                self.assertEqual(sign, -1)
                if i >= 1:
                    self.assertEqual((child[2] | child[3]).bit_count(), 4)
                s = child
            else:
                self.fail("Loop did not stop")

    def test_enemy(self):
        g = Duel(3)
        s, _, _ = g.step(g.start, 4)
        with self.assertRaises(ValueError):
            g.step(s, 4)
        s, _, _ = g.step(s, 2)
        with self.assertRaises(ValueError):
            g.step(s, 5)

    def test_full(self):
        self.assertEqual(Duel(2).step((2, 1, 5, 2, 2), 3), (None, 0, 2))

    def test_export(self):
        data = json.loads(Path("policies.js").read_text().split("=", 1)[1].strip()[:-1])
        for item in data["games"]:
            n = item["result"]["n"]
            game = Duel(n, item["start"][0] // n)
            states = game.states()
            graph = base64.b64decode(item["graph"])
            self.assertEqual(len(states) * 18, len(graph))
            correct = [0, 0]
            for s, i in states.items():
                bits, *edges = struct.unpack_from("<H4i", graph, 18 * i)
                q, dqn, best = bits & 15, (bits >> 4) & 15, bits >> 8
                moves = {
                    s[0] + delta: e for delta, e in zip([-n, 1, n, -1], edges) if e
                }
                values = game.values(s)
                self.assertEqual(set(map(int, moves)), set(values))
                self.assertEqual(values[best], max(values.values()))
                for k, action in enumerate([q, dqn]):
                    self.assertIn(action, values)
                    correct[k] += len(values) > 1 and values[action] == values[best]
                for a in values:
                    child, sign, r = game.step(s, a)
                    self.assertEqual(
                        moves[a], sign * (states[child] + 2) if child else 1
                    )
            self.assertEqual(
                correct, [item["result"][a]["correct"] for a in ("Q", "DQN")]
            )
