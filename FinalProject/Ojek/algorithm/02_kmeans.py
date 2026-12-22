"""HW 4 - Iterative methods: K-Means (k-means++ seeding) to find demand hotspots.

Question answered: where should idle riders wait? Each iteration is guess -> update -> check convergence.
Run:  python3 algorithm/02_kmeans.py
"""
import random

from _common import alg, load_graph, table, title

g = load_graph()
rng = random.Random(5)
# 200 recent orders: 4 busy areas (Gaussian blobs, centres in km from the map centre)
blobs = [(-2.0, -1.0), (-1.0, 1.2), (1.5, 1.0), (1.5, -1.2)]
points = [(rng.gauss(cx, 0.35), rng.gauss(cy, 0.35)) for cx, cy in blobs for _ in range(50)]

title("k = 4: inertia (sum of squared distances) after each iteration")
centers, assign, history = alg.kmeans(points, k=4, seed=0)
table(["iteration", "inertia"], [[i + 1, f"{h:.2f}"] for i, h in enumerate(history)])
print(f"converged after {len(history)} iterations (inertia can only go down)")

title("Hotspots found (idle riders roam toward these)")
table(["hotspot", "x (km)", "y (km)", "orders in cluster"],
      [[c, f"{cx:.2f}", f"{cy:.2f}", assign.count(c)] for c, (cx, cy) in enumerate(centers)])

title("How to choose k: the elbow")
rows, prev = [], None
for k in range(1, 8):
    inertia = min(alg.kmeans(points, k, seed=s)[2][-1] for s in range(5))   # best of 5 seeds
    rows.append([k, f"{inertia:.1f}", "" if prev is None else f"-{100 * (prev - inertia) / prev:.0f} %"])
    prev = inertia
table(["k", "final inertia", "change"], rows)
print("look for the k after which the drop becomes small: that bend (the elbow) is a sensible number of hotspots")
