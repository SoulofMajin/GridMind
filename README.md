# GridMind

**Can an agent recover an optimal move from self-play?** This reconstruction of Simon Thomas’s preparatory-school project starts with a shortest-path task, then compares tabular Q-learning and a PyTorch DQN against exact minimax on territory games.

[Play the browser demo](https://soulofmajin.github.io/portfolio/gridmind/) · [French experiment notes](EXPERIENCE.md)

![GridMind interactive benchmark](demo.png)

## Run

Open index.html in a browser. The demo reads precomputed policies from policies.js and runs locally. No Python server, GPU or model download is needed to play.

To reproduce the included experiment from the project directory, use Python 3.12 and a virtual environment. The reference run used PyTorch 2.16.0 CPU on Linux.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt --index-url https://download.pytorch.org/whl/cpu
python experiment.py --episodes 2000 --seed 7
python -m unittest -v
```

On Windows use .venv/Scripts/Activate.ps1. The tests on the bundled policies only need Python. Training overwrites policies.js. Use --row 0 to start on the top row. The default uses the upper middle row on even boards. Exact enumeration is deliberately limited to small boards.

## Results

| Board | Reachable playable states | States with choices | Q optimal | DQN optimal | Perfect first-player margin |
|---|---:|---:|---:|---:|---:|
| 3 × 3 | 42 | 16 | 16/16 | 16/16 | +2 |
| 4 × 4 | 1,436 | 409 | 256/409 | 380/409 | 0 |

Each state with at least two moves gets equal weight. Any best move counts, including ties. These are decision counts, not win rates. The evaluation includes training states. On 4 × 4 the table visited 1,143 states and the DQN visited 1,136. Unseen table entries default to zero with deterministic tie breaking. One seed cannot establish convergence or general superiority. Repeat with multiple seeds before drawing broader conclusions.

## Design

- gridmind.py defines the games, the tabular baseline and a cached minimax oracle. The cake agent learns a shortest eight-step path in 600 episodes.
- experiment.py trains a shared network from both players’ perspectives. Four binary planes encode positions and territory. A 64–64 ReLU MLP outputs one value per cell. Illegal actions are masked. Training uses replay, a frozen target network and smooth L1 loss. Minimax labels are reserved for evaluation.
- play.js replays the tabular, DQN and exact policies. The browser only needs move indices and legal transitions.
- test_gridmind.py checks the path, exact starting scores, legality, transitions and evaluation counts.

The original source was unavailable. The rules below are reconstruction assumptions, not a claim about the original game. Players alternate orthogonal steps onto empty cells only. A blocked player passes. When neither side can move, the score is the difference in occupied cells. The signed target for nonterminal moves is minus the next maximum if the opponent plays next, plus that maximum if the same player moves again. Terminal rewards use the acting player’s perspective. With no revisits the horizon is finite and the discount is one.
