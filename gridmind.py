"""Small deterministic games. Positions are row-major cell indices."""

import random
from functools import cache
from collections import defaultdict


def adjacent(n, p):
    y, x = divmod(p, n)
    for dy, dx in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
        if 0 <= y + dy < n and 0 <= x + dx < n:
            yield (y + dy) * n + x + dx


def cake(seed=7):
    n = 5
    walls = {6, 7, 12, 17}
    q = defaultdict(float)
    rng = random.Random(seed)

    def choose(s, eps):
        moves = [a for a in adjacent(n, s) if a not in walls]
        return (
            rng.choice(moves)
            if rng.random() < eps
            else max(moves, key=lambda a: q[s, a])
        )

    for episode in range(600):
        s = 0
        for _ in range(80):
            a = choose(s, max(0.05, 1 - episode / 450))
            target = 10 if a == 24 else -1 + 0.95 * q[a, choose(a, 0)]
            q[s, a] += 0.3 * (target - q[s, a])
            s = a
            if s == 24:
                break
    path = [0]
    while path[-1] != 24 and len(path) < 81:
        path.append(choose(path[-1], 0))
    return dict(n=n, walls=sorted(walls), path=path)


class Duel:
    """State: current/opposing positions, current/opposing territory masks, moves left."""

    def __init__(self, n=4, row=None):
        if not 2 <= n <= 4:
            raise ValueError("Exact benchmark supports 2 to 4")
        self.n = n
        r = (n - 1) // 2 if row is None else row
        if not 0 <= r < n:
            raise ValueError("Invalid starting row")
        p = r * n
        self.start = (p, p + n - 1, 1 << p, 1 << (p + n - 1), n * n)
        self.cells = range(n * n)

    def legal(self, s):
        p, _, a, b, left = s
        if left <= 0 or (a | b).bit_count() == self.n**2:
            return []
        return [v for v in adjacent(self.n, p) if not b & (1 << v)]

    def step(self, s, v):
        if v not in self.legal(s):
            raise ValueError("Illegal move")
        _, q, a, b, left = s
        a |= 1 << v
        other = (q, v, b, a, left - 1)
        if self.legal(other):
            return other, -1, 0
        again = (v, q, a, b, left - 1)
        if self.legal(again):
            return again, 1, 0
        return None, 0, a.bit_count() - b.bit_count()

    @cache
    def values(self, s):
        out = {}
        for v in self.legal(s):
            child, sign, reward = self.step(s, v)
            out[v] = (
                reward + sign * max(self.values(child).values()) if child else reward
            )
        return out

    @cache
    def states(self):
        seen = {}
        queue = [self.start]
        for s in queue:
            if s in seen:
                continue
            seen[s] = len(seen)
            queue.extend(child for v in self.legal(s) if (child := self.step(s, v)[0]))
        return seen

    def features(self, s):
        p, q, a, b, left = s
        return (
            [left / self.n**2]
            + [float(i == v) for v in (p, q) for i in self.cells]
            + [float(mask >> i & 1) for mask in (a, b) for i in self.cells]
        )


def learn(game, episodes, seed, agent=None):
    rng = random.Random(seed)
    table = defaultdict(float)
    visited = set()
    for episode in range(episodes):
        s = game.start
        while s:
            visited.add(s)
            legal = game.legal(s)
            if rng.random() < max(0.1, 1 - episode / (episodes * 0.85)):
                v = rng.choice(legal)
            elif agent:
                v = agent.pick(s)
            else:
                v = max(legal, key=lambda a: table[s, a])
            child, sign, reward = game.step(s, v)
            if agent:
                agent.update(s, v, child, sign, reward)
            else:
                target = (
                    reward + sign * max(table[child, a] for a in game.legal(child))
                    if child
                    else reward
                )
                table[s, v] += 0.35 * (target - table[s, v])
            s = child
    if agent:
        return agent.export(), len(visited)
    return {
        s: max(game.legal(s), key=lambda a: table.get((s, a), 0.0))
        for s in game.states()
    }, len(visited)
