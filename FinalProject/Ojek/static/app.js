// Dashboard controller: polls the Flask API, renders panels, drives the 3D map and algorithm labs.
const $ = id => document.getElementById(id);
const api = (url, body) => fetch(url, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());
const map = new CityMap($('cv'));
let M = null, S = null, tab = 'flow', sel = null, labHtml = {}, lastHtml = {};
const fmtT = m => String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(Math.floor(m % 60)).padStart(2, '0');
const f1 = x => x == null ? '-' : x.toFixed(1), rp = n => 'Rp ' + Number(n).toLocaleString('en-US');
const put = (id, html) => { if (lastHtml[id] !== html) { lastHtml[id] = html; $(id).innerHTML = html; } };   // touch DOM only on change
const km = u => (u * M.km_per_unit).toFixed(2) + ' km';


// ---------------------------------------------------------------- syntax highlighting (Python-flavoured, GitHub dark colours)
const KW = new Set('def return if elif else for while in not and or import from class break continue lambda pass assert is yield with as try except raise global'.split(' '));
const LIT = new Set(['None', 'True', 'False']);
const BUILTIN = new Set('range len min max sum sorted enumerate zip abs print list dict set tuple int float str any all map filter reversed'.split(' '));
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
function highlight(code) {
  const re = /(#[^\n]*)|("""[\s\S]*?"""|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(\b\d+(?:\.\d+)?(?:e-?\d+)?\b)|(@\w+)|([A-Za-z_]\w*)(\s*\()?/g;
  let out = '', last = 0, m;
  while ((m = re.exec(code))) {
    out += esc(code.slice(last, m.index)); last = re.lastIndex;
    if (m[1]) out += `<span class="t-c">${esc(m[1])}</span>`;
    else if (m[2]) out += `<span class="t-s">${esc(m[2])}</span>`;
    else if (m[3]) out += `<span class="t-n">${m[3]}</span>`;
    else if (m[4]) out += `<span class="t-d">${m[4]}</span>`;
    else {
      const w = m[5], call = m[6] || '';
      const cls = KW.has(w) ? 't-k' : LIT.has(w) ? 't-n' : BUILTIN.has(w) && call ? 't-b' : call ? 't-f' : '';
      out += (cls ? `<span class="${cls}">${w}</span>` : w) + esc(call);
    }
  }
  return out + esc(code.slice(last));
}
const codeBlock = (code, lang = 'python', file = '') => `<div class="code"><div class="bar2"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i><span>${file || lang}</span></div><pre><code style="all:unset">${lang === 'text' ? esc(code) : highlight(code.replace(/\s+$/, ''))}</code></pre></div>`;
let SRC = {}, openIds = new Set(['overview']);

// ---------------------------------------------------------------- polling & layout
async function init() {
  M = await api('/api/map'); map.load(M); api('/api/context').then(c => map.setContext(c)).catch(() => {}); api('/api/sources').then(x => { SRC = x; lastHtml.panel = null; });
  document.documentElement.dataset.theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  await poll(); setInterval(poll, 140);
  requestAnimationFrame(function loop(t) { map.frame(t); requestAnimationFrame(loop); });
}
async function poll() {
  try { S = await api('/api/state'); } catch { return; }
  map.state = S; map.sel = sel; $('clock').textContent = fmtT(S.t);
  $('pp').textContent = S.running ? 'Pause' : 'Play'; $('pp').classList.toggle('running', S.running);
  if (document.activeElement !== $('policy')) $('policy').value = S.policy;
  if (document.activeElement !== $('router')) $('router').value = S.router;
  if (sel && !S.orders.some(o => o.id === sel)) sel = null;
  renderOrders(); renderKpis(); renderPanel();
}

// ---------------------------------------------------------------- right column
function renderOrders() {
  put('act', S.orders.map(o => {
    const T = M.steps[o.type], pct = Math.round(o.step / 5 * 100), over = o.due && S.t > o.due;
    const extra = o.type === 'food' && o.cook_left > 0 ? `cooking ${f1(o.cook_left)} min left` : (o.eta ? `ETA ${f1(o.eta.mean)} min (P90 ${f1(o.eta.p90)})` : '');
    const sla = o.due ? `due ${fmtT(o.due)}${o.p_ontime != null ? ` · on-time ${Math.round(o.p_ontime * 100)}%` : ''}` : '';
    return `<div class="o ${o.id === sel ? 'sel' : ''}" data-id="${o.id}"><b>#${o.id} ${o.type === 'food' ? 'Food · ' + o.rest.name : 'Ride'}</b>${o.bulky ? '<span class="tag">group · car</span>' : ''}
      <div class="m">${T[o.step]}${o.rider ? ' · rider #' + o.rider : ''}</div><div class="m">${extra}${o.type === 'ride' && o.price ? ' · ' + rp(o.price) : ''}</div>
      <div class="m ${over ? 'late' : ''}">${sla}${over ? ' · LATE' : ''}</div>${o.blocked ? `<div class="m warn">⚠ ${esc(o.blocked.text)}</div>` : ''}<div class="bar"><i style="width:${pct}%"></i></div></div>`;
  }).join('') || '<span class="m">No active orders. Create one or raise Demand.</span>');
  put('done', S.done.map(d => `<div class="o" style="cursor:default"><b>#${d.id} ${d.type === 'food' ? 'Food' : 'Ride'}</b> · rider #${d.rider}<div class="m">${d.minutes.toFixed(0)} min · ${rp(d.price)}${d.name ? ' · ' + d.name : ''}</div><div class="m ${d.late > 0 ? 'late' : ''}">${d.late > 0 ? d.late.toFixed(0) + ' min late' : 'on time'}</div></div>`).join('') || '<span class="m">Nothing completed yet.</span>');
  $('cAct').textContent = S.orders.length; $('cDone').textContent = S.stats.done;
  put('rules', M.rules.map(r => `<label class="sw" title="${esc(r.desc)}"><span>${r.title}</span><input type="checkbox" data-rule="${r.id}" ${S.rules.includes(r.id) ? 'checked' : ''}><i></i></label>`).join('') +
    `<label class="sw" title="Add a penalty for predicted lateness to the assignment cost"><span>SLA cost</span><input type="checkbox" data-sla ${S.sla_aware ? 'checked' : ''}><i></i></label>`);
  document.querySelectorAll('[data-sc]').forEach(b => b.classList.toggle('on', S.scenario ? b.dataset.sc === S.scenario.name : b.dataset.sc === 'reset'));
  const sc = S.scenario, cmp = (x, y, unit, lowGood) => { if (x == null || y == null) return '-'; const d = y - x, good = lowGood ? d <= 0 : d >= 0; return `${f1(y)}${unit} <span class="${good ? 'up' : 'down'}">${d >= 0 ? '+' : ''}${d.toFixed(1)}</span>`; };
  put('scen', sc ? `<div class="scbox"><b>${sc.label}</b> <span class="m">active ${sc.since.toFixed(0)} min</span>
    <table class="res"><tr><th></th><th>Before</th><th>Now</th></tr>
    <tr><td>Orders</td><td class="num">${sc.before.n}</td><td class="num">${sc.after.n}</td></tr>
    <tr><td>Avg min</td><td class="num">${f1(sc.before.avg_minutes)}</td><td class="num">${cmp(sc.before.avg_minutes, sc.after.avg_minutes, '', true)}</td></tr>
    <tr><td>On time</td><td class="num">${sc.before.ontime_pct == null ? '-' : f1(sc.before.ontime_pct) + '%'}</td><td class="num">${cmp(sc.before.ontime_pct, sc.after.ontime_pct, '%', false)}</td></tr></table></div>`
    : '<span class="m">No scenario active.</span>');
  $('scBadge').textContent = sc ? ' · ' + sc.label : '';
}
function renderKpis() {
  const s = S.stats, ex = k => s.queries[k] ? Math.round(s.expanded[k] / s.queries[k]) : null;
  const tile = (a, b, c) => `<div class="kpi"><small>${a}</small><b>${b}</b><span>${c}</span></div>`;
  put('kpis',
    tile('Fleet utilisation', Math.round(100 * s.busy / s.riders) + '%', `${s.busy}/${s.riders} busy · ${s.on_duty} on duty · surge x${S.surge.toFixed(2)}`) +
    tile('Traffic', Math.round(S.rush * 100) + '%', (S.rain ? 'rain + ' : '') + (S.rush > .5 ? 'rush hour' : 'free flowing')) +
    tile('Completed', s.done, `avg ${f1(s.avg_minutes)} min per order`) +
    tile('On time (SLA)', s.ontime_pct == null ? '-' : Math.round(s.ontime_pct) + '%', `avg lateness ${f1(s.avg_late)} min`) +
    tile('Rules', `${s.blocked_now} blocked`, `${s.blocked_events} block events total`) +
    tile('Avg pickup cost', `${f1(s.avg_pickup.hungarian)} / ${f1(s.avg_pickup.nearest)}`, `Hungarian / greedy · saving ${s.batch_saving.toFixed(2)}`) +
    tile('Nodes per query', `${ex('astar') ?? '-'} · ${ex('dijkstra') ?? '-'} · ${ex('bidirectional') ?? '-'}`, `A* · Dijkstra · Bidir (of ${M.nodes.length})`));
}

// ---------------------------------------------------------------- left panel
function renderPanel() {
  if (tab === 'flow') put('panel', flowHtml());
  else if (tab === 'theory') put('panel', theoryHtml());
  else if (tab === 'lab') put('panel', labPanel());
  else if (tab === 'bench') put('panel', benchPanel());
  else put('panel', ridersHtml());
}
function flowHtml() {
  const o = S.orders.find(x => x.id === sel), type = o ? o.type : flowType, T = M.steps[type], F = FLOW[type];
  const live = i => { if (!o || i !== o.step) return '';
    const bits = [];
    if (o.type === 'food' && i === 1) bits.push(`cooking: ${f1(o.cook_left)} min left (search starts at T-5)`);
    if (o.rider) bits.push(`rider #${o.rider}`);
    if (o.router) bits.push(`router ${o.router}: ${o.explored.length} of ${M.nodes.length} nodes explored`);
    if (o.eta) bits.push(`ETA mean ${f1(o.eta.mean)} / P90 ${f1(o.eta.p90)} min (deterministic ${f1(o.eta.det)})`);
    if (o.price) bits.push(`fare ${rp(o.price)}, surge x${S.surge.toFixed(2)}`);
    if (o.due) bits.push(`deadline ${fmtT(o.due)}${o.p_ontime != null ? `, P(on time) ${Math.round(o.p_ontime * 100)}%` : ''}`);
    if (o.blocked && i === 2) bits.push('BLOCKED: ' + o.blocked.text + (o.blocked.core.length ? ' | relaxing one rule frees: ' + Object.entries(o.blocked.relax).map(([k, v]) => `${k}=${v}`).join(', ') : ''));
    return bits.length ? `<div class="live">${bits.join(' · ')}</div>` : ''; };
  const head = o ? `<h3>Following order #${o.id}</h3><p class="m">Click the yellow card again or press Esc to stop following.</p><div class="o" style="cursor:default"><b>${type === 'food' ? o.rest.name : 'Ride request'}</b>
      <div class="m">customer node ${o.cust}${o.dest != null ? ' → destination node ' + o.dest : ''}${o.rider ? ' · rider #' + o.rider : ''}</div>
      <div class="log">${o.log.map(l => `${fmtT(l[0])}  ${esc(l[1])}`).join('<br>')}</div></div>`
    : `<h3>${type === 'food' ? 'Food' : 'Ride'} order: step by step</h3><div class="btns"><button class="btn ${type === 'food' ? 'acc' : ''}" data-ft="food">Food</button><button class="btn ${type === 'ride' ? 'acc' : ''}" data-ft="ride">Ride</button></div><p class="m">Select an order in the sidebar to follow it live. The map keeps running whether or not an order is selected.</p>`;
  return head + T.map((t, i) => `<div class="step ${o && i === o.step ? 'on' : ''} ${o && i < o.step ? 'past' : ''}"><div class="n">${i + 1}</div><div>
    <b>${t}</b><span class="tag">${F[i].tag}</span><p>${F[i].what}</p><p class="m"><b>Why:</b> ${F[i].why}</p>${codeBlock(F[i].code)}${live(i)}</div></div>`).join('');
}
let flowType = 'food';
const theoryHtml = () => '<h3>Algorithms explained</h3><p class="lead">Each section explains the idea, the mechanics step by step, a worked example, the correctness argument, the complexity and the exact source code used in this project (read live from <code>algorithms.py</code>).</p>' +
  THEORY.map(t => `<details data-id="${t.id}" ${openIds.has(t.id) ? 'open' : ''}><summary>${t.title}<span class="tg" style="background:${t.color}">${t.tag}</span></summary><div class="body">` +
    t.h.map(([h, html]) => `<h5>${h}</h5>${html}`).join('') +
    (t.src.length ? `<h5>Source code (algorithms.py)</h5>${t.src.map(n => SRC[n] ? codeBlock(SRC[n].replace(/^    (?=\S)/gm, m => m), 'python', n + '()') : '<p class="m">loading…</p>').join('')}` : '') +
    '</div></details>').join('');
function ridersHtml() {
  const cnt = {}; S.riders.forEach(r => cnt[r.state] = (cnt[r.state] || 0) + 1);
  const names = { idle: 'roaming', toPickup: 'to pickup', waitFood: 'waiting for food', deliver: 'delivering' };
  return `<h3>Fleet (${S.riders.length} riders)</h3><div class="tags">${Object.entries(cnt).map(([k, v]) => `<span>${names[k]}: <b>${v}</b></span>`).join('')}</div>
   <h4>Roaming policy</h4><p>An idle rider repeatedly picks a neighbouring intersection and drives the edge at low speed. With probability 0.5 it prefers the neighbour closer to the nearest <b>K-Means hotspot</b> (${S.hotspots.length} centroids, refreshed every 30 simulated minutes). After finishing an order a rider stays on its finish node: positions are continuous, a rider never teleports and never holds two orders.</p>
   <h4>Riders</h4><table class="res"><tr><th>#</th><th>Vehicle</th><th>Shift</th><th>State</th><th>Order</th></tr>${S.riders.map(r => `<tr><td>${r.id}</td><td>${r.veh}</td><td>${r.sick ? 'sick' : r.shift + (r.duty ? '' : ' (off)')}</td><td>${names[r.state]}</td><td class="num">${r.order ? '#' + r.order : ''}</td></tr>`).join('')}</table>`;
}

// ---------------------------------------------------------------- algorithm labs
const LABS = [
  { id: 'routers', title: 'Route finder: Dijkstra vs A* vs Bidirectional', text: 'Same random origin/destination, three algorithms. Compare nodes explored (indigo dots on the map).' },
  { id: 'assignment', title: 'Dispatch: greedy vs Hungarian', text: 'n pending orders, n+3 riders. Red dashed = greedy matching, green = optimal matching.' },
  { id: 'kmeans', title: 'K-Means demand hotspots', text: 'Cluster the recent demand points; inertia per iteration is shown.' },
  { id: 'tsp', title: 'Multi-stop route (TSP heuristics)', text: 'Teaching demo, not used by live dispatch (one order = one pickup + one drop-off). 8 stops: nearest neighbour, 2-opt, simulated annealing, exact optimum.' },
  { id: 'mc', title: 'Monte Carlo ETA distribution', text: '3000 random traffic samples for one route; deterministic ETA vs the real spread.' }];
function labPanel() {
  return '<p class="m">Experiments run on the server against the <i>current</i> traffic state and draw on the map.</p>' +
    LABS.map(l => `<div class="lab"><h4>${l.title}</h4><p>${l.text}</p><button class="btn acc" data-lab="${l.id}">Run</button>${labHtml[l.id] || ''}</div>`).join('') +
    '<button class="btn" data-lab="clear">Clear map overlay</button>';
}
const row = (name, cost, extra, best) => `<tr><td class="${best ? 'win' : ''}">${name}</td><td class="num">${cost}</td>${extra === '' ? '' : `<td class="num">${extra}</td>`}</tr>`;   // no stray empty cell in 2-column tables
const LAB_RUN = {
  async routers() {
    const r = await api('/api/lab/routers'), R = r.results, min = Math.min(...Object.values(R).map(x => x.expanded));
    map.overlay = { kind: 'routers', t0: performance.now(), ...r, show: 'astar', colors: { dijkstra: '#ef4444', astar: '#16a34a', bidirectional: '#2563eb' } };
    return `<table class="res"><tr><th>Algorithm</th><th>Cost</th><th>Explored</th></tr>${Object.entries(R).map(([k, v]) => row(k, v.cost.toFixed(2), `${v.expanded} (${Math.round(100 * v.expanded / r.nodes)}%)`, v.expanded === min)).join('')}</table>
     <p class="m">All three return the same optimal cost. Straight-line ${r.straight_km.toFixed(2)} km vs road ${r.road_km.toFixed(2)} km: detour index ${(r.road_km / r.straight_km).toFixed(2)}.</p>
     <div class="btns">${Object.keys(R).map(k => `<button class="btn sm" data-show="${k}">${k}</button>`).join('')}</div>`;
  },
  async assignment() {
    const r = await api('/api/lab/assignment?n=6');
    map.overlay = { kind: 'assignment', t0: performance.now(), ...r };
    return `<table class="res"><tr><th>Policy</th><th>Total pickup cost</th></tr>${row('Greedy (nearest)', r.greedy_cost.toFixed(2), '', false)}${row('Hungarian', r.hungarian_cost.toFixed(2), '', true)}</table><p class="m">Hungarian is never worse; saving ${(r.greedy_cost - r.hungarian_cost).toFixed(2)} cost units here.</p>`;
  },
  async kmeans() {
    const r = await api('/api/lab/kmeans?k=4'); map.overlay = { kind: 'kmeans', t0: performance.now(), ...r };
    return `<p class="m">${r.points.length} points, k=${r.k}, converged in ${r.inertia.length} iterations.</p><div class="hist">${r.inertia.map(v => `<i style="height:${100 * v / r.inertia[0]}%" title="${v.toFixed(2)}"></i>`).join('')}</div><p class="m">Bars: inertia per iteration (monotonically decreasing).</p>`;
  },
  async tsp() {
    const r = await api('/api/lab/tsp?k=8'), best = Math.min(...Object.values(r.tours).map(t => t.cost));
    map.overlay = { kind: 'tsp', t0: performance.now(), ...r, show: 'Simulated annealing' };
    return `<table class="res"><tr><th>Method</th><th>Tour cost</th></tr>${Object.entries(r.tours).map(([k, v]) => row(k, v.cost.toFixed(2), '', v.cost <= best + 1e-9)).join('')}</table><div class="btns">${Object.keys(r.tours).map(k => `<button class="btn sm" data-tsp="${k}">${k}</button>`).join('')}</div>
     <p class="m">Annealing convergence (best cost so far):</p><div class="hist">${r.sa_trace.map(t => `<i style="height:${100 * (t[1] - best * .95) / (r.sa_trace[0][1] - best * .95 || 1)}%"></i>`).join('')}</div>`;
  },
  async mc() {
    const r = await api('/api/lab/montecarlo'), mx = Math.max(...r.hist);
    map.overlay = { kind: 'mc', t0: performance.now(), ...r };
    return `<table class="res"><tr><th>Metric</th><th>Minutes</th></tr>${row('Deterministic', r.deterministic.toFixed(1), '')}${row('Mean', r.mean.toFixed(1), '')}${row('Median (P50)', r.p50.toFixed(1), '')}${row('P90', r.p90.toFixed(1), '', true)}${row('Std dev', r.std.toFixed(1), '')}</table>
     <div class="hist">${r.hist.map(v => `<i style="height:${100 * v / mx}%"></i>`).join('')}</div><p class="m">${r.lo.toFixed(1)} to ${r.hi.toFixed(1)} min</p>`;
  }
};


// ---------------------------------------------------------------- benchmarks (many seeded trials)
const BENCH = [
  { id: 'routers', title: 'Routers over 200 random trips', text: 'Same pairs for all three algorithms. Compares nodes explored and checks that all costs match.' },
  { id: 'dispatch', title: 'Greedy vs Hungarian over 60 batches', text: '6 pending orders and 9 idle riders per batch, random locations. Total pickup cost of each policy.' },
  { id: 'tsp', title: 'TSP heuristics vs optimum over 12 instances', text: '7 stops, exact optimum by brute force. Gap = how much longer the heuristic tour is.' }];
let benchHtml = {};
const hbar = (v, max, label) => `<div class="hrow"><span>${label}</span><div class="hbar"><i style="width:${Math.max(2, 100 * v / max)}%"></i></div></div>`;
const benchPanel = () => '<h3>Benchmarks</h3><p class="lead">A single random run proves little. Each benchmark repeats an experiment on many seeded random cases and reports averages, so conclusions are reproducible.</p>' +
  BENCH.map(b => `<div class="lab"><h4>${b.title}</h4><p>${b.text}</p><button class="btn acc" data-bench="${b.id}">Run</button>${benchHtml[b.id] || ''}</div>`).join('');
const BENCH_RUN = {
  async routers() {
    const r = await api('/api/bench/routers?n=200'), R = r.results, mx = Math.max(...Object.values(R).map(x => x.mean_expanded));
    return `<table class="res"><tr><th>Router</th><th>Mean nodes</th><th>P90</th><th>vs Dijkstra</th></tr>${Object.entries(R).map(([k, v]) => `<tr><td class="${v.vs_dijkstra < 1 ? 'win' : ''}">${k}</td><td class="num">${v.mean_expanded.toFixed(1)}</td><td class="num">${v.p90_expanded}</td><td class="num">${(100 * v.vs_dijkstra).toFixed(0)}%</td></tr>`).join('')}</table>
      ${Object.entries(R).map(([k, v]) => hbar(v.mean_expanded, mx, k)).join('')}<p class="m">${r.pairs} trips on ${r.nodes} nodes. Cost mismatches between routers: <b>${r.cost_mismatches}</b> (must be 0: all are optimal).</p>
      <div class="how"><b>How to read this</b><ul><li><b>Mean nodes</b>: average number of intersections the algorithm had to settle per trip. Fewer = less work.</li><li><b>P90</b>: 9 trips out of 10 needed no more than this many, so it shows the bad cases, not the average.</li><li><b>vs Dijkstra</b>: mean nodes divided by Dijkstra's. for example 65% means 35% less work for the same route cost.</li><li>The bars compare the same numbers. <b>Mismatches 0</b> is the correctness proof: all three return an equally cheap route.</li><li>Numbers change a little with the traffic state and the random trips; compare ratios, not absolute values.</li></ul></div>`;
  },
  async dispatch() {
    const r = await api('/api/bench/dispatch?n=60'), mx = Math.max(...r.hist, 1);
    return `<table class="res"><tr><th>Policy</th><th>Mean total cost</th></tr>${row('Greedy', r.greedy_mean.toFixed(2), '', false)}${row('Hungarian', r.hungarian_mean.toFixed(2), '', true)}</table>
      <p class="m">Mean saving <b>${r.mean_saving_pct.toFixed(1)}%</b>, best case ${r.max_saving_pct.toFixed(0)}%. Hungarian strictly better in ${r.strictly_better}/${r.trials} batches, never worse: <b>${r.never_worse}</b>.</p>
      <div class="hist">${r.hist.map(v => `<i style="height:${100 * v / mx}%" title="${v} batches"></i>`).join('')}</div><p class="m">Histogram of saving per batch (0 to ${r.hist_max_pct.toFixed(0)}%).</p>
      <div class="how"><b>How to read this</b><ul><li><b>Mean total cost</b>: pickup cost of all 6 orders in a batch, averaged over the batches (lower is better).</li><li><b>Mean saving</b>: how much cheaper Hungarian is than greedy on average. <b>Best case</b>: the single most favourable batch.</li><li><b>Strictly better in k/n</b>: in the other batches both policies chose the same riders (no competition) so the saving is exactly 0.</li><li><b>Never worse: true</b>: Hungarian is optimal, so it can only tie or win.</li><li><b>Histogram</b>: each bar counts batches whose saving falls in an equal slice of 0 to the best case. A tall first bar means most batches save little and a few save a lot, so the average hides big wins under contention.</li></ul></div>`;
  },
  async tsp() {
    const r = await api('/api/bench/tsp?n=12'), R = r.results, mx = Math.max(...Object.values(R).map(x => x.mean_gap_pct), 1);
    return `<table class="res"><tr><th>Method</th><th>Mean gap</th><th>Worst</th><th>Optimal</th></tr>${Object.entries(R).map(([k, v]) => `<tr><td>${k}</td><td class="num">${v.mean_gap_pct.toFixed(2)}%</td><td class="num">${v.max_gap_pct.toFixed(1)}%</td><td class="num">${v.optimal_found}/${r.trials}</td></tr>`).join('')}</table>
      ${Object.entries(R).map(([k, v]) => hbar(v.mean_gap_pct, mx, k)).join('')}<p class="m">Gap = (heuristic tour - optimal) / optimal.</p>
      <div class="how"><b>How to read this</b><ul><li><b>Mean gap</b>: how much longer than the true optimum the tour is, on average (0% = optimal).</li><li><b>Worst</b>: the single worst instance of the 12.</li><li><b>Optimal</b>: in how many of the 12 instances the method found the optimum exactly.</li><li>Nearest neighbour is greedy and never looks back, so it is a few percent off; 2-opt repairs crossing edges; simulated annealing also accepts temporarily worse moves to escape local minima.</li><li>The optimum comes from brute force over all orders of 7 stops, which is why this experiment is limited to a few stops.</li></ul></div>`;
  }
};

// ---------------------------------------------------------------- events
document.addEventListener('change', async e => {
  const t = e.target;
  if (t.dataset.rule !== undefined) { const on = [...document.querySelectorAll('[data-rule]')].filter(x => x.checked).map(x => x.dataset.rule); await api('/api/settings', { rules: on }); }
  else if (t.dataset.sla !== undefined) await api('/api/settings', { sla_aware: t.checked });
});
document.addEventListener('toggle', e => { const d = e.target; if (d.dataset && d.dataset.id) d.open ? openIds.add(d.dataset.id) : openIds.delete(d.dataset.id); }, true);
document.addEventListener('click', async e => {
  if (e.target.closest('summary')) return;
  const t = e.target.closest('button,.o'); if (!t) return;
  if (t.dataset.id) { sel = sel === +t.dataset.id ? null : +t.dataset.id; tab = 'flow'; syncTabs(); }   // click the highlighted card again to leave focus mode
  else if (t.dataset.ft) flowType = t.dataset.ft;
  else if (t.dataset.ot) { document.querySelectorAll('#otabs button').forEach(b => b.classList.toggle('on', b === t)); $('act').hidden = t.dataset.ot !== 'act'; $('done').hidden = t.dataset.ot !== 'done'; }
  else if (t.dataset.tab) { tab = t.dataset.tab; syncTabs(); }
  else if (t.dataset.l) { map.layers[t.dataset.l] = !map.layers[t.dataset.l]; t.classList.toggle('on'); }
  else if (t.dataset.show) map.overlay.show = t.dataset.show;
  else if (t.dataset.tsp) map.overlay.show = t.dataset.tsp;
  else if (t.dataset.lab === 'clear') map.overlay = null;
  else if (t.dataset.bench) { const id = t.dataset.bench; benchHtml[id] = '<p class="m">Running…</p>'; lastHtml.panel = null; renderPanel(); benchHtml[id] = await BENCH_RUN[id](); }
  else if (t.dataset.sc) await api('/api/scenario', { name: t.dataset.sc });
  else if (t.dataset.lab) { const id = t.dataset.lab; labHtml[id] = '<p class="m">Running…</p>'; lastHtml.panel = null; labHtml[id] = await LAB_RUN[id](); }
  lastHtml.panel = null; if (S) renderPanel();
});
const syncTabs = () => document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === tab));
$('nf').onclick = async () => { sel = (await api('/api/orders', { type: 'food' })).id; tab = 'flow'; syncTabs(); poll(); };
$('nr').onclick = async () => { sel = (await api('/api/orders', { type: 'ride' })).id; tab = 'flow'; syncTabs(); poll(); };
$('clear').onclick = async () => { sel = null; await api('/api/clear', {}); poll(); };
$('burst').onclick = () => api('/api/burst', {});
$('jam').onclick = () => api('/api/incident', {});
$('pp').onclick = () => api('/api/settings', { running: !S.running });
$('speed').onchange = e => api('/api/settings', { speed: +e.target.value });
$('policy').onchange = e => api('/api/settings', { policy: e.target.value });
$('router').onchange = e => api('/api/settings', { router: e.target.value });
$('rate').oninput = e => { $('rateV').textContent = (+e.target.value).toFixed(2) + '/min'; api('/api/settings', { auto_rate: +e.target.value }); };
$('theme').onclick = () => { const d = document.documentElement; d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark'; };
$('vIn').onclick = () => map.zoomBy(1.4); $('vOut').onclick = () => map.zoomBy(1 / 1.4); $('vL').onclick = () => map.rotateBy(-0.3); $('vR').onclick = () => map.rotateBy(0.3); $('vN').onclick = () => map.resetView(); $('vF').onclick = () => map.refollow();
$('vReset').onclick = () => map.resetView(); $('vTop').onclick = () => map.topDown();
addEventListener('resize', () => map.resize());
// deep link: /#lab=routers opens the Lab tab and runs that experiment
init().then(async () => { const bn = /bench=(\w+)/.exec(location.hash); if (bn && BENCH_RUN[bn[1]]) { tab = 'bench'; syncTabs(); benchHtml[bn[1]] = await BENCH_RUN[bn[1]](); lastHtml.panel = null; renderPanel(); } const tb = /tab=(\w+)/.exec(location.hash); if (tb) { tab = tb[1]; syncTabs(); lastHtml.panel = null; renderPanel(); } const m = /lab=(\w+)/.exec(location.hash); if (m && LAB_RUN[m[1]]) { tab = 'lab'; syncTabs(); labHtml[m[1]] = await LAB_RUN[m[1]](); lastHtml.panel = null; renderPanel(); } });

addEventListener('keydown', e => { if (e.key === 'Escape' && sel != null) { sel = null; poll(); } });   // Esc also leaves focus mode
