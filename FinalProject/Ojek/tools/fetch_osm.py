"""Download a slice of Balikpapan from OpenStreetMap (Overpass API) and build the graph file used by the app.

    python tools/fetch_osm.py                # default bbox (city centre: Balikpapan Kota + Selatan core)
    python tools/fetch_osm.py S W N E        # custom bbox in degrees

Output: data/balikpapan.json  (nodes, edges with road shapes, restaurants, buildings). Re-run only to refresh;
the app reads the cached file and works offline. Data (c) OpenStreetMap contributors, ODbL.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

MIRRORS = ["https://lz4.overpass-api.de/api/interpreter", "https://z.overpass-api.de/api/interpreter",
           "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
BBOX = (-1.2900, 116.8120, -1.2500, 116.8560)       # S, W, N, E : about 4.4 km x 4.9 km
ROADS = "motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "balikpapan.json")


def overpass(query: str) -> dict:
    last = None
    for attempt in range(6):
        for url in MIRRORS:
            try:
                req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": query}).encode(),
                                             headers={"User-Agent": "ojek-algorithm-demo/1.0", "Accept": "*/*"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    body = r.read()
                return json.loads(body)
            except Exception as e:                      # busy server (502/504), timeouts, bad JSON: try the next mirror
                last = e
                print("  retry:", url.split("/")[2], type(e).__name__, str(e)[:60])
        time.sleep(4 * (attempt + 1))
    raise SystemExit(f"Overpass unreachable: {last}")


def main() -> None:
    s, w, n, e = (float(x) for x in sys.argv[1:5]) if len(sys.argv) >= 5 else BBOX
    box = f"({s},{w},{n},{e})"
    print("roads ..."); roads = overpass(f'[out:json][timeout:80];way["highway"~"^({ROADS})$"]{box};(._;>;);out body;')
    print("restaurants ..."); pois = overpass(f'[out:json][timeout:60];nwr["amenity"~"^(restaurant|fast_food|cafe|food_court|bar|ice_cream)$"]{box};out center tags;')
    print("buildings ..."); blds = overpass(f'[out:json][timeout:80];way["building"]{box};(._;>;);out body;')

    lat0, lon0 = (s + n) / 2, (w + e) / 2
    kx, ky = 111.32 * math.cos(math.radians(lat0)), 110.57          # km per degree
    proj = lambda lat, lon: ((lon - lon0) * kx, -(lat - lat0) * ky)   # x east, y SOUTH (matches the canvas)

    nodes = {x["id"]: proj(x["lat"], x["lon"]) for x in roads["elements"] if x["type"] == "node"}
    ways = [x for x in roads["elements"] if x["type"] == "way" and len(x.get("nodes", [])) >= 2]
    use = {}
    for wy in ways:
        for nid in wy["nodes"]:
            use[nid] = use.get(nid, 0) + 1
    # graph vertices = intersections (node used by >= 2 ways or twice in a way) and way endpoints
    keep = {nid for wy in ways for nid in (wy["nodes"][0], wy["nodes"][-1])} | {nid for nid, c in use.items() if c >= 2}

    vid, V, E = {}, [], {}
    def vertex(nid):
        if nid not in vid:
            vid[nid] = len(V)
            V.append([round(nodes[nid][0], 4), round(nodes[nid][1], 4)])
        return vid[nid]
    for wy in ways:
        hw = wy["tags"]["highway"].replace("_link", "")
        name = wy["tags"].get("name", "")
        run = [wy["nodes"][0]]
        for nid in wy["nodes"][1:]:
            run.append(nid)
            if nid in keep:
                a, b = vertex(run[0]), vertex(run[-1])
                if a != b:
                    pts = [nodes[x] for x in run]
                    length = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
                    key = (min(a, b), max(a, b))
                    shape = [[round(x, 4), round(y, 4)] for x, y in (pts if a < b else pts[::-1])][1:-1]   # shape stored from low id to high id
                    if key not in E or length < E[key]["len"]:
                        E[key] = {"a": key[0], "b": key[1], "len": length, "hw": hw, "name": name, "shape": shape}
                run = [nid]
    # keep only the largest connected component so every order is reachable
    adj = {i: [] for i in range(len(V))}
    for (a, b) in E:
        adj[a].append(b); adj[b].append(a)
    seen, best = set(), []
    for s0 in adj:
        if s0 in seen: continue
        comp, st = [], [s0]; seen.add(s0)
        while st:
            u = st.pop(); comp.append(u)
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        if len(comp) > len(best): best = comp
    ren = {old: i for i, old in enumerate(sorted(best))}
    nodes_out = [V[o] for o in sorted(best)]
    edges_out = [{"a": ren[k[0]], "b": ren[k[1]], "len": round(v["len"], 4), "hw": v["hw"], "name": v["name"], "shape": v["shape"]}
                 for k, v in E.items() if k[0] in ren and k[1] in ren]

    rest = []
    for x in pois["elements"]:
        ll = (x["lat"], x["lon"]) if x["type"] == "node" else ((x["center"]["lat"], x["center"]["lon"]) if "center" in x else None)
        if ll:                                                    # nodes, and the centre of building/area POIs
            px, py = proj(*ll)
            rest.append({"name": x.get("tags", {}).get("name", ""), "x": round(px, 4), "y": round(py, 4), "amenity": x.get("tags", {}).get("amenity", "")})
    bn = {x["id"]: proj(x["lat"], x["lon"]) for x in blds["elements"] if x["type"] == "node"}
    buildings = []
    for wy in blds["elements"]:
        if wy["type"] == "way" and len(wy.get("nodes", [])) >= 4 and wy["nodes"][0] == wy["nodes"][-1]:
            pts = [bn[i] for i in wy["nodes"][:-1] if i in bn]
            if len(pts) < 3: continue
            area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2
            if area < 0.00003: continue                                   # < 30 m^2: sheds, ignore
            lv = wy["tags"].get("building:levels")
            try: lv = float(lv)
            except (TypeError, ValueError): lv = 0
            buildings.append({"p": [[round(x, 4), round(y, 4)] for x, y in pts], "lv": lv, "area": area})
    buildings.sort(key=lambda b: -b["area"])
    buildings = buildings[:5000]
    for b in buildings: b.pop("area")

    out = {"bbox": [s, w, n, e], "origin": [lat0, lon0], "nodes": nodes_out, "edges": edges_out, "restaurants": rest, "buildings": buildings,
           "attribution": "(c) OpenStreetMap contributors, ODbL"}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    xs = [p[0] for p in nodes_out]; ys = [p[1] for p in nodes_out]
    print(f"saved {OUT}: {len(nodes_out)} nodes, {len(edges_out)} edges, {len(rest)} restaurants, {len(buildings)} buildings, "
          f"extent {max(xs)-min(xs):.1f} x {max(ys)-min(ys):.1f} km, {os.path.getsize(OUT)/1e6:.2f} MB")


if __name__ == "__main__":
    main()
