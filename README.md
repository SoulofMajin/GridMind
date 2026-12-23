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
| 3 × 3 | 930 | 780 | 574/780 | 777/780 | +2 |
| 4 × 4 | 296,717 | 279,674 | 149,385/279,674 | 249,491/279,674 | 0 |

Each state with at least two moves gets equal weight. Any best move counts, including ties. These are decision counts, not win rates. The evaluation includes training states. On 4 × 4 the table visited 7,112 states and the DQN visited 10,742. Unseen table entries default to zero with deterministic tie breaking. One seed cannot establish convergence or general superiority. Repeat with multiple seeds before drawing broader conclusions.

## Design

- gridmind.py defines the games, the tabular baseline and a cached minimax oracle. The cake agent learns a shortest eight-step path in 600 episodes.
- experiment.py trains a shared network from both players’ perspectives. Four binary planes encode positions and territory. A scalar encodes the fraction of moves left. A 64–64 ReLU MLP outputs one value per cell. Illegal actions are masked. Training uses replay, a frozen target network and smooth L1 loss. Minimax labels are reserved for evaluation.
- play.js replays the tabular, DQN and exact policies. The browser only needs move indices and legal transitions.
- test_gridmind.py checks the path, exact starting scores, legality, transitions and evaluation counts.

## Rules

Both players can step onto an orthogonally adjacent empty cell or revisit their own territory. Only an opponent’s territory is forbidden. Entering an empty cell adds one point. Revisiting preserves the score. A player with no legal action passes.

To bound cycles, this reconstruction ends when the board fills, neither player can move, or the two players have made a combined n² moves (9 or 16). The move budget is an added convention. Every move uses one unit, including revisits. Identical boards with different remaining budgets are distinct states.

Terminal rewards are the final territory difference from the acting player’s perspective. The target for a nonterminal move is the negative of the next maximum when control changes, or the positive maximum when the same player moves again. The discount is one.
