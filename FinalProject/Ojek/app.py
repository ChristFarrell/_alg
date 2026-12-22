"""Flask server: serves the dashboard, runs the simulation in a background thread, exposes algorithm labs."""
import inspect
import os
import random
import threading
import time

from flask import Flask, jsonify, request, send_file, send_from_directory

import algorithms as alg
import benchmarks
import constraints
from simulation import KM_PER_UNIT, TRAVEL_SPEED, Simulation

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0   # always serve fresh CSS/JS while developing
sim = Simulation()


def _loop() -> None:
    last = time.perf_counter()
    while True:
        time.sleep(0.05)
        now = time.perf_counter()
        sim.tick(min(0.25, now - last))
        last = now


@app.get("/")
def index():
    return send_from_directory(app.root_path, "index.html")


SOURCE_FUNCS = ["dijkstra_all", "dijkstra", "astar", "bidirectional", "hungarian", "greedy_assign", "kmeans",
                "tsp_nearest_neighbor", "tsp_two_opt", "tsp_annealing", "monte_carlo_eta"]


@app.get("/api/sources")
def api_sources():
    """Real source code of each algorithm, so the teaching panel never drifts from the implementation."""
    src = {n: inspect.getsource(getattr(alg, n)) for n in SOURCE_FUNCS}
    src["update_traffic"] = inspect.getsource(alg.RoadGraph.update_traffic)
    src["rush"] = inspect.getsource(alg.RoadGraph.rush)
    src["explain_block"] = inspect.getsource(constraints.explain_block)
    return jsonify(src)


