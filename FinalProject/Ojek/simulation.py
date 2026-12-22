"""Dispatch simulation: riders, orders, traffic, rules, deadlines, scenarios. Thread-safe via one lock."""
from __future__ import annotations

import json
import math
import os
import random
import threading
from collections import deque

import algorithms as alg
import constraints as cons

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "balikpapan.json")
OSM = None                                  # real Balikpapan road network (tools/fetch_osm.py); RIDEBITE_MAP=grid forces the synthetic city
if os.environ.get("RIDEBITE_MAP") != "grid" and os.path.exists(DATA_FILE):
    with open(DATA_FILE) as _f:
        OSM = json.load(_f)
REAL = OSM is not None
# world unit: 1 km on the real map (30 km/h = 0.5 km/min), 0.4 km on the synthetic grid
TRAVEL_SPEED = 0.5 if REAL else 0.9         # cost units per simulated minute while working
IDLE_SPEED = 0.12 if REAL else 0.25         # slow cruising while waiting for an order
KM_PER_UNIT = 1.0 if REAL else 0.4
MAX_PICKUP = 4.5 if REAL else 7.0           # rule "Pickup range", in cost units
NEAR_NODE = 0.045 if REAL else 0.3          # customer spots lie within this distance (km) of an intersection
MAX_SNAP = 0.06 if REAL else 0.15           # restaurants farther than this from a road node are skipped
SPOT_OFFSET = 0.012 if REAL else 0.1        # customers stand ~12 m beside the street, not on the road itself
MIN_TRIP = 0.8 if REAL else 3.0             # shortest ride, world units
INCIDENT_R = 0.45 if REAL else 1.8
BIG = 1e6               # cost of an infeasible (rider, order) pair
SLA_WEIGHT = 2.0        # dispatch penalty per predicted minute of lateness (in cost units per minute x speed)
FOOD_STEPS = ["Order created", "Restaurant cooking", "Rider search (T-5 min)", "Rider to restaurant", "Delivering", "Completed"]
RIDE_STEPS = ["Order created", "Fare estimate", "Driver search", "Driver to pickup", "Trip", "Completed"]
CUISINES = ["Nasi Goreng", "Bakso", "Sate", "Ayam Geprek", "Mie Ayam", "Martabak", "Gado-Gado", "Soto", "Kopi", "Bubur", "Roti Bakar", "Dimsum"]
SUFFIX = ["Pak Budi", "Bu Ani", "Corner", "Express", "Garden", "Kitchen", "House", "Junction", "Alley", "Plaza"]
SCENARIOS = {"rain": "Heavy rain", "shortage": "Rider shortage", "closure": "Road closure"}


