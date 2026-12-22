"""Record the explanation videos of docs/Walkthrough.md (headless Chrome + ffmpeg, captions burned into the page).

    python3 app.py &                             # app on 127.0.0.1:5000
    python3 tools/record_videos.py [name ...]    # names: follow routers dispatch blocked rain shortage closure (default: all)

Needs google-chrome, `pip install websocket-client`, ffmpeg. Output: docs/img/<name>.mp4 and docs/img/answers.json.
"""
import base64, json, os, subprocess, sys, time, urllib.request
import websocket

URL = "http://127.0.0.1:5000"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "img")
os.makedirs(OUT, exist_ok=True)
chrome = subprocess.Popen(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=9555", "--window-size=1700,950", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def connect():
    for _ in range(60):
        try:
            tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9555/json"))
            return websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"])
        except Exception:
            time.sleep(.5)
    raise SystemExit("chrome did not start")


ws, _n = connect(), 0


def call(method, **p):
    global _n
    _n += 1
    ws.send(json.dumps({"id": _n, "method": method, "params": p}))
    while True:
        r = json.loads(ws.recv())
        if r.get("id") == _n:
            return r.get("result", {})


def js(code):
    return call("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True).get("result", {}).get("value")


def post(path, body=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(URL + path, json.dumps(body or {}).encode(), {"Content-Type": "application/json"})))


def get(path):
    return json.load(urllib.request.urlopen(URL + path))


CAP_JS = """window.__cap=(a,b)=>{let d=document.getElementById('vcap');if(!d){d=document.createElement('div');d.id='vcap';
d.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:99999;background:rgba(17,17,17,.94);color:#fff;padding:12px 26px 14px;font:600 21px system-ui;border-top:4px solid #facc15;min-height:84px';document.body.appendChild(d);}
d.innerHTML='<div style="color:#facc15;font-size:23px;font-weight:800">'+a+'</div><div style="font-weight:500;font-size:19px;margin-top:3px;line-height:1.3">'+(b||'')+'</div>';};"""


def cap(title, text=""):
    js(f"window.__cap({json.dumps(title)},{json.dumps(text)})")


def fresh(speed=1, rate=0.0, warm=0):
    post("/api/scenario", {"name": "reset"}); post("/api/reset")             # new fleet, clock back to 08:00
    post("/api/settings", {"running": True, "speed": 8 if warm else speed, "auto_rate": rate, "policy": "hungarian", "router": "astar", "rules": ["shift", "vehicle", "range"], "sla_aware": True})
    if warm:                                    # let normal traffic finish some orders first, so "before" KPIs exist
        time.sleep(warm); post("/api/settings", {"speed": speed})
    call("Page.navigate", url=URL); time.sleep(7)
    js(CAP_JS)


class Video:
    """Frames are grabbed as fast as the browser allows (about 3 per second). Time-lapse videos therefore set the
    simulation speed from the measured capture rate so that the video shows exactly `target` simulated min per second."""
    def __init__(self, name):
        self.name, self.dir, self.i, self.t0, self.rate = name, os.path.join(OUT, "_f_" + name), 0, time.time(), 3.0
        os.makedirs(self.dir, exist_ok=True)

    def frame(self):
        d = call("Page.captureScreenshot", format="jpeg", quality=62, clip={"x": 0, "y": 0, "width": 1700, "height": 950, "scale": 0.65})
        open(os.path.join(self.dir, f"f{self.i:04d}.jpg"), "wb").write(base64.b64decode(d["data"])); self.i += 1

    def frames(self, n, each=None):
        for k in range(n):
            self.frame()
            if each and k % 4 == 3: each()

    def hold(self, seconds):                      # real-time hold (used by event driven videos)
        end = time.time() + seconds
        while time.time() < end: self.frame()

    def calibrate(self, target=2.0, fps=10):
        """Measure frames/s, then set the app speed so that one frame = target/fps simulated minutes."""
        t = time.time(); [self.frame() for _ in range(6)]; self.rate = 6 / (time.time() - t); self.fps = fps
        speed = max(0.25, min(8.0, target / fps * self.rate)); post("/api/settings", {"speed": speed}); return speed

    def save(self, fps=None):
        fps = fps or getattr(self, "fps", None) or max(2.0, min(15.0, self.i / max(1, time.time() - self.t0)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{fps:.2f}", "-i", os.path.join(self.dir, "f%04d.jpg"), "-vf", "scale=1104:616", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, self.name + ".mp4")])
        subprocess.run(["rm", "-rf", self.dir])
        print(f"{self.name}: {self.i} frames at {fps:.1f} fps = {self.i / fps:.1f}s video ({time.time() - self.t0:.0f}s to record)")


answers = json.load(open(os.path.join(OUT, "answers.json"))) if os.path.exists(os.path.join(OUT, "answers.json")) else {}
SCROLL = "document.querySelector('[data-lab=\"%s\"]').closest('.lab').scrollIntoView({block:'start'})"
FOLLOW_JS = """(()=>{const T=%s,N=['Order created','Restaurant cooking','Rider search','Rider to restaurant','Delivering','Completed'];window.__done=false;
setInterval(()=>{const o=S.orders.find(x=>x.id===window.__oid);if(!o){window.__done=true;return;}
const l=o.log[o.log.length-1];__cap('Step '+(o.step+1)+'/6: '+N[Math.min(5,o.step)],T[Math.min(5,o.step)]+"<br><span style='color:#aaa;font-size:16px'>Order #"+o.id+' · '+(o.rider?'rider R'+o.rider:'no rider yet')+' · '+(Array.isArray(l)?l[l.length-1]:l)+'</span>');},150);})()"""
STEPS = ["The order is created: a real restaurant, and a customer spot beside a road.",
         "The restaurant is cooking (8-15 min). We wait: sending a rider now would only make them stand at the counter.",
         "5 min before the food is ready the Hungarian algorithm picks the cheapest feasible rider; A* draws the route.",
         "The rider drives to the restaurant along the A* route (dashed line).",
         "Food picked up. The rider now drives to the customer (blue route).", "Completed."]


def v_follow():
    fresh(speed=1, rate=0.0); v = Video("follow-order")
    cap("1. Press + Food", "A new order is created and the map follows it (yellow = the order in focus).")
    sp = v.calibrate(); js("document.getElementById('nf').click()"); time.sleep(1); v.frames(4)
    js("window.__oid=sel"); js(FOLLOW_JS % json.dumps(STEPS)); k = 0
    while k < 400 and not js("window.__done"):
        v.frames(4); k += 4
    cap("6/6: Completed", "The order is delivered. The rider stays at the customer's intersection (no teleporting) and is free again; the KPIs update.")
    v.frames(25); v.save(); answers["follow"] = {"frames": v.i, "app_speed_used": round(sp, 2), "video_speed": "2 simulated min per second"}


def lab_card(lab):
    js("document.querySelector('[data-tab=\"lab\"]').click()"); time.sleep(.4); js(SCROLL % lab)


def table(lab):
    return js("""[...document.querySelector('[data-lab="%s"]').closest('.lab').querySelectorAll('table.res tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent.trim()))""" % lab)


def v_routers():
    fresh(speed=1, rate=0.1); v = Video("q2-routers-5-runs"); lab_card("routers")
    cap("Question 2: run the route finder 5 times", "Which algorithm explores the fewest intersections?")
    v.hold(2.5); wins = {"astar": 0, "bidirectional": 0, "dijkstra": 0}; equal = True; runs = []
    for i in range(1, 6):
        js("document.querySelector('[data-lab=\"routers\"]').click()"); v.hold(2.8); rows = table("routers")
        ex = {r[0]: int(r[2].split()[0].replace(",", "")) for r in rows}; cost = {r[0]: r[1] for r in rows}
        w = min(ex, key=ex.get); wins[w] += 1; equal &= len(set(cost.values())) == 1; runs.append(ex)
        cap(f"Run {i}/5: winner = {w}", f"intersections explored: A* {ex['astar']:,} · bidirectional {ex['bidirectional']:,} · Dijkstra {ex['dijkstra']:,} · all three return cost {cost['astar']}")
        v.hold(2)
    cap("Answer", f"Wins: A* {wins['astar']} · bidirectional {wins['bidirectional']} · Dijkstra {wins['dijkstra']}. Dijkstra never wins: it searches in every direction. The cost is always identical, so all three are optimal; only the effort differs.")
    v.hold(6); v.save(); answers["q2"] = {"wins": wins, "runs": runs, "costs_always_equal": equal}


def v_dispatch():
    fresh(speed=1, rate=0.1); v = Video("q3-dispatch-10-runs"); lab_card("assignment")
    cap("Question 3: run the dispatch lab 10 times", "How often is the saving 0.00, and when is it large?")
    v.hold(2.5); sav = []
    for i in range(1, 11):
        js("document.querySelector('[data-lab=\"assignment\"]').click()"); v.hold(1.4); rows = table("assignment")
        g, h = float(rows[0][1]), float(rows[1][1]); s_ = 100 * (g - h) / g if g else 0; sav.append(round(s_, 1))
        cap(f"Run {i}/10: greedy {g:.2f} vs Hungarian {h:.2f}", f"saving {s_:.1f}%" + ("  (no competition: both pick the same riders)" if abs(g - h) < 1e-9 else "  (orders competed for the same rider: greedy lost)"))
        v.hold(1.3)
    z = sum(1 for x in sav if x == 0)
    cap("Answer", f"Saving 0.00 in {z} of 10 runs; savings: {', '.join(f'{x:.0f}%' for x in sav)} (largest {max(sav):.0f}%). Greedy is already optimal when every order has a different nearest rider. Hungarian wins when orders compete for one rider, and is never worse.")
    v.hold(7); v.save(); answers["q3"] = {"savings_pct": sav, "zero_runs": z, "max_pct": max(sav)}


def v_blocked():
    fresh(speed=1, rate=0.0); v = Video("q4-shortage-blocked")
    cap("Question 4: Shortage + many orders", "What does a blocked order tell us?"); v.hold(2.5)
    js("document.querySelector('[data-sc=\"shortage\"]').click()")
    cap("Step 1: press Shortage", "40% of the riders become sick: they turn grey (off duty) and cannot take orders."); v.hold(3.5)
    cap("Step 2: create 30 ride orders", "Some are groups of 3+ people and need a car (only about 20% of riders drive one).")
    for _ in range(30): post("/api/orders", {"type": "ride"})
    found, t0 = None, time.time()
    while time.time() - t0 < 14 and not found:
        v.frame(); found = js("""(()=>{const o=S.orders.find(x=>x.blocked&&x.blocked.core&&x.blocked.core.length);return o?{id:o.id,b:o.blocked}:null})()""")
    if found:
        js("sel=%d; poll()" % found["id"]); time.sleep(.5); js("document.querySelector('.o[data-id=\"%d\"]').scrollIntoView({block:'center'})" % found["id"]); b = found["b"]
        cap(f"Order #{found['id']} is BLOCKED (a group ride that needs a car)", f"{b['text']}.<br><span style='font-size:17px;color:#bbb'>Relaxing ONE rule frees: " + ", ".join(f"{k} = {n} riders" for k, n in b["relax"].items()) + f" · riders failing shift: {b['by_rule'].get('shift', 0)}, vehicle: {b['by_rule'].get('vehicle', 0)}, range: {b['by_rule'].get('range', 0)}</span>")
        v.hold(8); answers["q4"] = {"order": found["id"], **b}
    v.hold(1.5); v.save(); post("/api/scenario", {"name": "reset"})


METRICS_JS = """(B=>{const f=S.factor,m=f.reduce((a,b)=>a+b,0)/f.length,slow=100*f.filter(x=>x>1.5).length/f.length,
e=S.orders.filter(o=>o.eta&&o.start>=B.t0).map(o=>o.eta.mean),wait=S.orders.filter(o=>!o.rider&&(o.type==='ride'||o.cook_left<=5)).length;
return {fac:m,slow:slow,duty:S.stats.on_duty,wait:wait,eta:e.length?e.reduce((a,b)=>a+b,0)/e.length:null,t:S.t,since:S.scenario?Math.round(S.scenario.since):0}})"""
LIVE_JS = """(()=>{const T=%s,H=%s,B=%s,M=%s;setInterval(()=>{const c=M(B);const r=(a,b,d=1)=>(a==null?'-':a.toFixed(d))+' &rarr; '+(b==null?'-':b.toFixed(d));
__cap(H+': active for '+c.since+' simulated min',T+"<br><span style='color:#facc15;font-size:18px'>average road cost factor "+r(B.fac,c.fac,2)+' · slow roads '+r(B.slow,c.slow,0)+'%% · riders on duty '+r(B.duty,c.duty,0)+' · orders waiting for a rider '+r(B.wait,c.wait,0)+' · ETA of new orders '+r(B.eta,c.eta)+' min</span>');},200);})()"""


def scenario(name, title, text, key):
    fresh(speed=1, rate=0.35, warm=38); v = Video(key); sp = v.calibrate()
    cap(f"{title}: normal conditions first", "Time-lapse at 2x: 2 simulated minutes per second. Watch the traffic colours on the roads and the KPI tiles.")
    v.frames(30)
    base = js("(%s)({t0:0})" % METRICS_JS); base["t0"] = base["t"]
    js("document.querySelector('[data-sc=\"%s\"]').click()" % name); js(LIVE_JS % (json.dumps(text), json.dumps(title), json.dumps(base), METRICS_JS))
    v.frames(110)
    last = js("(%s)(%s)" % (METRICS_JS, json.dumps(base)))
    v.save(); answers[name] = {"before": base, "after": last, "app_speed_used": round(sp, 2)}; post("/api/scenario", {"name": "reset"})


JOBS = {"follow": v_follow, "routers": v_routers, "dispatch": v_dispatch, "blocked": v_blocked,
        "rain": lambda: scenario("rain", "Heavy rain", "Every road becomes 35% slower (weather factor 1.35) and customers order 1.6x more often. Roads turn amber and red; trips take longer.", "scenario-rain"),
        "shortage": lambda: scenario("shortage", "Rider shortage", "40% of the riders fall sick (grey dots, off duty). Fewer riders: longer pickups and orders that wait for a free rider.", "scenario-shortage"),
        "closure": lambda: scenario("closure", "Road closure", "A jam at the city centre multiplies road cost by 40 for 60 min (red marker). A* re-routes around it, so detours get longer.", "scenario-closure")}
try:
    for name in (sys.argv[1:] or JOBS):
        call("Page.enable"); call("Runtime.enable")
        call("Emulation.setDeviceMetricsOverride", width=1700, height=950, deviceScaleFactor=1, mobile=False)
        JOBS[name]()
        json.dump(answers, open(os.path.join(OUT, "answers.json"), "w"), indent=1)
finally:
    chrome.terminate(); post("/api/scenario", {"name": "reset"}); post("/api/clear")
