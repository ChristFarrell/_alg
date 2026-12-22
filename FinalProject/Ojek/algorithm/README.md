# algorithm/: one small script per idea

Each script runs alone in the terminal and prints tables. They call the same code the website uses
(`algorithms.py`, `constraints.py`) on the real Balikpapan graph, so the numbers match the app.

| Script | Topic | Question it answers |
|---|---|---|
| `01_pathfinding.py` | Dijkstra, A*, Bidirectional (HW 9) | Same route, who examines fewer intersections? |
| `02_kmeans.py` | K-Means++ (HW 4) | Where should idle riders wait? How to pick k? |
| `03_tsp.py` | Nearest Neighbour, 2-opt, Annealing vs Brute Force (HW 8) | Best order for 7 stops? |
| `04_monte_carlo.py` | Monte Carlo ETA (HW 11) | What ETA can we honestly promise? |
| `05_dispatch_rules.py` | Hard rules and minimal conflicting set (HW 3, HW 12) | Why is this order blocked? |
| `06_hungarian_vs_greedy.py` | Hungarian vs Greedy | How much does global assignment save? |

```bash
cd Ojek
python3 algorithm/01_pathfinding.py     # one topic
python3 algorithm/run_all.py            # all six
```

Numbers change slightly with the random seed in each file; edit the seed to see other instances.
Read order: run a script, then open it. Each file is about 30 to 50 lines and starts with a docstring.
