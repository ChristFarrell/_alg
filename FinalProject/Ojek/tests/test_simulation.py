"""Invariants of the live simulation and the rules engine. Run: python tests/test_simulation.py"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import constraints as cons
import simulation as sm


def pos(sim, r):
    a = sim.g.xy[r["at"]]
    if not r["path"]:
        return a
    b = sim.g.xy[r["path"][0]]
    return (a[0] + (b[0] - a[0]) * r["p"], a[1] + (b[1] - a[1]) * r["p"])


def run(sim, steps=3000, dt=0.1, hook=None):
    limit = dt * sm.TRAVEL_SPEED / 0.6 + 0.03    # farthest a rider may move in one tick: budget / fastest traffic factor (+ slack for curved shapes)
    for i in range(steps):
        before = [pos(sim, r) for r in sim.riders]
        sim.tick(dt)
        for r, b in zip(sim.riders, before):        # no teleporting: positions are continuous
            assert math.dist(pos(sim, r), b) <= limit, "teleport"
        if hook:
            hook(i)


def test_invariants():
    s = sm.Simulation()
    run(s, hook=lambda i: s.burst() if i in (300, 1500) else None)
    busy = [r["order"] for r in s.riders if r["order"]]
    assert len(busy) == len(set(busy)), "an order has two riders"
    for o in s.orders:
        if o["rider"]:
            assert s.riders[o["rider"] - 1]["order"] == o["id"]
    assert s.done_total > 10


def test_rules_respected():
    s = sm.Simulation()
    s.auto_rate = 0.6
    seen = set()

    def hook(_):
        for o in s.orders:
            if o["rider"] and o["id"] not in seen:
                seen.add(o["id"])
                r = s.riders[o["rider"] - 1]
                assert o["type"] != "food" or r["veh"] == "bike", "food given to a car"
                assert not o["bulky"] or r["veh"] == "car", "group ride given to a bike"
                assert not r["sick"]
    run(s, 3000, hook=hook)
    assert len(seen) > 20


def test_explain_block_minimal_core():
    order = {"type": "ride", "bulky": True}
    bike = {"veh": "bike", "shift": "FULL", "sick": False}
    car_off = {"veh": "car", "shift": "PM", "sick": False}
    ctx = {"now": 540.0, "pickup_cost": 2.0, "finish_min": 20.0}            # 09:00, PM shift not started
    info = cons.explain_block(list(cons.RULES), order, [(bike, ctx)] * 10 + [(car_off, ctx)] * 2)
    assert set(info["core"]) == {"shift", "vehicle"}
    assert info["relax"] == {"shift": 2, "vehicle": 10, "range": 0}


def test_shift_end_blocks_late_start():
    rider = {"shift": "AM", "sick": False}
    assert cons.on_shift(rider, 15 * 60, 30) and not cons.on_shift(rider, 15 * 60 + 45, 30)


def test_shortage_scenario_and_baseline():
    s = sm.Simulation()
    run(s, 1500)
    s.set_scenario("shortage")
    assert sum(r["sick"] for r in s.riders) == 20
    snap = s.snapshot()
    assert snap["scenario"]["before"]["n"] == s.done_total or snap["scenario"]["before"]["n"] > 0
    s.set_scenario("reset")
    assert not any(r["sick"] for r in s.riders) and s.snapshot()["scenario"] is None


def test_clear_orders_keeps_riders_continuous():
    s = sm.Simulation()
    run(s, 800)
    s.clear_orders()
    assert not s.orders and all(r["state"] == "idle" for r in s.riders)
    run(s, 200)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
