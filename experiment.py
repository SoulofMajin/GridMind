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
        self.cache = {}

    def encode(self, s):
        if s not in self.cache:
            moves = self.game.legal(s)
            self.cache[s] = (
                torch.tensor(self.game.features(s)),
                torch.tensor([a not in moves for a in self.game.cells]),
            )
        return self.cache[s]

    @torch.no_grad()
    def pick(self, s):
        x, mask = self.encode(s)
        return self.net(x).masked_fill(mask, -torch.inf).argmax().item()

    def update(self, s, v, child, sign, reward):
        self.memory.append(
            (self.encode(s)[0], v, self.encode(child or s), sign, reward)
        )
        self.steps += 1
        if self.steps % 4 or len(self.memory) < 64:
            return
        states, actions, children, signs, rewards = zip(
            *self.rng.sample(list(self.memory), 64)
        )
        with torch.no_grad():
            future = self.target(torch.stack([x for x, _ in children]))
            mask = torch.stack([m for _, m in children])
            # Terminal samples have sign zero and a valid dummy successor.
            y = torch.tensor(rewards) + 0.98 * torch.tensor(signs) * future.masked_fill(
                mask, -torch.inf
            ).amax(1)
        pred = self.net(torch.stack(states))[range(64), list(actions)]
        loss = nn.functional.smooth_l1_loss(pred, y)
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()
        if self.steps % 400 == 0:
            self.target.load_state_dict(self.net.state_dict())


def run(n, episodes, seed, row):
    game = Duel(n, row)
    rng = random.Random(seed + 1)
    sample = {}
    for _ in range(100):
        state = game.start
        stale = 0
        while state:
            legal = game.legal(state)
            if len(legal) > 1:
                sample[state] = True
            v = game.approach(state) if stale >= 2 * n else None
            if v is None:
                v = rng.choice(legal)
            stale = stale + 1 if state[2] >> v & 1 else 0
            state = game.step(state, v)[0]
    reference = {s: game.values(s) for s in sample}
    q, seen = learn(game, episodes, seed)
    agent = DQN(game, seed)
    dqn, visited = learn(game, episodes, seed, agent)

    def agreement(pick):
        return sum(
            values[pick(s)] == max(values.values()) for s, values in reference.items()
        )

    result = dict(
        n=n,
        choices=len(sample),
        Q=agreement(q),
        DQN=agreement(dqn),
        q_states=len(seen),
        dqn_states=visited,
    )
    print(result, flush=True)
    return dict(
        result=result,
        start=game.start[:2],
        table={",".join(map(str, s)): q(s) for s in sorted(seen)},
        weights=[p.detach().tolist() for p in agent.net.parameters()],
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
