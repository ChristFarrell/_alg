"""Shared helpers for the demo scripts: import path, the real Balikpapan graph, and a tiny table printer."""
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import algorithms as alg  # noqa: E402


def load_graph() -> alg.RoadGraph:
    """The same OpenStreetMap road network the website uses (2,222 intersections), traffic at 08:00."""
    with open(os.path.join(ROOT, "data", "balikpapan.json")) as f:
        return alg.RoadGraph(seed=1, osm=json.load(f))


def far_pair(g: alg.RoadGraph, rng: random.Random, min_frac: float = 0.25):
    """Two random intersections at least min_frac * city diagonal apart."""
    while True:
        a, b = rng.randrange(g.n), rng.randrange(g.n)
        if g.euclid(a, b) >= min_frac * g.diag:
            return a, b


def title(text: str) -> None:
    print("\n" + "=" * 72 + f"\n{text}\n" + "=" * 72)


def table(headers: list[str], rows: list[list]) -> None:
    cells = [headers] + [[str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(headers))]
    line = "  ".join("-" * x for x in w)
    print("  ".join(h.ljust(x) for h, x in zip(headers, w)))
    print(line)
    for r in cells[1:]:
        print("  ".join(c.ljust(x) for c, x in zip(r, w)))
