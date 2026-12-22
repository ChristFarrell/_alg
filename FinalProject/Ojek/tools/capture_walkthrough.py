"""Capture the screenshots and the short screen recording used by docs/Walkthrough.md.

    python3 app.py &                      # the app must be running on 127.0.0.1:5000
    python3 tools/capture_walkthrough.py  # needs google-chrome, `pip install websocket-client`, ffmpeg (for the video)
"""
import base64, json, os, subprocess, sys, time, urllib.request
import websocket

URL = "http://127.0.0.1:5000/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "img")
os.makedirs(OUT, exist_ok=True)
chrome = subprocess.Popen(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=9444", "--window-size=1700,950", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def connect():
    for _ in range(60):
        try:
            tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9444/json"))
            return websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"])
        except Exception:
            time.sleep(.5)
    raise SystemExit("chrome did not start")


ws, n = connect(), 0


def call(method, **p):
    global n
    n += 1
    ws.send(json.dumps({"id": n, "method": method, "params": p}))
    while True:
        r = json.loads(ws.recv())
        if r.get("id") == n:
            return r.get("result", {})


def js(code):
    return call("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True).get("result", {}).get("value")


def shot(name, fmt="png"):
    d = call("Page.captureScreenshot", format=fmt, quality=70) if fmt == "jpeg" else call("Page.captureScreenshot", format=fmt)
    open(os.path.join(OUT, name), "wb").write(base64.b64decode(d["data"]))


def wait(s):
    time.sleep(s)


def post(path, body):
    urllib.request.urlopen(urllib.request.Request(URL.rstrip("/") + path, json.dumps(body).encode(), {"Content-Type": "application/json"}))


try:
    call("Page.enable"); call("Runtime.enable")
    call("Emulation.setDeviceMetricsOverride", width=1700, height=950, deviceScaleFactor=1, mobile=False)
    post("/api/clear", {}); post("/api/settings", {"running": True, "speed": 1})
    for _ in range(8): post("/api/orders", {"type": "food"})
    for _ in range(4): post("/api/orders", {"type": "ride"})
    call("Page.navigate", url=URL); wait(9)
    shot("01-overview.png")
    # ---- focus mode (pause so the order does not finish while we frame it)
    js("""(async()=>{const c=[...document.querySelectorAll('.o')].find(x=>/Delivering|Trip/.test(x.textContent))||document.querySelector('.o');c.dispatchEvent(new MouseEvent('click',{bubbles:true}));})()""")
    wait(5); shot("02-focus-order.png")
    # ---- recording: follow camera while the rider moves
    frames = os.path.join(OUT, "_frames"); os.makedirs(frames, exist_ok=True)
    t0 = time.time(); i = 0
    while time.time() - t0 < 9 and i < 60:
        d = call("Page.captureScreenshot", format="jpeg", quality=60, clip={"x": 420, "y": 0, "width": 1280, "height": 950, "scale": 0.7})
        open(os.path.join(frames, f"f{i:03d}.jpg"), "wb").write(base64.b64decode(d["data"])); i += 1; time.sleep(.05)
    js("document.querySelector('.o.sel')?.dispatchEvent(new MouseEvent('click',{bubbles:true}))")      # leave focus
    wait(3); shot("03-after-focus.png")
    # ---- labs
    js("document.querySelector('[data-tab=\"lab\"]').click()"); wait(1)
    for lab, name, extra in [("routers", "04-lab-routers-astar.png", None), ("routers", "05-lab-routers-dijkstra.png", "dijkstra"),
                              ("assignment", "06-lab-assignment.png", None), ("kmeans", "07-lab-kmeans.png", None),
                              ("tsp", "08-lab-tsp.png", None), ("mc", "09-lab-montecarlo.png", None)]:
        if extra:                                     # same run as the previous shot, only switch the displayed algorithm
            js(f"document.querySelector('[data-show=\"{extra}\"]')?.click()"); wait(2.2)
        else:
            js(f"document.querySelector('[data-lab=\"{lab}\"]').click()"); wait(3.2)
        js(f"document.querySelector('[data-lab=\"{lab}\"]').closest('.lab').scrollIntoView({{block:'start'}})"); wait(.6)
        shot(name)
    js("document.querySelector('[data-lab=\"clear\"]')?.click()")
    js("document.querySelector('[data-tab=\"bench\"]').click()"); wait(1)
    js("document.querySelector('[data-bench=\"routers\"]')?.click()"); wait(5); shot("10-benchmark.png")
    js("document.querySelector('[data-sc=\"shortage\"]')?.click()"); wait(1.5)
    post("/api/orders", {"type": "ride"}); wait(1)
    js("document.querySelector('[data-tab=\"riders\"]')?.click()"); wait(2); shot("11-shortage-riders.png")
    js("document.querySelector('[data-sc=\"reset\"]')?.click()")
finally:
    chrome.terminate()
    post("/api/clear", {})

ff = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "8", "-i", os.path.join(OUT, "_frames", "f%03d.jpg")]
subprocess.run(ff + ["-vf", "scale=960:-2", "-pix_fmt", "yuv420p", os.path.join(OUT, "follow-camera.mp4")], check=False)
subprocess.run(ff + ["-vf", "fps=8,scale=720:-1:flags=lanczos", os.path.join(OUT, "follow-camera.gif")], check=False)
subprocess.run(["rm", "-rf", os.path.join(OUT, "_frames")])
print("saved to", os.path.abspath(OUT))
