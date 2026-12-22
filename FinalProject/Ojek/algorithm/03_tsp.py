"""HW 8 - Combinatorial optimisation: TSP with Nearest Neighbour, 2-opt, Simulated Annealing vs Brute Force.

Question answered: in what order should one rider visit 7 stops? Brute force is the exact answer (720 tours).
Run:  python3 algorithm/03_tsp.py
"""
import random
import statistics as st

from _common import alg, load_graph, table, title

g = load_graph()


def distance_matrix(stops):
    """Road cost between every pair of stops (one Dijkstra per stop)."""
    cols = [alg.dijkstra_all(g, s)[0] for s in stops]
    return [[cols[i][s] for s in stops] for i in range(len(stops))]


def solve_all(D):
    nn = alg.tsp_nearest_neighbor(D)
    return {"nearest neighbour": nn,
            "NN + 2-opt": alg.tsp_two_opt(nn, D),
            "simulated annealing": alg.tsp_annealing(nn, D, seed=1),
            "brute force (optimal)": alg.tsp_brute_force(D)}


rng = random.Random(11)
stops = rng.sample(range(g.n), 7)
D = distance_matrix(stops)

title(f"One instance: 7 stops {stops}")
res = solve_all(D)
opt = alg.tour_cost(res["brute force (optimal)"], D)
table(["method", "tour order", "cost", "gap to optimum"],
      [[m, " ".join(map(str, t)), f"{alg.tour_cost(t, D):.3f}", f"{100 * (alg.tour_cost(t, D) - opt) / opt:.2f} %"] for m, t in res.items()])

title("12 random instances: average gap to the optimum")
gaps = {m: [] for m in res}
for _ in range(12):
    D = distance_matrix(rng.sample(range(g.n), 7))
    r = solve_all(D)
    opt = alg.tour_cost(r["brute force (optimal)"], D)
    for m, t in r.items():
        gaps[m].append(100 * (alg.tour_cost(t, D) - opt) / opt)
table(["method", "mean gap", "worst gap", "times optimal"],
      [[m, f"{st.mean(v):.3f} %", f"{max(v):.3f} %", f"{sum(x < 1e-9 for x in v)} / 12"] for m, v in gaps.items()])
