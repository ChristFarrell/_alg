"""HW 9 - Pathfinding: Dijkstra vs A* vs Bidirectional on the real Balikpapan road graph.

Question answered: do the three algorithms find the same route, and who looks at fewer intersections?
Run:  python3 algorithm/01_pathfinding.py
"""
import random
import statistics as st

from _common import alg, far_pair, load_graph, table, title

g = load_graph()
rng = random.Random(3)
print(f"Graph: {g.n} intersections, {len(g.edges)} road segments (cost = length x traffic factor)")

title("5 random trips: cost found and intersections examined")
rows, total = [], {"dijkstra": [], "astar": [], "bidirectional": []}
for i in range(1, 6):
    src, dst = far_pair(g, rng)
    for fn in (alg.dijkstra, alg.astar, alg.bidirectional):
        r = fn(g, src, dst)
        total[r.method].append(r.expanded)
        rows.append([i, f"{src}->{dst}", r.method, f"{r.cost:.3f}", len(r.path), r.expanded])
table(["trip", "from->to", "method", "cost", "hops", "examined"], rows)

title("Summary over those 5 trips")
base = st.mean(total["dijkstra"])
table(["method", "mean examined", "vs Dijkstra"],
      [[m, f"{st.mean(v):.0f}", f"{100 * st.mean(v) / base:.0f} %"] for m, v in total.items()])

title("Correctness check: 200 random trips, are the three costs identical?")
bad = 0
for _ in range(200):
    s, d = far_pair(g, rng)
    c = [fn(g, s, d).cost for fn in (alg.dijkstra, alg.astar, alg.bidirectional)]
    bad += max(c) - min(c) > 1e-9
print(f"cost mismatches: {bad} of 200  (0 means all three are exact, only the effort differs)")
