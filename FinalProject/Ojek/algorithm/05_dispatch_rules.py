"""HW 3 and HW 12 - Logic and SAT: hard dispatch rules and the minimal conflicting rule set (UNSAT core).

Question answered: when an order gets no rider, WHICH rules collide? Same idea as a minimal unsatisfiable core.
Run:  python3 algorithm/05_dispatch_rules.py
"""
from _common import table, title

import constraints as C

RULES = ["shift", "vehicle", "range"]
NOW = 8 * 60 + 30                                              # 08:30

# 10 idle riders: (id, vehicle, shift, sick, pickup distance in km)
riders = [(1, "bike", "FULL", False, 1.0), (2, "bike", "AM", False, 2.0), (3, "bike", "FULL", True, 0.8),
          (4, "bike", "PM", False, 1.5), (5, "car", "FULL", True, 1.2), (6, "car", "PM", False, 1.0),
          (7, "car", "FULL", False, 6.2), (8, "bike", "FULL", False, 3.0), (9, "car", "AM", True, 2.5),
          (10, "bike", "FULL", False, 0.5)]
rows = [({"id": i, "veh": v, "shift": s, "sick": sick}, {"now": NOW, "finish_min": 30, "pickup_cost": km, "max_pickup": 4.5})
        for i, v, s, sick, km in riders]


def report(order):
    title(f"Order: {order['name']}")
    out = []
    for r, ctx in rows:
        bad = C.violated(RULES, r, order, ctx)
        out.append([r["id"], r["veh"], r["shift"], "sick" if r["sick"] else "ok", f"{ctx['pickup_cost']:.1f}",
                    ", ".join(bad) or "-", "FEASIBLE" if not bad else "no"])
    table(["rider", "vehicle", "shift", "health", "km", "violated rules", "can take it?"], out)
    ok = sum(1 for o in out if o[-1] == "FEASIBLE")
    print(f"\nfeasible riders: {ok} of {len(rows)}")
    if ok == 0:
        ex = C.explain_block(RULES, order, rows)
        print(f"BLOCKED. Minimal conflicting rules (the core): {ex['core']}")
        print(f"riders failing each rule : {ex['by_rule']}")
        print(f"freed if ONLY this rule is relaxed: {ex['relax']}")


report({"name": "food order (bikes only)", "type": "food"})
report({"name": "group ride, 4 people (cars only)", "type": "ride", "bulky": True})

print("\nTry it: edit the rider list above (e.g. change rider 6 from shift PM to FULL, and the group ride is no longer blocked: it is a car in range) and the block disappears.")
