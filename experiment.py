import argparse, copy, json, random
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
            nn.Linear(4 * n, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, n),
        )
        self.target = copy.deepcopy(self.net)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=0.002)
        self.x = {s: torch.tensor(game.features(s)) for s in game.states()}
        self.mask = {
            s: torch.tensor([a not in game.legal(s) for a in game.cells])
            for s in self.x
        }

    @torch.no_grad()
    def pick(self, s):
        return self.net(self.x[s]).masked_fill(self.mask[s], -torch.inf).argmax().item()

    def update(self, s, v, child, sign, reward):
        self.memory.append((s, v, child or s, sign, reward))
        self.steps += 1
        if self.steps % 2 or len(self.memory) < 64:
            return
        states, actions, children, signs, rewards = zip(
            *self.rng.sample(list(self.memory), 64)
        )
        with torch.no_grad():
            future = self.target(torch.stack([self.x[c] for c in children]))
            mask = torch.stack([self.mask[c] for c in children])
            # Terminal samples have sign zero and a valid dummy successor.
            y = torch.tensor(rewards) + torch.tensor(signs) * future.masked_fill(
                mask, -torch.inf
            ).amax(1)
        pred = self.net(torch.stack([self.x[t] for t in states]))[
            range(64), list(actions)
        ]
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
    nodes = []
    for s in states:
        moves = {
            v: [states.get(c, -1), sign, r]
            for v in game.legal(s)
            for c, sign, r in [game.step(s, v)]
        }
        values = game.values(s)
        nodes.append(
            [moves, policies[0][s], policies[1][s], max(values, key=values.get)]
        )
    return dict(result=result, nodes=nodes, start=game.start[:2])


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