class Simulation:
    def __init__(self, seed: int = 7, riders: int = 50, restaurants: int = 50):
        self.seed, self.n_riders, self.n_rest = seed, riders, restaurants
        self.lock = threading.RLock()
        self.reset()

    # ------------------------------------------------------------------ setup
    def reset(self) -> None:
        with self.lock:
            rng = self.rng = random.Random(self.seed)
            self.g = g = alg.RoadGraph(seed=self.seed, osm=OSM)
            self.restaurants = self._make_restaurants()
            self.riders = [{"id": i + 1, "at": rng.randrange(g.n), "p": 0.0, "path": [], "state": "idle", "order": None,
                            "veh": "car" if rng.random() < .20 else "bike", "shift": rng.choices(["AM", "PM", "FULL"], [35, 35, 30])[0],
                            "sick": False} for i in range(self.n_riders)]
            self.t, self.running, self.speed = 480.0, True, 1.0
            self.policy, self.router, self.auto_rate = "hungarian", "astar", 0.2
            self.rules, self.sla_aware, self.rain = list(cons.RULES), True, False
            self.orders, self.done, self.oid = [], [], 0
            self.done_total, self.done_minutes, self.ontime, self.late_minutes = 0, 0.0, 0, 0.0
            self.blocked_events = 0
            self.scenario = None
            self.incidents: list[dict] = []
            self.demand = deque([self.random_spot()[1] for _ in range(40)], maxlen=80)
            self.hotspots: list[tuple[float, float]] = []
            self._next_hot = 0.0
            self._zero_stats()
            self._refresh_hotspots()
            self.create("food")
            self.create("ride")

    def _zero_stats(self) -> None:
        self.stats = {"expanded": {k: 0 for k in alg.ROUTERS}, "queries": {k: 0 for k in alg.ROUTERS},
                      "pickup_cost": {"nearest": 0.0, "hungarian": 0.0}, "pickups": {"nearest": 0, "hungarian": 0},
                      "batch_saving": 0.0, "batches": 0}

    # ------------------------------------------------------------------ places
    def _make_restaurants(self) -> list[dict]:
        """Real OSM food places snapped to the nearest road node (the marker stays at the true location);
        if the map has fewer than n_rest, synthetic ones are added on random street spots."""
        g, rng, out, used = self.g, self.rng, [], set()
        pois = list(OSM["restaurants"]) if REAL else []
        rng.shuffle(pois)
        for p in pois:
            node = min(range(g.n), key=lambda n: (g.xy[n][0] - p["x"]) ** 2 + (g.xy[n][1] - p["y"]) ** 2)
            if node in used or math.dist(g.xy[node], (p["x"], p["y"])) > MAX_SNAP:
                continue                                       # skip POIs that are not near a drivable road
            used.add(node)
            out.append({"node": node, "name": p["name"] or f"{rng.choice(CUISINES)} {rng.choice(SUFFIX)}", "x": p["x"], "y": p["y"], "real": True})
            if len(out) == self.n_rest:
                break
        while len(out) < self.n_rest:
            node, xy = self.random_spot()
            if node not in used:
                used.add(node)
                out.append({"node": node, "name": f"{rng.choice(CUISINES)} {rng.choice(SUFFIX)}", "x": xy[0], "y": xy[1], "real": False})
        for i, r in enumerate(out):
            r["id"] = i
        return out

    def random_spot(self) -> tuple[int, tuple[float, float]]:
        """A random place beside a drivable street: (graph node used for routing, drawn position).
        Edge chosen proportionally to its length, so long avenues get more customers than short alleys."""
        g, rng = self.g, self.rng
        e = rng.choices(range(len(g.edges)), weights=g.length)[0]
        a, b = g.edges[e]
        pts = [g.xy[a]] + [tuple(q) for q in g.shape[e]] + [g.xy[b]]
        near = min(NEAR_NODE, g.length[e] / 2)                # stay close to an intersection so the pin matches where the rider stops
        t = near if rng.random() < .5 else g.length[e] - near
        t += rng.uniform(-.5, .5) * near
        total = t = min(max(t, 0.0), g.length[e])
        for p, q in zip(pts, pts[1:]):                      # walk the polyline to distance t
            seg = math.dist(p, q)
            if t <= seg or q is pts[-1]:
                f = min(1.0, t / seg) if seg else 0.0
                x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
                nx, ny = (-(q[1] - p[1]) / seg, (q[0] - p[0]) / seg) if seg else (0, 0)
                side = rng.choice([-1, 1]) * SPOT_OFFSET
                node = a if total < g.length[e] / 2 else b
                return node, (x + nx * side, y + ny * side)
            t -= seg
        return a, g.xy[a]

    def far_spot(self, ref: tuple[float, float], min_dist: float) -> tuple[int, tuple[float, float]]:
        for _ in range(40):
            node, xy = self.random_spot()
            if math.dist(xy, ref) >= min_dist:
                return node, xy
        return node, xy

    # ------------------------------------------------------------------ helpers
    def route(self, a: int, b: int) -> alg.Route:
        r = alg.ROUTERS[self.router](self.g, a, b)
        self.stats["expanded"][self.router] += r.expanded
        self.stats["queries"][self.router] += 1
        return r

    def _anchor(self, r: dict) -> tuple[int, float]:
        """Node a rider can be re-routed from without teleporting, and the cost still to pay to reach it."""
        if r["path"]:
            return r["path"][0], self.g.w[self.g.eid[(r["at"], r["path"][0])]] * (1 - r["p"])
        return r["at"], 0.0

    def _log(self, o: dict, text: str) -> None:
        o["log"].append([round(self.t, 1), text])

    def _refresh_hotspots(self) -> None:
        self.hotspots = [list(c) for c in alg.kmeans(list(self.demand), 4, seed=int(self.t))[0]]

    def _price(self, length: float, surge: float) -> int:
        return int(round((8000 + length * KM_PER_UNIT * 3500) * surge / 500) * 500)

    def surge(self) -> float:
        return 1 + sum(r["state"] != "idle" for r in self.riders) / len(self.riders)

    def duty(self, r: dict) -> bool:
        return cons.on_shift(r, self.t)

    # ------------------------------------------------------------------ orders
    def create(self, kind: str) -> dict:
        with self.lock:
            rng, g = self.rng, self.g
            self.oid += 1
            o = {"id": self.oid, "type": kind, "step": 0, "start": self.t, "rider": None, "cust": 0, "cust_xy": (0, 0),
                 "log": [], "eta": None, "explored": [], "router": None, "price": None, "due": None, "p_ontime": None,
                 "blocked": None, "bulky": kind == "ride" and rng.random() < .2}      # only rides can be groups of 3+; food never needs a car
            if kind == "food":
                rest = rng.choice(self.restaurants)
                o["cust"], o["cust_xy"] = self.far_spot((rest["x"], rest["y"]), 0.4 if REAL else 1.0)   # customer lives somewhere else than the restaurant
                o.update(rest=rest, cook=rng.uniform(8, 15))
                o["ready"] = self.t + o["cook"]
                o["due"] = self.t + o["cook"] + 22                           # SLA: cooking time + 22 minutes to deliver
                self.demand.append((rest["x"], rest["y"]))
                self._log(o, f"Customer node {o['cust']}, restaurant '{rest['name']}', cooking {o['cook']:.0f} min")
            else:
                o["cust"], o["cust_xy"] = self.random_spot()
                o["dest"], o["dest_xy"] = self.far_spot(o["cust_xy"], MIN_TRIP)
                self._log(o, f"Pickup node {o['cust']}, destination node {o['dest']}" + (", GROUP of 3+ (needs a car)" if o["bulky"] else ""))
            self.demand.append(o["cust_xy"])
            self.orders.append(o)
            return o

    def pickup(self, o: dict) -> int:
        return o["rest"]["node"] if o["type"] == "food" else o["cust"]

    def dropoff(self, o: dict) -> int:
        return o["cust"] if o["type"] == "food" else o["dest"]

    def _assign(self, o: dict, r: dict, pickup_cost: float, drop_cost: float, policy: str) -> None:
        anchor, _ = self._anchor(r)
        route = self.route(anchor, self.pickup(o))
        r["path"] = ([r["path"][0]] if r["path"] else []) + route.path[1:]
        r["state"], r["order"], o["rider"], o["step"], o["blocked"] = "toPickup", o["id"], r["id"], 3, None
        o["explored"], o["router"] = route.visited, route.method
        arrive = pickup_cost / TRAVEL_SPEED
        wait = max(0.0, (o["ready"] - self.t) - arrive) if o["type"] == "food" else 0.0
        self._set_eta(o, r["path"], "pickup", extra=wait + drop_cost / TRAVEL_SPEED)
        self.stats["pickup_cost"][policy] += pickup_cost
        self.stats["pickups"][policy] += 1
        self._log(o, f"{policy} dispatch -> rider #{r['id']} ({r['veh']}), pickup cost {pickup_cost:.2f}; {route.method} expanded {route.expanded} nodes")

    def _set_eta(self, o: dict, path: list[int], leg: str, extra: float = 0.0) -> None:
        r = self.riders[o["rider"] - 1]
        full = [r["at"]] + path
        mc = alg.monte_carlo_eta(self.g, full, TRAVEL_SPEED, n=200, sigma=0.4 if self.rain else 0.25,
                                 seed=o["id"] * 31 + len(full), deadline=max(0.0, o["due"] - self.t - extra))
        o["eta"] = {"leg": leg, "mean": mc["mean"], "p90": mc["p90"], "det": mc["deterministic"], "at": self.t}
        o["p_ontime"] = mc["p_within"]

    def _dispatch(self) -> None:
        pending = sorted((o for o in self.orders if o["step"] == 2 and o["rider"] is None), key=lambda o: o["due"])   # earliest deadline first
        if not pending:
            return
        idle = [r for r in self.riders if r["state"] == "idle"]
        if not idle:
            for o in pending:
                self._block(o, {"text": "no idle rider (all busy)", "core": [], "relax": {}, "by_rule": {}, "riders": 0})
            return
        waiting, pending = pending[len(idle):], pending[:len(idle)]
        for o in waiting:
            self._block(o, {"text": "more pending orders than idle riders", "core": [], "relax": {}, "by_rule": {}, "riders": len(idle)})
        cost, pcs, drops, rows = [], [], [], []
        for o in pending:
            dist = alg.dijkstra_all(self.g, self.pickup(o))[0]                      # one search prices every rider
            drop = dist[self.dropoff(o)]
            crow, prow, orow = [], [], []
            for r in idle:
                a, off = self._anchor(r)
                pc = dist[a] + off
                arrive = self.t + pc / TRAVEL_SPEED
                start = max(arrive, o["ready"]) if o["type"] == "food" else arrive
                finish = start + drop / TRAVEL_SPEED
                ctx = {"now": self.t, "pickup_cost": pc, "finish_min": finish - self.t, "max_pickup": MAX_PICKUP}
                orow.append((r, ctx))
                if cons.violated(self.rules, r, o, ctx):
                    crow.append(BIG)
                else:
                    late = max(0.0, finish - o["due"])
                    crow.append(pc + (SLA_WEIGHT * late * TRAVEL_SPEED if self.sla_aware else 0.0))
                prow.append(pc)
            cost.append(crow); pcs.append(prow); drops.append(drop); rows.append(orow)
        ans = alg.hungarian(cost) if self.policy == "hungarian" else alg.greedy_assign(cost)
        if len(pending) > 1:
            g_ans = alg.greedy_assign(cost)
            gt, ht = alg.assignment_cost(cost, g_ans), alg.assignment_cost(cost, ans)
            if gt < BIG / 2 and ht < BIG / 2:
                self.stats["batches"] += 1
                self.stats["batch_saving"] += gt - ht
        for i, o in enumerate(pending):
            j = ans[i]
            if cost[i][j] >= BIG:
                self._block(o, cons.explain_block(self.rules, o, rows[i]))
            else:
                self._assign(o, idle[j], pcs[i][j], drops[i], self.policy)

    def _block(self, o: dict, info: dict) -> None:
        if info["core"]:
            names = " + ".join(cons.RULES[r]["title"] for r in info["core"])
            info["text"] = f"no feasible rider: {names} conflict for all {info['riders']} idle riders"
        key = info["text"]
        if not o["blocked"] or o["blocked"]["text"] != key:
            self.blocked_events += 1
            self._log(o, "BLOCKED: " + key)
        o["blocked"] = info

    # ------------------------------------------------------------------ movement
    def _roam(self, r: dict) -> int:
        nb = [v for v, _ in self.g.adj[r["at"]]]
        if self.hotspots and self.rng.random() < 0.5:                # demand-aware drift toward nearest K-Means hotspot
            here = self.g.xy[r["at"]]
            c = min(self.hotspots, key=lambda h: math.dist(h, here))
            best = min(nb, key=lambda v: math.dist(c, self.g.xy[v]))
            if math.dist(c, self.g.xy[best]) < math.dist(c, here):
                return best
        return self.rng.choice(nb)

    def _arrive(self, r: dict) -> None:
        o = next((x for x in self.orders if x["id"] == r["order"]), None)
        if o is None:
            return
        if r["state"] == "toPickup":
            if o["type"] == "food":
                r["state"] = "waitFood"
                self._log(o, "Rider at restaurant" + ("" if self.t >= o["ready"] else ", waiting for food"))
            else:
                self._start_leg(o, r, self.dropoff(o), "Customer on board")
        elif r["state"] == "waitFood" and self.t >= o["ready"]:
            self._start_leg(o, r, self.dropoff(o), "Food picked up")
        elif r["state"] == "deliver":
            self._finish(o, r)

    def _start_leg(self, o: dict, r: dict, target: int, msg: str) -> None:
        route = self.route(r["at"], target)
        r["path"], r["state"], o["step"] = route.path[1:], "deliver", 4
        o["explored"], o["router"] = route.visited, route.method
        o["trip_len"] = self.g.path_length(route.path)
        if o["type"] == "ride":
            o["price"] = self._price(o["trip_len"], self.surge())
        self._set_eta(o, r["path"], "dropoff")
        self._log(o, f"{msg}; {route.method} expanded {route.expanded} nodes, trip {o['trip_len'] * KM_PER_UNIT:.1f} km")

    def _finish(self, o: dict, r: dict) -> None:
        o["step"] = 5
        r["state"], r["order"], r["path"], r["p"] = "idle", None, [], 0.0       # rider stays where it finished
        price = o["price"] or self._price(o.get("trip_len", 5), 1.0)
        late = max(0.0, self.t - o["due"])
        self.done.insert(0, {"id": o["id"], "type": o["type"], "minutes": self.t - o["start"], "price": price, "late": late,
                             "name": o["rest"]["name"] if o["type"] == "food" else None, "rider": r["id"]})
        self.done = self.done[:40]
        self.done_total += 1
        self.done_minutes += self.t - o["start"]
        self.ontime += late <= 0
        self.late_minutes += late
        self.orders.remove(o)

    def _move(self, r: dict, dt: float) -> None:
        if r["state"] == "idle" and not r["path"]:
            r["path"] = [self._roam(r)]
        if not r["path"]:
            self._arrive(r)
            return
        budget = dt * (IDLE_SPEED if r["state"] == "idle" else TRAVEL_SPEED)
        while r["path"]:
            w = self.g.w[self.g.eid[(r["at"], r["path"][0])]]
            need = (1 - r["p"]) * w
            if budget < need:
                r["p"] += budget / w
                return
            budget -= need
            r["at"], r["p"] = r["path"].pop(0), 0.0
        self._arrive(r)

    # ------------------------------------------------------------------ main step
    def tick(self, dt_real: float) -> None:
        with self.lock:
            if not self.running:
                return
            dt = dt_real * self.speed
            self.t += dt
            self.g.update_traffic(self.t)
            for inc in [i for i in self.incidents if i["until"] < self.t]:
                self.incidents.remove(inc)
                for e in inc["edges"]:
                    self.g.incident[e] = 1.0
            if self.rng.random() < self.auto_rate * (1.6 if self.rain else 1.0) * dt:        # Poisson-like arrivals, more in rain
                self.create("food" if self.rng.random() < .55 else "ride")
            for o in list(self.orders):
                if o["step"] == 0:
                    o["step"] = 1
                    if o["type"] == "ride":
                        quote = alg.dijkstra(self.g, o["cust"], o["dest"])
                        o["price"] = self._price(self.g.path_length(quote.path), self.surge())
                        o["due"] = self.t + 12 + 1.3 * quote.cost / TRAVEL_SPEED               # SLA: 12 min pickup allowance + 30 % slack
                        self._log(o, f"Fare estimate Rp {o['price']:,} (surge x{self.surge():.2f}), promised within {o['due'] - self.t:.0f} min")
                elif o["step"] == 1 and (o["type"] == "ride" or o["ready"] - self.t <= 5):
                    o["step"] = 2
                    self._log(o, "Searching for a rider")
            self._dispatch()
            for r in self.riders:
                self._move(r, dt)
            if self.t >= self._next_hot:
                self._next_hot = self.t + 30
                self._refresh_hotspots()

    # ------------------------------------------------------------------ user actions
    def add_incident(self, center: int | None = None, radius: float = INCIDENT_R, severity: float = 3.5, minutes: float = 25) -> None:
        with self.lock:
            g = self.g
            c = self.rng.randrange(g.n) if center is None else center
            edges = [i for i, (a, b) in enumerate(g.edges) if math.dist(g.xy[a], g.xy[c]) < radius]
            for e in edges:
                g.incident[e] = max(g.incident[e], severity)
            self.incidents.append({"x": g.xy[c][0], "y": g.xy[c][1], "until": self.t + minutes, "edges": edges})

    def burst(self, n: int = 8) -> None:
        with self.lock:
            for _ in range(n):
                self.create("ride")

    def clear_orders(self) -> None:
        """Drop every active and completed order. Riders become idle (and on duty) but finish the edge they are on (no teleport)."""
        with self.lock:
            self.orders, self.done = [], []
            self.done_total, self.done_minutes, self.ontime, self.late_minutes, self.blocked_events = 0, 0.0, 0, 0.0, 0
            self.scenario = None
            for r in self.riders:
                r["state"], r["order"], r["path"] = "idle", None, r["path"][:1] if r["p"] > 0 else []
                r["sick"] = False                                       # Reset brings everybody back on duty:
                if not cons.on_shift(r, self.t) and 6 * 60 <= self.t % 1440 < 22 * 60:
                    r["shift"] = "FULL"                                  # riders whose shift window is closed now get a full shift
            self._zero_stats()

    def _totals(self) -> dict:
        return {"n": self.done_total, "minutes": self.done_minutes, "ontime": self.ontime, "late": self.late_minutes}

    def _kpis(self, a: dict, b: dict | None = None) -> dict:
        """Average KPIs of the orders completed between totals b and a (b=None: since the beginning)."""
        b = b or {"n": 0, "minutes": 0.0, "ontime": 0, "late": 0.0}
        n = a["n"] - b["n"]
        return {"n": n, "avg_minutes": (a["minutes"] - b["minutes"]) / n if n else None,
                "ontime_pct": 100 * (a["ontime"] - b["ontime"]) / n if n else None, "avg_late": (a["late"] - b["late"]) / n if n else None}

    def set_scenario(self, name: str) -> None:
        """Apply a what-if scenario and remember the KPI baseline so the UI can show before/after."""
        with self.lock:
            self._clear_scenario_effects()
            if name == "reset":
                self.scenario = None
                return
            before = self._kpis(self._totals())
            self.scenario = {"name": name, "label": SCENARIOS[name], "t0": self.t, "mark": self._totals(), "before": before}
            if name == "rain":
                self.rain, self.g.weather = True, 1.35
            elif name == "shortage":
                for r in self.rng.sample(self.riders, int(len(self.riders) * .4)):
                    r["sick"] = True
            elif name == "closure":
                b = self.g.bounds
                mid = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
                centre = min(range(self.g.n), key=lambda n: math.dist(self.g.xy[n], mid))
                self.add_incident(center=centre, radius=INCIDENT_R * 0.9, severity=40, minutes=60)

    def _clear_scenario_effects(self) -> None:
        self.rain, self.g.weather = False, 1.0
        for r in self.riders:
            r["sick"] = False
        for inc in self.incidents:
            for e in inc["edges"]:
                self.g.incident[e] = 1.0
        self.incidents = []

    # ------------------------------------------------------------------ views
    def snapshot(self) -> dict:
        with self.lock:
            g, st = self.g, self.stats
            avg = lambda k: st["pickup_cost"][k] / st["pickups"][k] if st["pickups"][k] else None
            orders = []
            for o in self.orders:
                r = self.riders[o["rider"] - 1] if o["rider"] else None
                x = dict(o)
                x["path"] = ([r["at"]] + r["path"]) if r else []
                x["cook_left"] = max(0.0, o["ready"] - self.t) if o["type"] == "food" else None
                orders.append(x)
            tot = self._totals()
            scen = None
            if self.scenario:
                s = self.scenario
                scen = {"name": s["name"], "label": s["label"], "since": self.t - s["t0"], "before": s["before"], "after": self._kpis(tot, s["mark"])}
            return {
                "t": self.t, "running": self.running, "speed": self.speed, "policy": self.policy, "router": self.router,
                "auto_rate": self.auto_rate, "surge": self.surge(), "rush": g.rush(self.t), "rain": self.rain,
                "rules": self.rules, "sla_aware": self.sla_aware, "scenario": scen,
                "factor": [round(f, 2) for f in g.factor], "hotspots": self.hotspots,
                "incidents": [{"x": i["x"], "y": i["y"], "left": i["until"] - self.t} for i in self.incidents],
                "riders": [{"id": r["id"], "at": r["at"], "next": r["path"][0] if r["path"] else -1, "p": r["p"], "state": r["state"],
                            "order": r["order"], "veh": r["veh"], "shift": r["shift"], "sick": r["sick"], "duty": self.duty(r)} for r in self.riders],
                "orders": orders, "done": self.done[:30],
                "stats": {"done": self.done_total, "avg_minutes": self._kpis(tot)["avg_minutes"], "ontime_pct": self._kpis(tot)["ontime_pct"],
                          "avg_late": self._kpis(tot)["avg_late"], "blocked_events": self.blocked_events,
                          "blocked_now": sum(1 for o in self.orders if o["blocked"]),
                          "expanded": st["expanded"], "queries": st["queries"], "avg_pickup": {k: avg(k) for k in st["pickup_cost"]},
                          "batch_saving": st["batch_saving"], "batches": st["batches"],
                          "busy": sum(r["state"] != "idle" for r in self.riders), "riders": len(self.riders),
                          "on_duty": sum(self.duty(r) for r in self.riders)},
            }

    def static_map(self) -> dict:
        g = self.g
        common = {"bounds": g.bounds, "nodes": g.xy, "edges": g.edges, "kind": g.kind, "shape": g.shape, "restaurants": self.restaurants,
                  "km_per_unit": KM_PER_UNIT, "steps": {"food": FOOD_STEPS, "ride": RIDE_STEPS},
                  "rules": [{"id": k, **v} for k, v in cons.RULES.items()], "scenarios": SCENARIOS}
        if REAL:                                  # OSM building footprints (extruded in 3D by the renderer)
            return {**common, "mode": "osm", "buildings": OSM["buildings"], "attribution": OSM["attribution"], "blocks": []}
        rng, blocks = random.Random(self.seed + 1), []      # synthetic fallback: buildings placed inside each grid cell
        for cy in range(g.rows - 1):
            for cx in range(g.cols - 1):
                x0, y0 = g.xy[cy * g.cols + cx]
                x1, y1 = g.xy[(cy + 1) * g.cols + cx + 1]
                downtown = 1 - math.dist((cx + .5, cy + .5), (g.cols / 2, g.rows / 2)) / 8
                for i in range(rng.choice([1, 2, 2, 3])):
                    w, d = rng.uniform(.18, .34), rng.uniform(.18, .34)
                    bx, by = x0 + .13 + rng.uniform(0, max(.01, x1 - x0 - .26 - w)), y0 + .13 + rng.uniform(0, max(.01, y1 - y0 - .26 - d))
                    h = rng.uniform(.1, .22) + max(0, downtown) * rng.uniform(0, .75)
                    blocks.append({"p": [[bx, by], [bx + w, by], [bx + w, by + d], [bx, by + d]], "lv": h / 0.0035, "synthetic": True})
        return {**common, "mode": "grid", "buildings": blocks, "attribution": "synthetic city", "blocks": []}
