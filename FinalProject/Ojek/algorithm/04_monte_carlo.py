"""HW 11 - Stochastic sampling: Monte Carlo ETA.

Question answered: a normal app says "9.8 minutes". Real traffic is random, so what can we promise honestly?
Run:  python3 algorithm/04_monte_carlo.py
"""
import random

from _common import alg, far_pair, load_graph, table, title

SPEED = 0.5            # cost units per simulated minute, same as the website (TRAVEL_SPEED on the real map)
g = load_graph()
src, dst = far_pair(g, random.Random(2), 0.3)
route = alg.astar(g, src, dst)
det = route.cost / SPEED

title(f"Route {src} -> {dst}: {len(route.path)} intersections")
print(f"single-number ETA (deterministic): {det:.2f} min")

title("3,000 random trips (log-normal noise on every road + one shared traffic shock)")
r = alg.monte_carlo_eta(g, route.path, SPEED, n=3000, seed=7, deadline=det * 1.2)
table(["statistic", "minutes"],
      [["deterministic", f"{r['deterministic']:.2f}"], ["mean", f"{r['mean']:.2f}"], ["std deviation", f"{r['std']:.2f}"],
       ["median (P50)", f"{r['p50']:.2f}"], ["P90 (9 of 10 trips are faster)", f"{r['p90']:.2f}"],
       ["fastest / slowest", f"{r['lo']:.2f} / {r['hi']:.2f}"]])
print(f"P(arrive within {det * 1.2:.1f} min, i.e. 20 % later than promised) = {100 * r['p_within']:.0f} %")

title("Histogram of the 3,000 trips")
width, top = (r["hi"] - r["lo"]) / 16, max(r["hist"])
for i, c in enumerate(r["hist"]):
    print(f"{r['lo'] + i * width:6.2f} min | {'#' * round(40 * c / top)} {c}")
print(f"\nThe tail leans right: the mean ({r['mean']:.2f}) is above the single number ({det:.2f}),")
print(f"so promise the customer the P90 ({r['p90']:.2f} min), not the optimistic one.")
