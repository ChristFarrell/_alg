"""Core dispatch extension - Hungarian algorithm vs Greedy (nearest rider first).

Question answered: when several orders compete for the same riders, how much does global optimisation save?
Run:  python3 algorithm/06_hungarian_vs_greedy.py
"""
import random
import statistics as st

from _common import alg, load_graph, table, title

title("Tiny example you can verify by hand (rows = orders, columns = riders, value = pickup cost)")
cost = [[1, 2],
        [2, 10]]
for name, fn in (("greedy", alg.greedy_assign), ("hungarian", alg.hungarian)):
    ans = fn(cost)
    print(f"{name:9s}: " + ", ".join(f"order {i + 1} -> rider {j + 1} ({cost[i][j]})" for i, j in enumerate(ans))
          + f"   total = {alg.assignment_cost(cost, ans)}")
print("Greedy gives order 1 its cheapest rider (1) and leaves order 2 with the 10. Hungarian accepts 2 + 2 = 4.")

title("Real map: 6 orders compete for 9 riders, repeated 40 times")
g = load_graph()
rng = random.Random(4)
rows, saved = [], []
for t in range(1, 41):
    orders, riders = rng.sample(range(g.n), 6), rng.sample(range(g.n), 9)
    cost = [[d[r] for r in riders] for d in (alg.dijkstra_all(g, o)[0] for o in orders)]
    gc, hc = alg.assignment_cost(cost, alg.greedy_assign(cost)), alg.assignment_cost(cost, alg.hungarian(cost))
    saved.append(100 * (gc - hc) / gc)
    if t <= 8:
        rows.append([t, f"{gc:.2f}", f"{hc:.2f}", f"{saved[-1]:.1f} %"])
table(["batch", "greedy total", "hungarian total", "saving"], rows)
print("... (first 8 of 40 batches shown)")

title("Summary over 40 batches")
table(["measure", "value"],
      [["mean saving", f"{st.mean(saved):.1f} %"], ["best case", f"{max(saved):.1f} %"],
       ["batches with saving > 0", f"{sum(s > 1e-9 for s in saved)} of 40"], ["batches where Hungarian was worse", sum(s < -1e-9 for s in saved)]])
print("Hungarian is optimal, so it is never worse. When saving is 0 the orders did not compete for the same rider.")
