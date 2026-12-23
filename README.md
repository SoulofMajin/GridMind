# GridMind

**Can an agent match a five-ply search from self-play?** This reconstruction of Simon Thomas’s preparatory-school project starts with a shortest-path task, then compares tabular Q-learning and a PyTorch DQN against five-ply minimax on territory games.

[Play the browser demo](https://soulofmajin.github.io/portfolio/gridmind/) — [French experiment notes](EXPERIENCE.md)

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

On Windows use .venv/Scripts/Activate.ps1. The tests on the bundled policies only need Python. Training overwrites policies.js. Use --row 0 to start on the top row. The default uses the upper middle row on even boards.

## Territory rules

Move one square horizontally or vertically. Claim a free square for one point or cross your own color for zero points. Enemy squares are forbidden. A player without a legal move passes. The duel ends only when every square is colored. The largest territory wins, with equal scores producing a draw.

There is no turn limit. After 2 × board width consecutive revisits, computer players take a shortest path toward reachable free land when possible. Humans can always revisit their own squares.

## Results

| Board | Sampled positions with choices | Q matches | DQN matches |
|---|---:|---:|---:|
| 3 × 3 | 721 | 557 | 707 |
| 4 × 4 | 3,581 | 2,088 | 3,193 |

Each match means the raw agent chose one of the highest-scoring moves under five-ply minimax, evaluated by territory margin. We sampled distinct positions from 100 random games per size. This single run measures agreement with a limited search. It cannot establish optimality or convergence.

## Licence

La [licence MIT](LICENSE) couvre le code original de Simon Thomas. Les CV, données personnelles, photos, illustrations, présentations et ressources de tiers sont exclus de cette licence.
