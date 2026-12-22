// Pseudo-3D city renderer (orthographic projection on a 2D canvas, painter's algorithm).
// World axes: x -> east, y -> south, z -> up. One world unit = 1 km on the real OpenStreetMap network.
// Sizes of markers and roads are in screen pixels (scaled gently by zoom), so they stay readable at any scale.
class CityMap {
  constructor(canvas) {
    this.cv = canvas; this.g = canvas.getContext('2d');
    this.yaw = 0; this.pitch = 0.9; this.zoom = 1; this.focusZoom = 1;
    this.K = 1100; this.ye = this.yaw; this.pe = this.pitch; this.hv = [0, -1];
    this.layers = { traffic: true, search: true, hot: true, routes: true, labels: true, follow: true };
    this.disp = new Map();            // rider id -> smoothed world position
    this.sel = null; this.overlay = null; this.state = null; this.m = null; this.cam = [0, 0]; this.center = null; this.detached = false; this.followed = null;
    this.cc = document.createElement('canvas'); this.ctx = null; this.ckey = '';
    this.last = performance.now();
    this._bind();
  }
  load(m) {
    this.m = m; const b = m.bounds; this.mid = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; this.cam = [...this.mid]; this.center = [...this.mid];
    const N = m.nodes;
    this.pl = m.edges.map(([a, c], i) => [N[a], ...m.shape[i], N[c]]);                    // road polylines a -> b
    this.cum = this.pl.map(pts => { const c = [0]; for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return c; });
    this.eidx = new Map(m.edges.map(([a, c], i) => [a * N.length + c, i]));
    this.hk = m.mode === 'osm' ? 0.0105 : 0.0035;                                          // km per building level (exaggerated x3 on the real map)
    this.bld = m.buildings.slice(0, 3200).map((q, i) => {
      let cx = 0, cy = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, A = 0; const p = q.p;
      for (let j = 0; j < p.length; j++) { const [x, y] = p[j], [u, v] = p[(j + 1) % p.length]; cx += x; cy += y; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); A += x * v - u * y; }
      const h01 = ((i * 2654435761) % 1000) / 1000;                                       // stable pseudo-random tone / height
      const h = (q.lv > 0 ? q.lv * this.hk : (m.mode === 'osm' ? 0.010 + h01 * 0.016 : 0.1)) ;
      return { p, c: [cx / p.length, cy / p.length], bb: [x0, y0, x1, y1], ccw: A > 0, h, tone: h01, tall: q.lv >= 6 || h > 0.05 };
    });
    this.resize();
  }
  resetView() { this.yaw = 0; this.pitch = 0.9; this.zoom = 1; this.center = [...this.mid]; this.detached = false; }
  topDown() { this.yaw = 0; this.pitch = 1.5; this.zoom = 1; this.center = [...this.mid]; this.detached = false; }
  zoomBy(f) { this.zoom = Math.max(0.3, Math.min(10, this.zoom * f)); }
  detach() { if (!this.detached) { this.yaw = this.ye; this.pitch = this.pe; this.center = [...this.cam]; this.detached = true; } }
  refollow() { this.detached = false; }
  rotateBy(d) { this.detach(); this.yaw += d; }
  tiltBy(d) { this.pitch = Math.max(0.35, Math.min(1.5, this.pitch + d)); }
  setContext(c) {                     // dim background: roads and footprints of the whole region (never used for routing)
    const bb = pts => { let a = 1e9, b = 1e9, c2 = -1e9, d = -1e9; for (const p of pts) { a = Math.min(a, p[0]); c2 = Math.max(c2, p[0]); b = Math.min(b, p[1]); d = Math.max(d, p[1]); } return [a, b, c2, d]; };
    this.ctx = { roads: c.roads.map(r => ({ k: r.k, p: r.p, bb: bb(r.p) })), blds: c.buildings.map((q, i) => ({ p: q.p, bb: bb(q.p), h: (q.lv > 0 ? q.lv * 0.0105 : 0.008 + ((i * 2654435761) % 1000) / 1000 * 0.012) })) };
    this.ckey = '';
  }
  resize() {
    const b = this.cv.parentElement.getBoundingClientRect(), d = devicePixelRatio || 1;
    this.w = b.width; this.h = b.height;
    this.cv.width = b.width * d; this.cv.height = b.height * d;
    this.g.setTransform(d, 0, 0, d, 0, 0);
    this.cc.width = b.width * d; this.cc.height = b.height * d; this.ckey = '';
  }
  _bind() {
    let drag = null; const cv = this.cv;
    cv.addEventListener('contextmenu', e => e.preventDefault());
    cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, rot: e.button === 2 || e.shiftKey || e.ctrlKey }; cv.setPointerCapture(e.pointerId); cv.style.cursor = drag.rot ? 'move' : 'grabbing'; });
    cv.addEventListener('pointermove', e => {
      if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY;
      this.detach();
      if (drag.rot) { this.yaw += dx * 0.006; this.tiltBy(dy * 0.005); return; }
      // left drag = pan: move the camera target by the screen delta mapped back onto the ground plane
      const x1 = dx / this.S, y1 = dy / (this.S * this.sp), c = this.cyaw, s = this.syaw;
      this.center = [this.cam[0] - (x1 * c + y1 * s), this.cam[1] - (-x1 * s + y1 * c)]; this.cam = [...this.center];
    });
    const end = () => { drag = null; cv.style.cursor = 'grab'; };
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('wheel', e => { e.preventDefault(); this.zoomBy(e.deltaY < 0 ? 1.15 : 0.87); }, { passive: false });
    cv.addEventListener('dblclick', () => this.resetView()); cv.style.cursor = 'grab';
  }
  // ---- projection (camera looks at this.cam)
  P(x, y, z = 0) {
    const dx = x - this.cam[0], dy = y - this.cam[1], c = this.cyaw, s = this.syaw;
    const x1 = dx * c - dy * s, y1 = dx * s + dy * c, d = y1 * this.cp + z * this.sp;       // d: depth towards the viewer
    const f = 1 / Math.max(0.25, 1 - d * this.S / this.K);                                     // perspective: near = bigger, far = smaller
    return [this.w / 2 + x1 * this.S * f, this.h / 2 + 6 + (y1 * this.sp - z * this.cp) * this.S * f, d, f];
  }
  edgeLen(a, b) { const e = this.edgePts(a, b); let L = 0; for (let i = 1; i < e.length; i++) L += Math.hypot(e[i][0] - e[i - 1][0], e[i][1] - e[i - 1][1]); return L || 1e-6; }
  heading(r) {                              // unit vector of the rider's direction of travel along the real road shape
    if (r.next < 0) return null;
    const dp = Math.min(0.5, 0.06 / this.edgeLen(r.at, r.next)), a = this.pointOnEdge(r.at, r.next, r.p), b = this.pointOnEdge(r.at, r.next, Math.min(1, r.p + dp)), L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return L > 1e-5 ? [(b[0] - a[0]) / L, (b[1] - a[1]) / L] : null;
  }
  N(n) { const p = this.m.nodes[n]; return this.P(p[0], p[1]); }
  css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
  px(n) { return n * this.pz; }
  // ---- road geometry helpers
  edgePts(a, b) {                          // polyline of edge a->b, oriented from a to b
    const i = this.eidx.get(a * this.m.nodes.length + b); if (i === undefined) return [this.m.nodes[a], this.m.nodes[b]];
    return this.m.edges[i][0] === a ? this.pl[i] : this.pl[i].slice().reverse();
  }
  pathPts(path) {                           // world polyline of a node path, following the real road shapes
    const out = []; for (let i = 0; i + 1 < path.length; i++) { const e = this.edgePts(path[i], path[i + 1]); out.push(...(i ? e.slice(1) : e)); }
    return out.length ? out : path.map(n => this.m.nodes[n]);
  }
  pointOnEdge(a, b, p) {                    // world position and the remaining polyline when a rider is fraction p along edge a->b
    const e = this.edgePts(a, b), L = [0]; for (let i = 1; i < e.length; i++) L.push(L[i - 1] + Math.hypot(e[i][0] - e[i - 1][0], e[i][1] - e[i - 1][1]));
    const t = p * L[L.length - 1]; let i = 1; while (i < e.length - 1 && L[i] < t) i++;
    const seg = L[i] - L[i - 1] || 1, f = Math.min(1, Math.max(0, (t - L[i - 1]) / seg));
    return [e[i - 1][0] + (e[i][0] - e[i - 1][0]) * f, e[i - 1][1] + (e[i][1] - e[i - 1][1]) * f];
  }
  scr(pts) { return pts.map(q => this.P(q[0], q[1], 0.0015)); }
  poly(pts, fill, stroke, lw = 1) {
    const g = this.g; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath();
    if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
  }
  line(pts, color, lw, dash, alpha = 1) {
    const g = this.g; g.save(); g.globalAlpha = alpha; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    g.strokeStyle = color; g.lineWidth = lw; g.setLineDash(dash || []); g.lineCap = g.lineJoin = 'round'; g.stroke(); g.restore();
  }
  dot(p, color, r, ring) { const g = this.g; g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fillStyle = color; g.fill(); if (ring) { g.strokeStyle = ring; g.lineWidth = 2; g.stroke(); } }
  // ---- extruded building footprint with back-face culling and directional shading
  building(b, hue, sat, light, dim) {
    const c = this.cyaw, s = this.syaw, g = this.g, dark = this.dark, p = b.p, n = p.length, h = b.h;
    const base = p.map(q => this.P(q[0], q[1], 0)), top = p.map(q => this.P(q[0], q[1], h));
    const small = Math.abs(top[0][0] - base[0][0]) + (b.bb[2] - b.bb[0]) * this.S < 7;     // tiny on screen: roof only
    g.save(); if (dim) g.globalAlpha = 0.45;
    if (!small) for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, dx = p[j][0] - p[i][0], dy = p[j][1] - p[i][1], len = Math.hypot(dx, dy) || 1;
      let nx = dy / len, ny = -dx / len; if (!b.ccw) { nx = -nx; ny = -ny; }                  // outward normal
      if ((nx * s + ny * c) * this.cp <= 0) continue;                                         // faces away from the camera
      const k = Math.max(0, (-nx * 0.5 - ny * 0.6) / 0.78);
      this.poly([base[i], base[j], top[j], top[i]], `hsl(${hue} ${sat}% ${light * (0.62 + 0.38 * k)}%)`);
    }
    this.poly(top, `hsl(${hue} ${sat}% ${Math.min(96, light * 1.08)}%)`, dark ? 'rgba(0,0,0,.4)' : 'rgba(15,27,51,.18)', 0.6);
    g.restore();
  }
  pin(wx, wy, color, label, o = {}) {        // marker standing on the ground; o: {r, hgt, hl (yellow highlight), dim}
    const g = this.g, a = this.P(wx, wy, 0), hgt = o.hgt ?? 0.07, b = this.P(wx, wy, hgt), r = this.px(o.r ?? 6) * Math.min(1.5, Math.max(0.6, a[3]));
    g.save(); if (o.dim) g.globalAlpha = 0.4;
    if (o.hl) { g.beginPath(); g.arc(b[0], b[1], r + 9 + 2 * Math.sin(performance.now() / 220), 0, 7); g.fillStyle = 'rgba(250,204,21,.55)'; g.fill(); }
    this.line([a, b], 'rgba(0,0,0,.45)', 1.5);
    this.dot(b, color, r, o.hl ? '#facc15' : '#fff');
    if (label && (o.hl || this.layers.labels)) { g.font = '700 12.5px system-ui'; g.textAlign = 'center'; g.lineWidth = 3.5; g.strokeStyle = this.dark ? '#0a1120' : '#fff'; g.strokeText(label, b[0], b[1] - r - 5); g.fillStyle = this.css('--ink'); g.fillText(label, b[0], b[1] - r - 5); }
    g.restore();
  }
  // ---- frame
  frame(now) {
    const dt = Math.min(0.1, (now - this.last) / 1000); this.last = now;
    if (!this.m) return;
    const g = this.g; this.dark = document.documentElement.dataset.theme === 'dark';
        // camera: follow the selected order (live), otherwise show the whole map
    const so = this.state && this.sel != null ? this.state.orders.find(o => o.id === this.sel) : null;
    if (this.sel !== this.followed) { this.followed = this.sel; this.detached = false; }
    let target = this.center, fz = 1, ty = this.yaw, tp = this.pitch;
    const following = so && this.layers.follow && !this.detached;
    if (following) {
      const d = so.rider ? this.disp.get(so.rider) : null, M = this.m, rd = so.rider ? this.state.riders[so.rider - 1] : null;
      target = d ? d : (so.type === 'food' ? [M.restaurants[so.rest.id].x, M.restaurants[so.rest.id].y] : so.cust_xy); fz = 2.0; tp = 0.62;
      const h = rd && this.heading(rd);
      if (h) { const a = Math.atan2(this.hv[1], this.hv[0]), b = Math.atan2(h[1], h[0]), da = ((b - a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI, m = a + da * Math.min(1, dt * 1.6); this.hv = [Math.cos(m), Math.sin(m)]; }
      ty = -Math.PI / 2 - Math.atan2(this.hv[1], this.hv[0]);                       // rider's heading points straight up the screen
      if (d) target = [d[0] + this.hv[0] * 0.3, d[1] + this.hv[1] * 0.3];          // look ahead of the rider
    }
    const ka = 1 - Math.exp(-dt * 2.5), dy = ((ty - this.ye + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; this.ye += dy * ka; this.pe += (tp - this.pe) * ka;
    this.cyaw = Math.cos(this.ye); this.syaw = Math.sin(this.ye); this.sp = Math.sin(this.pe); this.cp = Math.cos(this.pe);
    const k = 1 - Math.exp(-dt * (following ? 7 : 4)); this.cam[0] += (target[0] - this.cam[0]) * k; this.cam[1] += (target[1] - this.cam[1]) * k; this.focusZoom += (fz - this.focusZoom) * k;
    this.fit(); this.zoomEff = this.zoom * this.focusZoom; this.S = this.Sfit * this.zoomEff;
    this.pz = Math.min(1.7, Math.max(0.85, 0.9 + 0.3 * Math.log2(this.zoomEff))); this.wz = Math.min(2, Math.max(0.8, Math.pow(this.zoomEff, 0.5)));
    g.clearRect(0, 0, this.w, this.h);
    this.drawGround(); this.drawContext(); this.drawRoads(); this.drawOverlayGround(now); this.drawRoutes(now);
    const items = [], dark = this.dark, focus = so != null;
    const T = dark ? [34, 44] : [80, 76];
    const sw = this.w + 80, sh = this.h + 80;
    for (const b of this.bld) {
      const q = this.P(b.c[0], b.c[1], 0);
      if (q[0] < -40 || q[0] > sw || q[1] < -60 || q[1] > sh + 40) continue;               // off-screen
      items.push([q[2], () => b.tall ? this.building(b, 214 + b.tone * 14, 20, T[1] + b.tone * 8, focus) : this.building(b, 30 + b.tone * 22, 16, T[0] - b.tone * 10, focus)]);
    }
    this.drawPlaces(items, so, focus);
    this.drawRiders(items, dt, so, focus);
    items.sort((a, b) => a[0] - b[0]).forEach(i => i[1]());
    if (this.pe < 1.15) {                                              // haze towards the horizon when looking low
      const fh = 90 + 260 * (1.15 - this.pe), gr = g.createLinearGradient(0, 0, 0, fh), c0 = this.css('--ctxground') || '#d9d2c3';
      gr.addColorStop(0, c0); gr.addColorStop(1, 'transparent'); g.fillStyle = gr; g.fillRect(0, 0, this.w, fh);
    }
    g.font = '11px system-ui'; g.fillStyle = this.css('--ink2'); g.textAlign = 'right'; g.fillText(this.m.attribution || '', this.w - 10, this.h - 8);
  }
  fit() {            // scale at which the whole map fits the canvas, measured with a fixed reference view (north up, 0.9 rad tilt)
    const b = this.m.bounds, pad = 0.05, sp = Math.sin(0.9), W = b[2] - b[0] + 2 * pad, H = (b[3] - b[1] + 2 * pad) * sp;
    this.Sfit = Math.min((this.w - 40) / W, (this.h - 70) / (H + 0.1));
  }
  drawGround() {              // full-bleed ground; the active service area is a slightly lighter plate with a dashed edge
    const g = this.g, b = this.m.bounds, p = 0.05, c = [[b[0] - p, b[1] - p], [b[2] + p, b[1] - p], [b[2] + p, b[3] + p], [b[0] - p, b[3] + p]].map(v => this.P(v[0], v[1]));
    g.fillStyle = this.css('--ctxground') || this.css('--ground'); g.fillRect(0, 0, this.w, this.h);
    this.poly(c, this.css('--ground'));
    g.save(); g.setLineDash([10, 8]); g.strokeStyle = this.css('--ink2'); g.lineWidth = 1.5; g.beginPath(); c.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.stroke(); g.restore();
    g.font = '700 11px system-ui'; g.fillStyle = this.css('--ink2'); g.textAlign = 'left'; g.fillText('ACTIVE SERVICE AREA', c[0][0] + 6, c[0][1] + 14);
  }
  viewBox() {                 // world-space bounding box of the visible ground (inverse perspective), clamped to 6 km around the camera
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const c = this.cyaw, s = this.syaw, S = this.S, K = this.K;
    for (const [sx, sy] of [[0, 0], [this.w, 0], [this.w, this.h], [0, this.h]]) {
      const px = sx - this.w / 2, py = sy - this.h / 2 - 6, yy = py / (S * Math.max(0.06, this.sp + py * this.cp / K)), f = 1 / Math.max(0.25, 1 - yy * this.cp * S / K), X = px / (S * f);
      const wx = this.cam[0] + X * c + yy * s, wy = this.cam[1] - X * s + yy * c;
      x0 = Math.min(x0, wx); x1 = Math.max(x1, wx); y0 = Math.min(y0, wy); y1 = Math.max(y1, wy);
    }
    const R = 6; return [Math.max(x0 - .2, this.cam[0] - R), Math.max(y0 - .2, this.cam[1] - R), Math.min(x1 + .2, this.cam[0] + R), Math.min(y1 + .2, this.cam[1] + R)];
  }
  drawContext() {             // cached off-screen layer: only re-rendered when the camera moves
    const C = this.ctx; if (!C) return;
    const key = [this.cam[0].toFixed(3), this.cam[1].toFixed(3), this.ye.toFixed(3), this.pe.toFixed(3), this.S.toFixed(1), this.w, this.h, this.dark].join();
    if (key !== this.ckey) {
      this.ckey = key; const o = this.cc.getContext('2d'), d = devicePixelRatio || 1, vb = this.viewBox();
      o.setTransform(d, 0, 0, d, 0, 0); o.clearRect(0, 0, this.w, this.h);
      const inV = q => !(q[2] < vb[0] || q[0] > vb[2] || q[3] < vb[1] || q[1] > vb[3]);
      if (this.S > 28) {          // footprints (roofs only, cheap): fade in when zoomed enough
        o.fillStyle = this.dark ? 'rgba(90,100,120,.5)' : 'rgba(170,160,145,.55)'; o.strokeStyle = this.dark ? 'rgba(0,0,0,.35)' : 'rgba(110,100,85,.25)'; o.lineWidth = .6;
        for (const bl of C.blds) { if (!inV(bl.bb)) continue; o.beginPath(); bl.p.forEach((q, i) => { const p = this.P(q[0], q[1], bl.h * (this.S > 70 ? 1 : 0)); i ? o.lineTo(p[0], p[1]) : o.moveTo(p[0], p[1]); }); o.closePath(); o.fill(); if (this.S > 70) o.stroke(); }
      }
      const road = this.dark ? 'rgba(130,150,185,.34)' : 'rgba(255,253,248,.95)', edge = this.dark ? 'rgba(0,0,0,.4)' : 'rgba(150,140,125,.55)';
      for (const [col, w, major] of [[edge, 3.6, true], [road, 2.2, true], [edge, 2.6, false], [road, 1.4, false]]) {
        if (!major && this.S < 55) continue;
        o.beginPath(); o.strokeStyle = col; o.lineWidth = w * Math.min(1.8, Math.max(.7, this.S / 120)); o.lineCap = o.lineJoin = 'round';
        for (const r of C.roads) { if ((r.k === 'major') !== major || !inV(r.bb)) continue; r.p.forEach((q, i) => { const p = this.P(q[0], q[1]); i ? o.lineTo(p[0], p[1]) : o.moveTo(p[0], p[1]); }); }
        o.stroke();
      }
    }
    this.g.drawImage(this.cc, 0, 0, this.w, this.h);
  }
  drawRoads() {
    const m = this.m, f = this.state?.factor, g = this.g, W = { arterial: 6.6, collector: 5, street: 3.4 };
    const sc = this.pl.map(pts => pts.map(q => this.P(q[0], q[1])));                     // project every road once per frame
    const vis = sc.map(p => !(p.every(q => q[0] < -20) || p.every(q => q[0] > this.w + 20) || p.every(q => q[1] < -20) || p.every(q => q[1] > this.h + 20)));
    const draw = (cls, extra, color) => {
      const path = new Path2D();
      m.kind.forEach((k, i) => { if (vis[i] && k === cls && (!extra || extra(i))) { sc[i].forEach((q, j) => j ? path.lineTo(q[0], q[1]) : path.moveTo(q[0], q[1])); } });
      g.strokeStyle = color; g.lineCap = g.lineJoin = 'round'; return path;
    };
    const edge = this.css('--roadedge'), road = this.css('--road');
    for (const cls of ['street', 'collector', 'arterial']) { const p = draw(cls, null, edge); g.lineWidth = (W[cls] + 2.2) * this.wz * .75; g.stroke(p); }
    for (const cls of ['street', 'collector', 'arterial']) { const p = draw(cls, null, road); g.lineWidth = W[cls] * this.wz * .75; g.stroke(p); }
    if (this.layers.traffic && f) for (const [lo, hi, col] of [[1.5, 2.1, '#f59e0b'], [2.1, 1e9, '#ef4444']]) {
      for (const cls of ['street', 'collector', 'arterial']) { const p = draw(cls, i => f[i] >= lo && f[i] < hi, col); g.lineWidth = Math.max(1.4, W[cls] * this.wz * .27); g.stroke(p); }
    }
  }
  drawRoutes(now) {
    if (!this.layers.routes || !this.state) return;
    const off = -(now / 40) % 16, focus = this.sel != null && this.state.orders.some(o => o.id === this.sel);
    for (const o of this.state.orders) {
      if (!o.path.length || !o.rider) continue;
      const r = this.state.riders[o.rider - 1], d = this.disp.get(r.id), selected = o.id === this.sel;
      const rest = o.path.length > 1 ? this.pathPts(o.path.slice(1)) : [];
      const pts = this.scr((d ? [d] : []).concat(rest));
      const col = r.state === 'deliver' ? '#2563eb' : '#ef4444';
      if (selected) this.line(pts, '#facc15', 12 * Math.min(1.6, this.wz), null, .6);          // yellow glow under the focused route
      this.g.lineDashOffset = off;
      this.line(pts, col, selected ? 4.5 : 2.6, [8, 8], focus && !selected ? .28 : 1); this.g.lineDashOffset = 0;
      if (selected && this.layers.search) {          // nodes explored by the last route search of the focused order
        this.g.fillStyle = 'rgba(99,102,241,.32)';
        for (const n of o.explored) { const p = this.N(n); this.g.beginPath(); this.g.arc(p[0], p[1], this.px(3), 0, 7); this.g.fill(); }
      }
    }
  }
  drawPlaces(items, so, focus) {
    const S = this.state, M = this.m;
    for (const r of M.restaurants) {
      const hl = so && so.type === 'food' && so.rest.id === r.id, n = M.nodes[r.node];
      items.push([this.P(r.x, r.y)[2] + .001, () => {
        if (Math.hypot(r.x - n[0], r.y - n[1]) > 0.004) this.line([this.P(n[0], n[1]), this.P(r.x, r.y)], 'rgba(245,158,11,.7)', 2, [3, 3]);     // stub from the road to the shop
        this.pin(r.x, r.y, '#f59e0b', hl ? r.name : null, { r: hl ? 8 : 4.5, hgt: hl ? 0.11 : 0.045, hl, dim: focus && !hl });
      }]);
    }
    if (!S) return;
    for (const o of S.orders) {
      const sel = o.id === this.sel, dim = focus && !sel, [cx, cy] = o.cust_xy;
      items.push([this.P(cx, cy)[2] + .001, () => this.pin(cx, cy, '#ef4444', sel ? `Customer #${o.id}` : '#' + o.id, { r: sel ? 8 : 5, hgt: sel ? .11 : .06, hl: sel, dim })]);
      if (o.type === 'ride') { const [x, y] = o.dest_xy; items.push([this.P(x, y)[2] + .001, () => this.pin(x, y, '#8b5cf6', sel ? `Drop-off #${o.id}` : 'drop #' + o.id, { r: sel ? 8 : 5, hgt: sel ? .11 : .06, hl: sel, dim })]); }
    }
    for (const inc of S.incidents || []) items.push([this.P(inc.x, inc.y)[2], () => this.pin(inc.x, inc.y, '#dc2626', '⚠ jam', { r: 8, hgt: .1 })]);
  }
  drawRiders(items, dt, so, focus) {
    if (!this.state) return;
    const k = 1 - Math.exp(-dt * 14);
    for (const r of this.state.riders) {
      const t = r.next >= 0 ? this.pointOnEdge(r.at, r.next, r.p) : this.m.nodes[r.at];
      let d = this.disp.get(r.id); if (!d) { d = [t[0], t[1]]; this.disp.set(r.id, d); }
      d[0] += (t[0] - d[0]) * k; d[1] += (t[1] - d[1]) * k;
      const idle = r.state === 'idle', sel = so?.rider === r.id;
      items.push([this.P(d[0], d[1])[2] + .002, () => {
        const g = this.g, base = this.P(d[0], d[1]), top = this.P(d[0], d[1], .012), rad = this.px(idle ? 4.2 : 6.5) * Math.min(1.5, Math.max(0.6, base[3])), cy = top[1] - rad * .4;
        g.save(); if (focus && !sel) g.globalAlpha = .4;
        g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.ellipse(base[0], base[1] + 1, rad, rad * .5, 0, 0, 7); g.fill();
        if (sel) { g.beginPath(); g.arc(top[0], cy, rad + 10 + 2.5 * Math.sin(performance.now() / 200), 0, 7); g.fillStyle = 'rgba(250,204,21,.6)'; g.fill(); }
        g.beginPath();
        if (r.veh === 'car') g.roundRect(top[0] - rad * 1.15, cy - rad * .8, rad * 2.3, rad * 1.6, 3); else g.arc(top[0], cy, rad, 0, 7);   // cars: rounded rectangles, bikes: circles
        g.fillStyle = idle ? (r.duty ? '#10b981' : '#9ca3af') : r.state === 'deliver' ? '#2563eb' : '#f97316'; g.fill();
        g.strokeStyle = sel ? '#facc15' : '#fff'; g.lineWidth = sel ? 3 : idle ? 1 : 2; g.stroke();
        if (sel || (!idle && this.layers.labels)) { g.font = '700 12px system-ui'; g.textAlign = 'center'; g.lineWidth = 3.5; g.strokeStyle = this.dark ? '#0a1120' : '#fff'; g.strokeText('R' + r.id, top[0], cy - rad - 6); g.fillStyle = this.css('--ink'); g.fillText('R' + r.id, top[0], cy - rad - 6); }
        g.restore();
      }]);
    }
  }
  drawOverlayGround(now) {
    const g = this.g, HOT = this.m.mode === 'osm' ? 0.6 : 1.1;
    if (this.layers.hot && this.state) for (const h of this.state.hotspots) {
      const c = this.P(h[0], h[1]), rad = this.S * HOT, gr = g.createRadialGradient(c[0], c[1], 0, c[0], c[1], rad);
      gr.addColorStop(0, 'rgba(245,158,11,.34)'); gr.addColorStop(1, 'rgba(245,158,11,0)');
      g.fillStyle = gr; g.beginPath(); g.ellipse(c[0], c[1], rad, rad * this.sp, 0, 0, 7); g.fill();
    }
    const ov = this.overlay; if (!ov) return;
    const W = p => this.P(p[0], p[1]), dot = (p, col, r) => this.dot(p, col, r), R = n => this.px(n);
    const prog = Math.min(1, (now - ov.t0) / 1400), route = ids => this.scr(this.pathPts(ids));
    if (ov.kind === 'routers') {
      const r = ov.results[ov.show]; if (!r) return;
      const n = Math.floor(r.visited.length * prog);
      for (let i = 0; i < n; i++) dot(this.N(r.visited[i]), 'rgba(99,102,241,.45)', R(3.2));
      this.line(route(r.path), ov.colors[ov.show], 5.5);
      for (const [nd, col] of [[ov.src, '#16a34a'], [ov.dst, '#dc2626']]) dot(this.N(nd), col, R(8));
    } else if (ov.kind === 'assignment') {
      const draw = (ans, col, dash) => ans.forEach((j, i) => this.line([this.N(ov.orders[i]), this.N(ov.riders[j])], col, 3, dash));
      draw(ov.greedy, 'rgba(239,68,68,.8)', [6, 6]); draw(ov.hungarian, '#16a34a');
      ov.orders.forEach(o => dot(this.N(o), '#f59e0b', R(8))); ov.riders.forEach(r => dot(this.N(r), '#2563eb', R(5.5)));
    } else if (ov.kind === 'kmeans') {
      const pal = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899'];
      ov.points.forEach((p, i) => dot(W(p), pal[ov.assign[i] % 6], R(4)));
      ov.centers.forEach((c, i) => { const p = W(c); dot(p, '#fff', R(11)); dot(p, pal[i % 6], R(8)); });
    } else if (ov.kind === 'tsp') {
      const t = ov.tours[ov.show]; if (!t) return;
      this.line(route(t.poly), '#6366f1', 5.5);
      ov.stops.forEach((s, i) => { const p = this.N(s); dot(p, '#fff', R(10)); dot(p, i ? '#f59e0b' : '#16a34a', R(7.5)); });
    } else if (ov.kind === 'mc') {
      this.line(route(ov.path), '#6366f1', 5.5);
      dot(this.N(ov.path[0]), '#16a34a', R(8)); dot(this.N(ov.path.at(-1)), '#dc2626', R(8));
    }
  }
}
