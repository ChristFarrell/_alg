"""Dispatch rules (hard constraints) and "why is this order blocked?" explanations.

A rule is a predicate over (rider, order, context). A pair is *feasible* when every active rule holds.
Infeasible pairs get a huge cost in the assignment matrix, so the optimiser never picks them.
When an order has no feasible rider, `explain_block` returns a minimal conflicting rule set, found by
deletion (the same idea as a minimal unsatisfiable core in SAT solving).
"""
from __future__ import annotations

SHIFTS = {"AM": (360, 960), "PM": (720, 1320), "FULL": (360, 1320)}   # minutes after midnight: 06-16, 12-22, 06-22
MAX_PICKUP_COST = 7.0                                                # road-cost units (about 8 minutes of driving)

RULES = {
    "shift": {"title": "On shift", "desc": "The rider is on duty now (not sick) and can finish the whole order before the shift ends."},
    "vehicle": {"title": "Vehicle fits", "desc": "Food is delivered by motorbike only (cars never take food). Group rides (3+ people) need a car; bikes cannot take them."},
    "range": {"title": "Pickup range", "desc": "The road distance from the rider to the pickup must stay within about 6-8 minutes of driving (4.5 km on the real map)."},
}


def on_shift(rider: dict, now: float, finish_min: float = 0.0) -> bool:
    if rider.get("sick"):
        return False
    lo, hi = SHIFTS[rider["shift"]]
    m = now % 1440
    return lo <= m and m + finish_min <= hi


def holds(rule: str, rider: dict, order: dict, ctx: dict) -> bool:
    if rule == "shift":
        return on_shift(rider, ctx["now"], ctx["finish_min"])
    if rule == "vehicle":
        if order["type"] == "food":
            return rider["veh"] == "bike"                    # food delivery: motorbikes only
        return not order.get("bulky") or rider["veh"] == "car"   # group ride: car only
    if rule == "range":
        return ctx["pickup_cost"] <= ctx.get("max_pickup", MAX_PICKUP_COST)
    raise KeyError(rule)


def violated(active: list[str], rider: dict, order: dict, ctx: dict) -> list[str]:
    return [r for r in active if not holds(r, rider, order, ctx)]


def explain_block(active: list[str], order: dict, rows: list[tuple[dict, dict]]) -> dict:
    """rows = [(rider, ctx)] for every idle rider. Returns the minimal conflicting rule set and, for each
    rule, how many riders would become feasible if only that rule were relaxed."""
    fails = [set(violated(active, r, order, c)) for r, c in rows]
    relax = {rule: sum(1 for f in fails if f <= {rule}) for rule in active}
    core = list(active)
    for rule in list(core):                      # deletion-based minimal core: drop a rule if the rest still block everyone
        rest = [x for x in core if x != rule]
        if all(f & set(rest) for f in fails):
            core = rest
    by_rule = {rule: sum(1 for f in fails if rule in f) for rule in active}
    return {"core": core, "relax": relax, "by_rule": by_rule, "riders": len(rows)}
