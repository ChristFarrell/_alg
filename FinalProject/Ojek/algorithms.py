"""Algorithm library for the RideBite dispatcher (pure Python, standard library only).

Contents
  RoadGraph            weighted undirected city graph with time-varying traffic
  dijkstra             single-source shortest paths, binary heap          O((V+E) log V)
  astar                heuristic search, Euclidean lower bound            O(E) .. O(b^d)
  bidirectional        two simultaneous Dijkstra searches                 ~ half the explored area
  hungarian            Kuhn-Munkres optimal assignment                    O(n^2 m)
  kmeans               Lloyd's algorithm with k-means++ seeding           O(n k i)
  tsp_*                nearest neighbour, 2-opt, simulated annealing, brute force
  monte_carlo_eta      travel-time distribution under random traffic noise
"""
from __future__ import annotations

import heapq
import math
import random
from dataclasses import dataclass, field

INF = float("inf")
F_MIN = 0.6  # lowest traffic factor any road can reach (fast arterial); scales the A* heuristic


# --------------------------------------------------------------------------- graph
class RoadGraph:
    """Jittered grid with a few missing links (rivers/parks) and diagonal arterials.

    Edge cost  w_e(t) = length_e * factor_e(t)   (cost unit ~ "minutes at free flow")
    factor_e(t) = max(F_MIN, base_e * (1 + rush(t) * load_e) * wobble_e(t) * incident_e)
    All factors are >= F_MIN, so  h(n) = F_MIN * euclid(n, goal)  never overestimates (admissible),
    and because edge lengths are Euclidean it is also consistent.
    """

    def __init__(self, cols: int = 14, rows: int = 9, seed: int = 7, osm: dict | None = None):
        rng = random.Random(seed)
        if osm is None:
            self._grid(rng, cols, rows)
        else:
            self._osm(osm, rng)
        self.n = len(self.xy)
        xs, ys = [p[0] for p in self.xy], [p[1] for p in self.xy]
        self.bounds = (min(xs), min(ys), max(xs), max(ys))          # world extent, used by the renderer and by sampling code
        self.diag = math.dist(self.bounds[:2], self.bounds[2:])
        self.phase = [rng.uniform(0, 6.28) for _ in self.edges]
        self.incident = [1.0] * len(self.edges)
        self.weather = 1.0            # global multiplier (rain > 1); only ever slows roads, so A* stays admissible
        self.adj: list[list[tuple[int, int]]] = [[] for _ in range(self.n)]
        self.eid: dict[tuple[int, int], int] = {}
        for i, (a, b) in enumerate(self.edges):
            self.adj[a].append((b, i))
            self.adj[b].append((a, i))
            self.eid[(a, b)] = self.eid[(b, a)] = i
        self.factor = [1.0] * len(self.edges)
        self.w = list(self.length)
        self.update_traffic(8 * 60)

    # -- synthetic city (fallback and unit tests)
    def _grid(self, rng, cols: int, rows: int) -> None:
        self.cols, self.rows = cols, rows
        self.n = cols * rows
        self.xy = [(x + rng.uniform(-0.18, 0.18), y + rng.uniform(-0.18, 0.18)) for y in range(rows) for x in range(cols)]
        grid = []
        for y in range(rows):
            for x in range(cols):
                a = y * cols + x
                if x < cols - 1:
                    grid.append((a, a + 1))
                if y < rows - 1:
                    grid.append((a, a + cols))
        # remove a few links but keep the graph connected
        for e in rng.sample(grid, 10):
            trial = [k for k in grid if k != e]
            if self._connected(trial):
                grid = trial
        # diagonal arterials: fast roads cutting across blocks
        arterials = []
        while len(arterials) < 10:
            x, y = rng.randrange(cols - 1), rng.randrange(rows - 1)
            a, b = (y * cols + x, (y + 1) * cols + x + 1) if rng.random() < .5 else (y * cols + x + 1, (y + 1) * cols + x)
            if (a, b) not in arterials and (b, a) not in arterials:
                arterials.append((a, b))
        self.edges = grid + arterials
        self.kind = ["street"] * len(grid) + ["arterial"] * len(arterials)
        self.length = [math.dist(self.xy[a], self.xy[b]) for a, b in self.edges]
        self.base = [0.6 if k == "arterial" else rng.choice([1.0, 1.0, 1.15, 1.3]) for k in self.kind]
        self.load = [0.1 if k == "arterial" else rng.uniform(0.2, 1.1) for k in self.kind]
        self.shape = [[] for _ in self.edges]          # straight segments: no intermediate points
        self.name = ["" for _ in self.edges]

    # -- real road network (OpenStreetMap slice built by tools/fetch_osm.py); coordinates in km
    def _osm(self, d: dict, rng) -> None:
        self.xy = [tuple(p) for p in d["nodes"]]
        self.edges = [(e["a"], e["b"]) for e in d["edges"]]
        self.length = [e["len"] for e in d["edges"]]                  # polyline length (>= straight distance)
        self.shape = [e["shape"] for e in d["edges"]]                 # intermediate points a -> b, for drawing and rider motion
        self.name = [e["name"] for e in d["edges"]]
        cls = {"motorway": "arterial", "trunk": "arterial", "primary": "arterial", "secondary": "arterial", "tertiary": "collector"}
        self.kind = [cls.get(e["hw"], "street") for e in d["edges"]]
        base = {"arterial": 0.65, "collector": 0.85}
        self.base = [base.get(k) or rng.choice([1.0, 1.0, 1.15, 1.3]) for k in self.kind]
        self.load = [0.1 if k == "arterial" else 0.3 if k == "collector" else rng.uniform(0.15, 0.8) for k in self.kind]

    def _connected(self, edges) -> bool:
        nb = [[] for _ in range(self.n)]
        for a, b in edges:
            nb[a].append(b)
            nb[b].append(a)
        seen, stack = {0}, [0]
        while stack:
            for v in nb[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == self.n

    @staticmethod
    def rush(t: float) -> float:
        """Congestion level in [0,1]: two Gaussian peaks (morning 08:30, evening 17:30)."""
        m = t % 1440
        return min(1.0, math.exp(-((m - 510) / 70) ** 2) + math.exp(-((m - 1050) / 80) ** 2))

    def update_traffic(self, t: float) -> None:
        r = self.rush(t)
        for i in range(len(self.edges)):
            wob = 1 + 0.1 * math.sin(t / 15 + self.phase[i])
            f = max(F_MIN, self.base[i] * (1 + r * self.load[i]) * wob * self.incident[i] * self.weather)
            self.factor[i] = f
            self.w[i] = self.length[i] * f

    def euclid(self, a: int, b: int) -> float:
        return math.dist(self.xy[a], self.xy[b])

    def path_length(self, path: list[int]) -> float:
        return sum(self.length[self.eid[(a, b)]] for a, b in zip(path, path[1:]))

    def path_cost(self, path: list[int]) -> float:
        return sum(self.w[self.eid[(a, b)]] for a, b in zip(path, path[1:]))


# --------------------------------------------------------------------------- shortest paths
@dataclass
class Route:
    method: str
    path: list[int]
    cost: float
    visited: list[int] = field(default_factory=list)   # settle order, used for the search-area overlay

    @property
    def expanded(self) -> int:
        return len(self.visited)


def _trace(prev: list[int], dst: int) -> list[int]:
    out = [dst]
    while prev[out[-1]] != -1:
        out.append(prev[out[-1]])
    return out[::-1]


def dijkstra_all(g: RoadGraph, src: int, dst: int | None = None):
    """Returns (dist, prev, settle_order). Stops early when `dst` is settled."""
    dist, prev, done = [INF] * g.n, [-1] * g.n, [False] * g.n
    dist[src], pq, order = 0.0, [(0.0, src)], []
    while pq:
        d, u = heapq.heappop(pq)
        if done[u]:
            continue                       # stale heap entry (lazy deletion instead of decrease-key)
        done[u] = True
        order.append(u)
        if u == dst:
            break
        for v, e in g.adj[u]:
            nd = d + g.w[e]
            if nd < dist[v]:
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return dist, prev, order


def dijkstra(g: RoadGraph, src: int, dst: int) -> Route:
    dist, prev, order = dijkstra_all(g, src, dst)
    return Route("dijkstra", _trace(prev, dst), dist[dst], order)


def astar(g: RoadGraph, src: int, dst: int) -> Route:
    """f(n) = g(n) + h(n), h = F_MIN * straight-line distance (admissible + consistent => optimal)."""
    gs, prev, done = [INF] * g.n, [-1] * g.n, [False] * g.n
    gs[src], order = 0.0, []
    pq = [(F_MIN * g.euclid(src, dst), src)]
    while pq:
        _, u = heapq.heappop(pq)
        if done[u]:
            continue
        done[u] = True
        order.append(u)
        if u == dst:
            break
        for v, e in g.adj[u]:
            ng = gs[u] + g.w[e]
            if ng < gs[v]:
                gs[v], prev[v] = ng, u
                heapq.heappush(pq, (ng + F_MIN * g.euclid(v, dst), v))
    return Route("astar", _trace(prev, dst), gs[dst], order)


def bidirectional(g: RoadGraph, src: int, dst: int) -> Route:
    """Grow a ball from both ends; stop when top_f + top_b >= best meeting cost mu."""
    if src == dst:
        return Route("bidirectional", [src], 0.0, [src])
    dist = ([INF] * g.n, [INF] * g.n)
    prev = ([-1] * g.n, [-1] * g.n)
    done = ([False] * g.n, [False] * g.n)
    pq = [[(0.0, src)], [(0.0, dst)]]
    dist[0][src] = dist[1][dst] = 0.0
    mu, meet, order = INF, -1, []
    while pq[0] and pq[1]:
        if pq[0][0][0] + pq[1][0][0] >= mu:
            break
        s = 0 if pq[0][0][0] <= pq[1][0][0] else 1       # expand the side with the smaller frontier key
        d, u = heapq.heappop(pq[s])
        if done[s][u]:
            continue
        done[s][u] = True
        order.append(u)
        for v, e in g.adj[u]:
            nd = d + g.w[e]
            if nd < dist[s][v]:
                dist[s][v], prev[s][v] = nd, u
                heapq.heappush(pq[s], (nd, v))
            if dist[s][v] + dist[1 - s][v] < mu:
                mu, meet = dist[s][v] + dist[1 - s][v], v
    left = _trace(prev[0], meet)
    right = _trace(prev[1], meet)[::-1][1:]
    return Route("bidirectional", left + right, mu, order)


ROUTERS = {"dijkstra": dijkstra, "astar": astar, "bidirectional": bidirectional}


# --------------------------------------------------------------------------- assignment
def hungarian(cost: list[list[float]]) -> list[int]:
    """Minimum-cost assignment of n rows to m >= n columns (Kuhn-Munkres with potentials).
    Returns, for each row, the chosen column."""
    n, m = len(cost), len(cost[0])
    assert n <= m, "need at least as many columns as rows"
    u, v, p, way = [0.0] * (n + 1), [0.0] * (m + 1), [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [INF] * (m + 1), [False] * (m + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], INF, 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:                           # augment along the alternating path
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    ans = [-1] * n
    for j in range(1, m + 1):
        if p[j]:
            ans[p[j] - 1] = j - 1
    return ans


def greedy_assign(cost: list[list[float]]) -> list[int]:
    """Rows in order each grab the cheapest still-free column (what 'nearest rider' does)."""
    used, ans = set(), []
    for row in cost:
        j = min((j for j in range(len(row)) if j not in used), key=row.__getitem__)
        used.add(j)
        ans.append(j)
    return ans


def assignment_cost(cost, ans) -> float:
    return sum(cost[i][j] for i, j in enumerate(ans))


# --------------------------------------------------------------------------- clustering
def kmeans(points: list[tuple[float, float]], k: int, seed: int = 0, iters: int = 50):
    """Lloyd's algorithm with k-means++ seeding. Returns (centers, assignment, inertia_history)."""
    rng = random.Random(seed)
    k = min(k, len(points))
    centers = [rng.choice(points)]
    while len(centers) < k:
        d2 = [min((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 for c in centers) for p in points]
        centers.append(rng.choices(points, weights=d2 if sum(d2) else None)[0])
    history, assign = [], [0] * len(points)
    for _ in range(iters):
        assign = [min(range(k), key=lambda c: (p[0] - centers[c][0]) ** 2 + (p[1] - centers[c][1]) ** 2) for p in points]
        history.append(sum((p[0] - centers[a][0]) ** 2 + (p[1] - centers[a][1]) ** 2 for p, a in zip(points, assign)))
        new = []
        for c in range(k):
            mem = [p for p, a in zip(points, assign) if a == c]
            new.append((sum(p[0] for p in mem) / len(mem), sum(p[1] for p in mem) / len(mem)) if mem else centers[c])
        if new == centers:
            break
        centers = new
    return centers, assign, history


# --------------------------------------------------------------------------- TSP (multi-stop batching)
def tour_cost(tour: list[int], D: list[list[float]]) -> float:
    return sum(D[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def tsp_nearest_neighbor(D, start: int = 0) -> list[int]:
    tour, left = [start], set(range(len(D))) - {start}
    while left:
        nxt = min(left, key=lambda j: D[tour[-1]][j])
        tour.append(nxt)
        left.remove(nxt)
    return tour


def tsp_two_opt(tour: list[int], D) -> list[int]:
    """Reverse segments while it shortens the tour (local search; stops at a 2-opt local optimum)."""
    tour, improved = tour[:], True
    while improved:
        improved = False
        for i in range(1, len(tour) - 1):
            for j in range(i + 1, len(tour)):
                cand = tour[:i] + tour[i:j + 1][::-1] + tour[j + 1:]
                if tour_cost(cand, D) < tour_cost(tour, D) - 1e-12:
                    tour, improved = cand, True
    return tour


def tsp_annealing(tour: list[int], D, seed: int = 1, t0: float = 1.0, alpha: float = 0.995, steps: int = 4000, trace: list | None = None) -> list[int]:
    """Simulated annealing: accept a worse neighbour with probability exp(-delta / T), T <- alpha * T."""
    rng = random.Random(seed)
    cur, best, T = tour[:], tour[:], t0
    cc = bc = tour_cost(cur, D)
    for _ in range(steps):
        i, j = sorted(rng.sample(range(1, len(cur)), 2))
        cand = cur[:i] + cur[i:j + 1][::-1] + cur[j + 1:]
        cd = tour_cost(cand, D)
        if cd < cc or rng.random() < math.exp(-(cd - cc) / max(T, 1e-9)):
            cur, cc = cand, cd
            if cc < bc:
                best, bc = cur[:], cc
        T *= alpha
        if trace is not None and _ % 100 == 0:
            trace.append((cc, bc))      # (current cost, best cost) for convergence plots
    return best


def tsp_brute_force(D) -> list[int]:
    from itertools import permutations
    best = min(permutations(range(1, len(D))), key=lambda p: tour_cost([0, *p], D))
    return [0, *best]


# --------------------------------------------------------------------------- Monte Carlo
def monte_carlo_eta(g: RoadGraph, path: list[int], speed: float, n: int = 400, sigma: float = 0.25, seed: int | None = None, deadline: float | None = None):
    """Sample travel times: every edge gets an independent log-normal noise, all edges share one
    correlated 'weather/incident' shock. Returns summary statistics (minutes) plus a histogram."""
    rng = random.Random(seed)
    base = [g.w[g.eid[(a, b)]] / speed for a, b in zip(path, path[1:])]
    det = sum(base)
    samples = []
    for _ in range(n):
        shock = rng.lognormvariate(0, sigma / 2)
        samples.append(shock * sum(b * rng.lognormvariate(0, sigma) for b in base))
    samples.sort()
    mean = sum(samples) / n
    std = math.sqrt(sum((s - mean) ** 2 for s in samples) / n)
    lo, hi = samples[0], samples[-1]
    width = (hi - lo) / 16 or 1.0
    hist = [0] * 16
    for s in samples:
        hist[min(15, int((s - lo) / width))] += 1
    p_within = None if deadline is None else sum(s <= deadline for s in samples) / n      # P(trip time <= deadline)
    return {"deterministic": det, "mean": mean, "std": std, "p50": samples[n // 2], "p90": samples[int(n * .9)],
            "hist": hist, "lo": lo, "hi": hi, "p_within": p_within}
