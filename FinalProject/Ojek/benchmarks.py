"""Benchmarks: many random trials instead of one anecdote. Each function is read-only and seeded (reproducible)."""
from __future__ import annotations

import random
import statistics as st
import time

import algorithms as alg


def _pair(g, rng, min_frac=0.25):
    min_dist = min_frac * g.diag                       # scale-free: works for the 14x9 grid and the 6 km real map
    while True:
        a, b = rng.randrange(g.n), rng.randrange(g.n)
        if g.euclid(a, b) >= min_dist:
            return a, b


def bench_routers(g, pairs: int = 200, seed: int = 1) -> dict:
    rng = random.Random(seed)
    acc = {k: {"expanded": [], "ms": []} for k in alg.ROUTERS}
    mismatches = 0
    for _ in range(pairs):
        a, b = _pair(g, rng)
        costs = []
        for k, f in alg.ROUTERS.items():
            t = time.perf_counter()
            r = f(g, a, b)
            acc[k]["ms"].append((time.perf_counter() - t) * 1000)
            acc[k]["expanded"].append(r.expanded)
            costs.append(r.cost)
        mismatches += max(costs) - min(costs) > 1e-9
    base = st.mean(acc["dijkstra"]["expanded"])
    out = {k: {"mean_expanded": st.mean(v["expanded"]), "median_expanded": st.median(v["expanded"]),
               "p90_expanded": sorted(v["expanded"])[int(.9 * pairs)], "mean_ms": st.mean(v["ms"]),
               "vs_dijkstra": st.mean(v["expanded"]) / base} for k, v in acc.items()}
    return {"pairs": pairs, "nodes": g.n, "results": out, "cost_mismatches": mismatches}


def bench_dispatch(g, trials: int = 60, m: int = 6, seed: int = 1) -> dict:
    rng = random.Random(seed)
    greedy, hung, savings, wins = [], [], [], 0
    for _ in range(trials):
        orders, riders = rng.sample(range(g.n), m), rng.sample(range(g.n), m + 3)
        cost = [[d[r] for r in riders] for d in (alg.dijkstra_all(g, o)[0] for o in orders)]
        gc, hc = alg.assignment_cost(cost, alg.greedy_assign(cost)), alg.assignment_cost(cost, alg.hungarian(cost))
        greedy.append(gc); hung.append(hc); savings.append(100 * (gc - hc) / gc if gc else 0.0)
        wins += hc < gc - 1e-9
    hist = [0] * 8
    top = max(savings) or 1
    for s in savings:
        hist[min(7, int(8 * s / top))] += 1
    return {"trials": trials, "orders_per_batch": m, "riders": m + 3, "greedy_mean": st.mean(greedy), "hungarian_mean": st.mean(hung),
            "mean_saving_pct": st.mean(savings), "max_saving_pct": max(savings), "strictly_better": wins, "hist": hist, "hist_max_pct": top,
            "never_worse": all(h <= g_ + 1e-9 for h, g_ in zip(hung, greedy))}


def bench_tsp(g, trials: int = 12, k: int = 7, seed: int = 1) -> dict:
    rng = random.Random(seed)
    gaps = {"Nearest neighbour": [], "NN + 2-opt": [], "Simulated annealing": []}
    for _ in range(trials):
        stops = rng.sample(range(g.n), k)
        D = [[alg.dijkstra_all(g, s)[0][t] for t in stops] for s in stops]
        opt = alg.tour_cost(alg.tsp_brute_force(D), D)
        nn = alg.tsp_nearest_neighbor(D)
        two = alg.tsp_two_opt(nn, D)
        sa = alg.tsp_annealing(nn, D, seed=rng.randrange(1 << 20), t0=max(D[0]) / 4)
        for name, tour in (("Nearest neighbour", nn), ("NN + 2-opt", two), ("Simulated annealing", sa)):
            gaps[name].append(100 * (alg.tour_cost(tour, D) - opt) / opt)
    return {"trials": trials, "stops": k, "results": {n: {"mean_gap_pct": st.mean(v), "max_gap_pct": max(v), "optimal_found": sum(x < 1e-6 for x in v)}
                                                      for n, v in gaps.items()}}
