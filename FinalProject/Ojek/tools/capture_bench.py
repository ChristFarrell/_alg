"""Screenshots of the three Benchmark cards (routers, dispatch, tsp) for docs/Walkthrough.md. App must run on port 5000."""
import base64, json, os, subprocess, time, urllib.request
import websocket

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "img")
p = subprocess.Popen(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=9777", "--window-size=1700,950", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9777/json")); break
        except Exception: time.sleep(.5)
    ws = websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]); n = 0
    def call(m, **k):
        global n; n += 1; ws.send(json.dumps({"id": n, "method": m, "params": k}))
        while True:
            r = json.loads(ws.recv())
            if r.get("id") == n: return r.get("result", {})
    js = lambda c: call("Runtime.evaluate", expression=c, awaitPromise=True, returnByValue=True).get("result", {}).get("value")
    call("Page.enable"); call("Emulation.setDeviceMetricsOverride", width=1700, height=950, deviceScaleFactor=1, mobile=False)
    call("Page.navigate", url="http://127.0.0.1:5000/"); time.sleep(8)
    js("document.querySelector('[data-tab=\"bench\"]').click()"); time.sleep(1)
    for b in ("routers", "dispatch", "tsp"):
        js(f"document.querySelector('[data-bench=\"{b}\"]').click()"); time.sleep(9 if b != "tsp" else 6)
        js(f"document.querySelector('[data-bench=\"{b}\"]').closest('.lab').scrollIntoView({{block:'start'}})"); time.sleep(.8)
        d = call("Page.captureScreenshot", format="png", clip={"x": 1180, "y": 70, "width": 520, "height": 870, "scale": 1})
        open(os.path.join(OUT, f"bench-{b}.png"), "wb").write(base64.b64decode(d["data"]))
        print(b, js("document.querySelector('[data-bench=\"%s\"]').closest('.lab').innerText.slice(0,700)" % b).replace("\n", " | "))
finally:
    p.terminate()