@app.get("/api/context")
def api_context():
    """Dim background roads/buildings around the active area (tools/fetch_context.py); optional."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "context.json")
    return send_file(path, mimetype="application/json") if os.path.exists(path) else ("{}", 404)


@app.get("/api/map")
def api_map():
    return jsonify(sim.static_map())


@app.get("/api/state")
def api_state():
    return jsonify(sim.snapshot())


@app.post("/api/orders")
def api_orders():
    kind = (request.get_json(silent=True) or {}).get("type")
    if kind not in ("food", "ride"):
        return jsonify(error="type must be 'food' or 'ride'"), 400
    return jsonify(id=sim.create(kind)["id"])


@app.post("/api/burst")
def api_burst():
    sim.burst()
    return jsonify(ok=True)


@app.post("/api/incident")
def api_incident():
    sim.add_incident()
    return jsonify(ok=True)


@app.post("/api/scenario")
def api_scenario():
    name = (request.get_json(silent=True) or {}).get("name")
    if name not in ("rain", "shortage", "closure", "reset"):
        return jsonify(error="name must be rain | shortage | closure | reset"), 400
    sim.set_scenario(name)
    return jsonify(ok=True)


@app.get("/api/bench/<kind>")
def api_bench(kind):
    with sim.lock:
        if kind == "routers":
            return jsonify(benchmarks.bench_routers(sim.g, pairs=request.args.get("n", 200, type=int)))
        if kind == "dispatch":
            return jsonify(benchmarks.bench_dispatch(sim.g, trials=request.args.get("n", 60, type=int)))
        if kind == "tsp":
            return jsonify(benchmarks.bench_tsp(sim.g, trials=request.args.get("n", 12, type=int)))
    return jsonify(error="unknown benchmark"), 404


@app.post("/api/clear")
def api_clear():
    sim.clear_orders()
    return jsonify(ok=True)


@app.post("/api/reset")
def api_reset():
    sim.reset()
    return jsonify(ok=True)


@app.post("/api/settings")
def api_settings():
    body = request.get_json(silent=True) or {}
    with sim.lock:
        if body.get("policy") in ("nearest", "hungarian"):
            sim.policy = body["policy"]
        if body.get("router") in alg.ROUTERS:
            sim.router = body["router"]
        if isinstance(body.get("speed"), (int, float)):
            sim.speed = max(0.25, min(10.0, float(body["speed"])))
        if isinstance(body.get("auto_rate"), (int, float)):
            sim.auto_rate = max(0.0, min(2.0, float(body["auto_rate"])))
        if isinstance(body.get("rules"), list):
            sim.rules = [r for r in body["rules"] if r in constraints.RULES]
        if isinstance(body.get("sla_aware"), bool):
            sim.sla_aware = body["sla_aware"]
        if isinstance(body.get("running"), bool):
            sim.running = body["running"]
    return jsonify(ok=True)


# ------------------------------------------------------------------ algorithm labs (each is a read-only experiment)
def _rng() -> random.Random:
    return random.Random(request.args.get("seed", type=int) or random.randrange(1 << 30))


@app.get("/api/lab/routers")
def lab_routers():
    with sim.lock:
        g, rng = sim.g, _rng()
        while True:
            a, b = rng.randrange(g.n), rng.randrange(g.n)
            if g.euclid(a, b) > 0.4 * g.diag:
                break
        out = {k: {"path": r.path, "cost": r.cost, "expanded": r.expanded, "visited": r.visited}
               for k, r in ((k, f(g, a, b)) for k, f in alg.ROUTERS.items())}
        best = out["dijkstra"]["path"]
        return jsonify(src=a, dst=b, results=out, straight_km=g.euclid(a, b) * KM_PER_UNIT,
                       road_km=g.path_length(best) * KM_PER_UNIT, nodes=g.n)


@app.get("/api/lab/assignment")
def lab_assignment():
    n = request.args.get("n", 6, type=int)
    with sim.lock:
        g, rng = sim.g, _rng()
        orders = rng.sample(range(g.n), n)
        riders = rng.sample(range(g.n), n + 3)
        cost = [[d[r] for r in riders] for d in (alg.dijkstra_all(g, o)[0] for o in orders)]
        gr, hu = alg.greedy_assign(cost), alg.hungarian(cost)
        return jsonify(orders=orders, riders=riders, greedy=gr, hungarian=hu,
                       greedy_cost=alg.assignment_cost(cost, gr), hungarian_cost=alg.assignment_cost(cost, hu))


@app.get("/api/lab/kmeans")
def lab_kmeans():
    k = request.args.get("k", 4, type=int)
    with sim.lock:
        pts = list(sim.demand)
        centers, assign, hist = alg.kmeans(pts, k, seed=_rng().randrange(1 << 20))
        return jsonify(points=pts, centers=centers, assign=assign, inertia=hist, k=k)


@app.get("/api/lab/tsp")
def lab_tsp():
    k = min(9, max(4, request.args.get("k", 8, type=int)))
    with sim.lock:
        g, rng = sim.g, _rng()
        stops = rng.sample(range(g.n), k)
        searches = [alg.dijkstra_all(g, s) for s in stops]
        D = [[searches[i][0][stops[j]] for j in range(k)] for i in range(k)]
        nn = alg.tsp_nearest_neighbor(D)
        two = alg.tsp_two_opt(nn, D)
        trace: list = []
        sa = alg.tsp_annealing(nn, D, seed=rng.randrange(1 << 20), t0=max(D[0]) / 4, trace=trace)
        opt = alg.tsp_brute_force(D) if k <= 8 else None

        def polyline(tour):
            pts = []
            for i in range(k):
                a, b = tour[i], tour[(i + 1) % k]
                seg = alg._trace(searches[a][1], stops[b])
                pts += seg if not pts else seg[1:]
            return pts
        tours = {"Nearest neighbour": nn, "NN + 2-opt": two, "Simulated annealing": sa}
        if opt:
            tours["Brute force (optimal)"] = opt
        return jsonify(sa_trace=trace, stops=stops, tours={n: {"order": t, "cost": alg.tour_cost(t, D), "poly": polyline(t)} for n, t in tours.items()})


@app.get("/api/lab/montecarlo")
def lab_montecarlo():
    sigma = request.args.get("sigma", 0.25, type=float)
    with sim.lock:
        g, rng = sim.g, _rng()
        while True:
            a, b = rng.randrange(g.n), rng.randrange(g.n)
            if g.euclid(a, b) > 0.4 * g.diag:
                break
        route = alg.astar(g, a, b)
        return jsonify(path=route.path, **alg.monte_carlo_eta(g, route.path, TRAVEL_SPEED, n=3000, sigma=sigma))


if __name__ == "__main__":
    threading.Thread(target=_loop, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, threaded=True, use_reloader=False)
