"""Run: python -m pytest tests  (or: python tests/test_algorithms.py)"""
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import algorithms as alg


def test_routers_agree():
    g = alg.RoadGraph()
    rng = random.Random(1)
    for _ in range(40):
        a, b = rng.randrange(g.n), rng.randrange(g.n)
        costs = [f(g, a, b).cost for f in alg.ROUTERS.values()]
        assert max(costs) - min(costs) < 1e-9
        assert abs(g.path_cost(alg.astar(g, a, b).path) - costs[0]) < 1e-9


def test_astar_expands_fewer_nodes():
    g = alg.RoadGraph()
    pairs = [(0, g.n - 1), (5, 100), (12, 110)]
    assert sum(alg.astar(g, a, b).expanded for a, b in pairs) < sum(alg.dijkstra(g, a, b).expanded for a, b in pairs)


def test_hungarian_is_optimal():
    rng = random.Random(3)
    for _ in range(30):
        c = [[rng.random() for _ in range(5)] for _ in range(4)]
        best = min(sum(c[i][p[i]] for i in range(4)) for p in itertools.permutations(range(5), 4))
        assert abs(alg.assignment_cost(c, alg.hungarian(c)) - best) < 1e-9


def test_tsp_ordering():
    rng = random.Random(5)
    pts = [(rng.random(), rng.random()) for _ in range(7)]
    D = [[((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for b in pts] for a in pts]
    nn = alg.tsp_nearest_neighbor(D)
    opt = alg.tour_cost(alg.tsp_brute_force(D), D)
    assert opt <= alg.tour_cost(alg.tsp_two_opt(nn, D), D) <= alg.tour_cost(nn, D) + 1e-9


def test_kmeans_inertia_never_increases():
    rng = random.Random(2)
    pts = [(rng.random(), rng.random()) for _ in range(60)]
    h = alg.kmeans(pts, 4)[2]
    assert all(b <= a + 1e-9 for a, b in zip(h, h[1:]))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
