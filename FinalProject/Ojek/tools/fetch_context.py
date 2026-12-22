"""Download dim background context (roads and buildings around/beyond the active area) from OpenStreetMap.

    python tools/fetch_context.py            # whole Balikpapan region
Output: data/context.json  (polylines + footprints in the same km coordinates as data/balikpapan.json).
These are drawn only for orientation; riders never use them. Data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_osm import overpass            # same mirror / retry logic

HERE = os.path.dirname(os.path.abspath(__file__))
BBOX = (-1.3300, 116.7500, -1.1500, 116.9500)             # S, W, N, E
ACTIVE = os.path.join(HERE, "..", "data", "balikpapan.json")
OUT = os.path.join(HERE, "..", "data", "context.json")

def main():
    a = json.load(open(ACTIVE)); lat0, lon0 = a["origin"]; s, w, n, e = a["bbox"]
    kx, ky = 111.32 * math.cos(math.radians(lat0)), 110.57
    proj = lambda p: [round((p["lon"] - lon0) * kx, 3), round(-(p["lat"] - lat0) * ky, 3)]
    box = f"({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]})"
    print("roads ..."); r = overpass(f'[out:json][timeout:120];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential)$"]{box};out geom;')
    roads = []
    for x in r["elements"]:
        if x["type"] == "way" and len(x.get("geometry", [])) >= 2:
            hw = x["tags"]["highway"]; k = "major" if hw in ("motorway", "trunk", "primary", "secondary") else "minor"
            pts = [proj(p) for p in x["geometry"]]
            roads.append({"k": k, "p": [pts[0]] + [q for q, z in zip(pts[1:], pts) if math.dist(q, z) > 0.012]})   # drop points closer than 12 m
    ring = (s - .012, w - .012, n + .012, e + .012)          # footprints: only a ring around the active slice
    print("buildings ...")
    q = f'[out:json][timeout:120];way["building"]({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]});out geom;'
    b = overpass(q); blds = []
    for x in b["elements"]:
        g = x.get("geometry", [])
        if x["type"] == "way" and len(g) >= 4:
            pts = [proj(p) for p in g[:-1]]
            ar = abs(sum(p[0] * q2[1] - q2[0] * p[1] for p, q2 in zip(pts, pts[1:] + pts[:1]))) / 2
            if ar >= 0.00012: blds.append((ar, pts, x["tags"].get("building:levels")))
    blds.sort(key=lambda t: -t[0]); blds = blds[:9000]
    out = {"roads": roads, "buildings": [{"p": p, "lv": float(l) if l and l.replace('.', '').isdigit() else 0} for _, p, l in blds], "bbox": list(BBOX)}
    json.dump(out, open(OUT, "w"), separators=(",", ":"))
    print(f"saved {OUT}: {len(roads)} roads, {len(blds)} buildings, {os.path.getsize(OUT)/1e6:.2f} MB")

if __name__ == "__main__":
    main()
