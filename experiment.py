import argparse, copy, json, random, struct, base64
from collections import deque
from pathlib import Path
import torch
from torch import nn
from gridmind import Duel, learn, cake


class DQN:
    def __init__(self, game, seed):
        self.game = game
        torch.manual_seed(seed)
        self.rng = random.Random(seed)
        self.memory = deque(maxlen=6000)
        self.steps = 0
        n = game.n**2
        self.net = nn.Sequential(
            nn.Linear(4 * n + 1, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, n),
        )
        self.target = copy.deepcopy(self.net)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=0.002)
        self.ids = game.states()
        self.x = torch.tensor([game.features(s) for s in self.ids])
        self.mask = torch.ones((len(self.ids), n), dtype=torch.bool)
        for state, i in self.ids.items():
            self.mask[i, game.legal(state)] = False

    @torch.no_grad()
    def pick(self, s):
        i = self.ids[s]
        return self.net(self.x[i]).masked_fill(self.mask[i], -torch.inf).argmax().item()

    @torch.no_grad()
    def export(self):
        actions = []
        for i in range(0, len(self.x), 4096):
            scores = self.net(self.x[i : i + 4096]).masked_fill(
                self.mask[i : i + 4096], -torch.inf
            )
            actions.extend(scores.argmax(1).tolist())
        return dict(zip(self.ids, actions))

    def update(self, s, v, child, sign, reward):
        self.memory.append((self.ids[s], v, self.ids[child or s], sign, reward))
        self.steps += 1
        if self.steps % 2 or len(self.memory) < 64:
            return
        states, actions, children, signs, rewards = zip(
            *self.rng.sample(list(self.memory), 64)
        )
        with torch.no_grad():
            future = self.target(self.x[list(children)])
            mask = self.mask[list(children)]
            # Terminal samples have sign zero and a valid dummy successor.
            y = torch.tensor(rewards) + torch.tensor(signs) * future.masked_fill(
                mask, -torch.inf
            ).amax(1)
        pred = self.net(self.x[list(states)])[range(64), list(actions)]
        loss = nn.functional.smooth_l1_loss(pred, y)
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()
        if self.steps % 200 == 0:
            self.target.load_state_dict(self.net.state_dict())


def run(n, episodes, seed, row):
    game = Duel(n, row)
    states = game.states()
    choices = [s for s in states if len(game.legal(s)) > 1]
    result = {
        "n": n,
        "states": len(states),
        "choices": len(choices),
        "score": max(game.values(game.start).values()),
    }
    policies = []
    for name, agent in [("Q", None), ("DQN", DQN(game, seed))]:
        policy, visited = learn(game, episodes, seed, agent)
        correct = sum(
            game.values(s)[policy[s]] == max(game.values(s).values()) for s in choices
        )
        result[name] = dict(correct=correct, visited=visited, first=policy[game.start])
        policies.append(policy)
    print(result, flush=True)
    # Packed browser graph: three cell indices followed by four directional edges.
    nodes = bytearray()
    for s in states:
        values = game.values(s)
        packed = policies[0][s] | policies[1][s] << 4 | max(values, key=values.get) << 8
        edges = [0] * 4
        for v in values:
            child, sign, _ = game.step(s, v)
            direction = (-n, 1, n, -1).index(v - s[0])
            edges[direction] = 1 if child is None else sign * (states[child] + 2)
        nodes.extend(struct.pack("<H4i", packed, *edges))
    return dict(
        result=result,
        graph=base64.b64encode(nodes).decode(),
        start=game.start[:2],
        limit=game.start[-1],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--row", type=int)
    args = parser.parse_args()
    torch.set_num_threads(1)
    data = dict(
        cake=cake(args.seed),
        seed=args.seed,
        episodes=args.episodes,
        games=[run(n, args.episodes, args.seed, args.row) for n in (3, 4)],
    )
    Path("policies.js").write_text(
        "window.gridmind=" + json.dumps(data, separators=(",", ":")) + ";\n"
    )
