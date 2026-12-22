// Teaching content. Each THEORY entry maps to real code in algorithms.py; `src` lists the functions whose
// actual source is fetched from /api/sources and shown at the bottom of the entry.

// ------------------------------------------------------------------ order flow (per step)
const FLOW = {
  food: [
    { what: 'One of the 50 real restaurants is chosen and a customer spot is sampled beside a road, at least 400 m from the restaurant. Cooking time is U(8, 15) simulated minutes.',
      why: 'Restaurants come from OpenStreetMap and are snapped to the nearest road intersection; customers are never placed on a random point of the plane but next to a drivable street, so every order is reachable. The cooking time is what makes a delayed search worthwhile (next step).',
      tag: 'Random sampling',
      code: `restaurant = rng.choice(restaurants)         # real OSM places, each snapped to a road node
customer = far_spot(restaurant, 0.4)         # beside a street, >= 0.4 km away (see random_spot)
ready_at = now + rng.uniform(8, 15)          # cooking ETA in simulated minutes
demand.append(xy[customer])                  # feeds the K-Means hotspot model` },
    { what: 'The order waits in the kitchen. The dashboard shows the minutes left until the food is ready.',
      why: 'If a rider were booked immediately, they would wait at the counter for up to 15 minutes: wasted capacity and a lower fleet utilisation. We start the search when 5 minutes remain, roughly the time a rider needs to arrive.',
      tag: 'Just-in-time dispatch',
      code: `if order.step == 1 and ready_at - now <= 5:
    order.step = 2                           # becomes "pending" for the dispatcher` },
    { what: 'All pending orders are matched to idle riders at once. One Dijkstra run per order produces its road distance to every rider; the Hungarian algorithm (or greedy) picks the matching.',
      why: 'Matching orders one by one (greedy) can steal the only good rider of the next order. The batch view minimises the total cost over all pending orders, earliest deadline first. Cost = pickup distance + a penalty for predicted lateness; pairs that break a rule (shift, vehicle, range) cost BIG and are never chosen. A rider that is mid-road is measured from the end of the edge it is driving on, so nobody is teleported.',
      tag: 'Assignment problem',
      code: `pending = sorted(waiting_orders, key=lambda o: o.due)        # earliest deadline first
for o in pending:
    dist = dijkstra_all(graph, pickup(o))[0]       # one search prices every rider
    for r in idle:
        pc = dist[anchor(r)] + offset(r)           # pickup road cost
        if violated(rules, r, o, ctx):  cost = BIG # shift / vehicle / range rule
        else: cost = pc + 2 * predicted_late_min * speed   # SLA penalty
answer = hungarian(cost)                           # or greedy_assign(cost)
# pairs with cost >= BIG are rejected: the order stays pending and explain_block() says why` },
    { what: 'The chosen rider receives a path (list of nodes) computed by the selected router. When the rider reaches the restaurant it waits if the food is not ready yet.',
      why: 'The path comes from Dijkstra, A* or bidirectional search; all three return the same optimal cost, only the number of explored nodes differs (see the KPI tile "Nodes per query"). A Monte Carlo run gives the ETA with uncertainty.',
      tag: 'Shortest path',
      code: `route = ROUTERS[router](graph, rider_anchor, restaurant)
rider.path = [current_target] + route.path[1:]     # finish the current edge first
order.eta  = monte_carlo_eta(graph, rider.path, speed, n=200)   # mean + P90
if arrived and now < ready_at: rider.state = "waitFood"` },
    { what: 'When the food is picked up a second shortest-path query (restaurant to customer) is run with live traffic, and the rider drives it.',
      why: 'Traffic changes during the 10-20 minutes of the order, so the second leg is planned only when it is needed, not at order creation.',
      tag: 'Shortest path',
      code: `route = ROUTERS[router](graph, restaurant, customer)
rider.path, rider.state = route.path[1:], "deliver"
order.trip_len = graph.path_length(route.path)     # road length, not travel time` },
    { what: 'The order moves to Completed and the rider becomes idle on the delivery node.',
      why: 'Riders never return to a start position; they start roaming again from where they are, drifting toward the nearest K-Means hotspot.',
      tag: 'Repositioning',
      code: `rider.state, rider.order, rider.path = "idle", None, []   # stays on this node
completed.insert(0, {minutes: now - order.start, price: fee})` }],
  ride: [
    { what: 'Pickup and drop-off are two different spots beside real streets (length-weighted random edge, offset ~12 m from the road).', why: 'A ride has no kitchen: it is ready for dispatch as soon as it is quoted.', tag: 'Random sampling',
      code: `customer = random_spot()                      # edge chosen proportionally to its length
destination = far_spot(customer, 0.8)         # at least 0.8 km away` },
    { what: 'The fare is quoted from the road length of the shortest route and the current surge multiplier.',
      why: 'Customers pay for the distance they actually travel, not the straight-line distance. Surge is the busy/idle ratio of the fleet: a basic supply-demand signal.',
      tag: 'Pricing',
      code: `trip = dijkstra(graph, customer, destination)
km = graph.path_length(trip.path) * 0.4            # one world unit = 1 km (real map)
surge = 1 + busy_riders / all_riders               # between 1.0 and 2.0
price = round((8000 + km * 3500) * surge / 500) * 500` },
    { what: 'The driver search is the same batch assignment as for food orders; it starts immediately.',
      why: 'Press "Burst ×8" with the Hungarian policy and then with greedy and watch the KPI "avg pickup cost": the batch view wins when orders compete for the same drivers.',
      tag: 'Assignment problem',
      code: `cost[i][j] = road_distance(driver_j -> pickup_i) + remaining_edge_cost   # + SLA penalty, or BIG if a rule is violated
assignment = hungarian(cost)       # minimises the SUM over all pending rides` },
    { what: 'The driver drives to the pickup node along the cheapest road path.', why: 'Same router and ETA logic as the food flow.', tag: 'Shortest path',
      code: `route = ROUTERS[router](graph, driver_anchor, pickup)
eta = monte_carlo_eta(graph, path, speed)` },
    { what: 'The customer boards, a new route to the destination is computed and the fare is re-quoted with the live surge.', why: 'Surge may have changed while the driver was approaching.', tag: 'Shortest path',
      code: `route = ROUTERS[router](graph, pickup, destination)
price = fare(graph.path_length(route.path), surge())` },
    { what: 'Completed; the driver idles at the destination node.', why: 'No teleporting: the next roaming step starts from this node.', tag: 'Repositioning',
      code: `driver.state, driver.path = "idle", []` }]
};

// ------------------------------------------------------------------ algorithm theory
// h = [[heading, html], ...]  rendered as sections; ex = worked example (preformatted text)
const THEORY = [
  { id: 'overview', title: 'How the pieces fit together', tag: 'Overview', color: 'var(--yellow)', src: [],
    h: [
      ['Pipeline', `<p>Every order passes through the same pipeline. Each stage uses a different algorithm, chosen because it is the right tool for that sub-problem:</p>
        <div class="code"><div class="bar2"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i><span>text</span></div><pre>1 DEMAND    K-Means: hotspots, riders drift
2 ORDER     created (food waits until T-5)
3 RULES     shift / vehicle / range filter
4 DISPATCH  Dijkstra + SLA cost + Hungarian
5 ROUTE     Dijkstra | A* | Bidirectional
6 ETA       Monte Carlo: mean, P90, P(on time)
7 TRAFFIC   rush hour, rain, jams change
            every edge weight over time</pre></div>`],
      ['Why several algorithms?', `<p>No single algorithm solves dispatch. <b>Shortest path</b> answers "how far is this rider?", <b>assignment</b> answers "who should take which order?", <b>clustering</b> answers "where will demand appear?", <b>TSP heuristics</b> answer "in what order should one rider visit several stops?", and <b>Monte Carlo</b> answers "how sure are we about the ETA?".</p>
        <p>The pieces are layered: assignment needs shortest-path distances, ETA needs the chosen path, repositioning needs clustering. Replacing any layer (for example swapping Dijkstra for A*) does not change the others, because they only exchange distances and paths.</p>`],
      ['How to explore', `<ul><li>Change <b>Router</b> in the header and watch "Nodes per query" in the KPI tiles.</li><li>Change <b>Dispatch</b> policy, press <b>Burst ×8</b> and compare "Avg pickup cost".</li><li>Press <b>Traffic jam</b> and see road colours and routes react.</li><li>Open the <b>Lab</b> tab for isolated experiments that draw on the map.</li></ul>`]] },

  { id: 'graph', title: 'Graph model and traffic', tag: 'Data structure', color: 'var(--cyan)', src: ['update_traffic', 'rush'],
    h: [
      ['Intuition', `<p>A map is a graph. Intersections become <b>vertices</b>, road segments become <b>edges</b>, and the time to drive a segment becomes the edge <b>weight</b>. Once the city is a graph, "find the best route" becomes "find a minimum-weight path", a problem with 70 years of theory behind it.</p>`],
      ['The graph used here', `<ul><li>About 2,200 vertices (intersections and dead ends) and 2,600 undirected edges: the real road network of central Balikpapan from OpenStreetMap (<code>tools/fetch_osm.py</code>), reduced to its largest connected component so every order is reachable. A synthetic 14 × 9 grid remains as fallback and for unit tests.</li><li>Each edge keeps its true polyline shape, so riders follow curves; its length is the polyline length in km. Primary and secondary roads are <b>arterials</b> (fast), tertiary roads <b>collectors</b>, everything else <b>streets</b>.</li><li>Stored as an <b>adjacency list</b>: <code>adj[u] = [(v, edge_id), ...]</code>. Memory O(V + E); listing the neighbours of a node costs O(degree), at most 4-6 here. An adjacency matrix would need V² of about 4.8 million cells, almost all empty.</li><li>Removed links must keep the graph <b>connected</b> (checked with a DFS), otherwise some order could be unreachable.</li></ul>`],
      ['Time-varying weights', `<p>The cost of an edge is <code>w(e, t) = length(e) × factor(e, t)</code> with</p>
        <p><code>factor = max(0.6, base × (1 + rush(t) × load) × wobble × incident)</code></p>
        <ul><li><b>rush(t)</b>: two Gaussian bumps at 08:30 and 17:30 (σ ≈ 70 min), capped at 1. The simulation starts at 08:00 inside the morning peak.</li><li><b>load</b>: how rush-sensitive a street is (0.15-0.8; arterials 0.1).</li><li><b>wobble</b>: a slow sine ±10 % so colours change smoothly.</li><li><b>incident</b>: ×3.5 on all roads within 1.8 units of a "Traffic jam", for 25 minutes.</li><li>The floor 0.6 is important: it guarantees the A* heuristic stays admissible (see A*).</li></ul>`],
      ['Worked example', `<p>A street with base 1.15 and load 0.6 at the peak (rush = 1), wobble 1: factor = 1.15 × (1 + 0.6) = <b>1.84</b>. A 1.0-unit street therefore costs 1.84 instead of 1.15 off-peak: routes avoid it if a cheaper detour exists. Map colours: green &lt; 1.35, amber &lt; 1.9, red otherwise.</p>`]] },

  { id: 'dijkstra', title: 'Dijkstra (binary heap)', tag: 'Shortest path', color: 'var(--mint)', src: ['dijkstra_all', 'dijkstra'],
    h: [
      ['Intuition', `<p>Imagine pouring water on the source node. It spreads along roads at a speed inversely proportional to the weight; the order in which intersections get wet is the order of their shortest distance. Dijkstra simulates this: always <b>settle</b> the not-yet-settled node with the smallest tentative distance, then <b>relax</b> its outgoing edges.</p>`],
      ['How it works', `<ol><li>Set <code>dist[src] = 0</code>, every other distance to ∞, push <code>(0, src)</code> into a min-heap.</li><li>Pop the smallest entry <code>(d, u)</code>. If <code>u</code> is already settled it is a stale entry: skip it (<b>lazy deletion</b> replaces the decrease-key operation that Python's heapq lacks).</li><li>Mark <code>u</code> settled; its distance is now final.</li><li>For each edge <code>(u, v)</code>: if <code>d + w &lt; dist[v]</code>, update <code>dist[v]</code>, remember <code>prev[v] = u</code> and push the new pair.</li><li>Stop when the heap is empty (all distances) or when the target is settled (one pair).</li><li>Rebuild the path by following <code>prev</code> from the target back to the source.</li></ol>`],
      ['Worked example', `<p>Edges: A-B 4, A-C 2, C-B 1, B-D 5, C-D 8, D-E 3. Shortest path A → E?</p>
        <table class="cxt"><tr><th>Step</th><th>Settle</th><th>Updates</th><th>dist (A,B,C,D,E)</th></tr>
        <tr><td>1</td><td>A (0)</td><td>B=4, C=2</td><td>0, 4, 2, ∞, ∞</td></tr>
        <tr><td>2</td><td>C (2)</td><td>B=min(4, 2+1)=<b>3</b>, D=10</td><td>0, 3, 2, 10, ∞</td></tr>
        <tr><td>3</td><td>B (3)</td><td>D=min(10, 3+5)=<b>8</b></td><td>0, 3, 2, 8, ∞</td></tr>
        <tr><td>4</td><td>D (8)</td><td>E=11</td><td>0, 3, 2, 8, 11</td></tr>
        <tr><td>5</td><td>E (11)</td><td>-</td><td>done</td></tr></table>
        <p>Path A → C → B → D → E, cost 11. Note how B was first labelled 4 and later improved to 3: labels are only final when a node is <i>settled</i>.</p>`],
      ['Why it is correct', `<p>Invariant: when node <code>u</code> is popped, <code>dist[u]</code> is the true shortest distance. Suppose a shorter path existed. It must leave the settled set through some edge to a node <code>x</code> still in the heap, with <code>dist[x] ≤</code> the length of that prefix. All weights are non-negative, so the rest of the path cannot make it shorter, hence <code>dist[x] ≤ true(u) &lt; dist[u]</code>, but then <code>x</code> would have been popped before <code>u</code>: contradiction. <b>Non-negative weights are essential</b>: here every edge is length × factor ≥ 0.6 × length &gt; 0.</p>`],
      ['Complexity', `<table class="cxt"><tr><th>Binary heap</th><td>O((V + E) log V)</td></tr><tr><th>Array scan (v1)</th><td>O(V²)</td></tr><tr><th>This graph</th><td>V = 126, E ≈ 229: at most a few hundred heap operations</td></tr></table>`],
      ['In RideBite', `<p><code>dijkstra_all</code> computes distances from one pickup node to <i>all</i> riders in a single run: this builds one row of the assignment cost matrix. <code>dijkstra</code> (one target, early stop) is the default fare-quote and a router option.</p>`],
      ['Pitfalls', `<div class="callout warn">Dijkstra fails with negative weights (use Bellman-Ford). With ties, several shortest paths exist: all are optimal, the one returned depends on heap order. Do not mark nodes settled when they are pushed, only when popped.</div>`]] },

  { id: 'astar', title: 'A* search', tag: 'Shortest path', color: 'var(--mint)', src: ['astar'],
    h: [
      ['Intuition', `<p>Dijkstra explores in all directions, like a disc, even though the destination is only in one direction. A* adds a <b>compass</b>: a heuristic <code>h(n)</code> estimating the remaining distance. It expands the node with the smallest <code>f(n) = g(n) + h(n)</code>, where <code>g</code> is the cost already paid.</p>`],
      ['The heuristic used', `<p><code>h(n) = 0.6 × straight_line(n, goal)</code>.</p><ul><li><b>Admissible</b> (never overestimates): every edge costs at least <code>0.6 × length</code>, and any path is at least as long as the straight line, so the true remaining cost is ≥ h.</li><li><b>Consistent</b> (<code>h(u) ≤ w(u,v) + h(v)</code>): edge lengths are Euclidean distances, so the triangle inequality holds. A consistent heuristic means a node is never re-opened, and the first time the goal is popped the path is optimal.</li></ul>`],
      ['How it works', `<ol><li>Like Dijkstra but the heap is ordered by <code>g + h</code>.</li><li>Nodes with <code>h</code> small (close to the goal) are favoured, so the search funnels toward the goal.</li><li>Stop when the goal is popped.</li></ol>`],
      ['Worked example', `<p>Start S, goal G, straight distance 10. <code>h(S) = 6</code>. A neighbour toward G has g = 1.2, straight distance 9: f = 1.2 + 5.4 = 6.6. A neighbour in the opposite direction has g = 1.2, straight distance 11: f = 1.2 + 6.6 = 7.8. The first is expanded first, so the search leans toward G.</p>`],
      ['How tight is the compass?', `<div class="callout idea">If <code>h = 0</code> A* is exactly Dijkstra. If <code>h</code> equals the true remaining cost the search goes straight to the goal. Our <code>h</code> is deliberately weak: 0.6 is the speed of the fastest arterial, but most roads are slower, especially in rush hour (factor up to 2). That is why the Route-finder lab often shows A* exploring 60-85 % as many nodes as Dijkstra rather than 20 %. The optimality guarantee is never lost; only the speed-up shrinks. A tighter bound (for example the minimum factor of the <i>current</i> traffic state) would help but must stay below the true cost.</div>`],
      ['Complexity', `<table class="cxt"><tr><th>Time</th><td>O(E log V) worst case; depends on heuristic quality</td></tr><tr><th>Space</th><td>O(V)</td></tr></table>`],
      ['Pitfalls', `<div class="callout warn">An <b>inadmissible</b> heuristic (overestimate) makes A* fast but possibly suboptimal. A* cannot do one-to-many search; that is why dispatch uses Dijkstra to price all riders from one pickup.</div>`]] },

  { id: 'bidir', title: 'Bidirectional Dijkstra', tag: 'Shortest path', color: 'var(--mint)', src: ['bidirectional'],
    h: [
      ['Intuition', `<p>Search from both ends and meet in the middle. A disc of radius r has area πr²; two discs of radius r/2 have area 2π(r/2)² = πr²/2: <b>half</b> the area, so about half the nodes.</p>`],
      ['How it works', `<ol><li>Keep two heaps: forward from the source, backward from the target (the graph is undirected, so the backward search uses the same edges).</li><li>Always expand the side whose heap top is smaller.</li><li>Whenever a relaxation reaches a node that the <i>other</i> side has labelled, a complete path exists. Keep the best total in <code>mu</code>.</li><li>Stop when <code>top_f + top_b ≥ mu</code>: no unexplored pair of frontiers can form a cheaper path.</li><li>Join the forward path to the meeting node with the reversed backward path.</li></ol>`],
      ['Worked example', `<p>Shortest route cost 20. Dijkstra settles every node within cost 20 of the source: radius 20. Bidirectional stops when both frontiers reach about 10, so each explores radius 10: <code>2·π·10² = 200π</code> versus <code>π·20² = 400π</code>.</p>`],
      ['Pitfall', `<div class="callout warn">Stopping when the two searches first <i>touch</i> is wrong: the first meeting node is not necessarily on the best path. The condition on <code>mu</code> is what makes the algorithm correct.</div>`],
      ['Complexity', `<table class="cxt"><tr><th>Time</th><td>O((V + E) log V), typically about half the explored nodes</td></tr></table>`]] },

  { id: 'road', title: 'Road distance vs straight line', tag: 'Concept', color: 'var(--yellow)', src: [],
    h: [
      ['The claim', `<p>The nearest rider by straight line is often <b>not</b> the nearest by road. Rivers, missing links, one-way blocks and traffic make roads longer and slower than the crow flies.</p>`],
      ['Example', `<p>Rider X is 300 m away across a park with no road; the road around it is 2.4 km. Rider Y is 900 m away on a straight arterial. A straight-line dispatcher picks X (0.3 &lt; 0.9 km), but Y arrives sooner. The <b>detour index</b> <code>road / straight ≥ 1</code> measures this; the Route-finder lab prints it (about 1.1-1.4 in this city).</p>`],
      ['Where straight line is still right', `<p>As an <b>A* heuristic</b> and as a cheap pre-filter: it is a guaranteed <i>lower bound</i> on road distance, so it can safely discard far-away candidates.</p>`]] },

  { id: 'hungarian', title: 'Hungarian algorithm (batch dispatch)', tag: 'Optimisation', color: 'var(--pink)', src: ['hungarian', 'greedy_assign'],
    h: [
      ['The problem', `<p>n orders, m ≥ n idle riders, a cost matrix <code>c[i][j]</code> = road distance from rider j to pickup i. Choose a one-to-one matching with the <b>minimum total cost</b>. This is the <b>assignment problem</b>. Brute force tries m!/(m-n)! matchings; for 10 orders and 20 riders that is more than 6 × 10¹¹ possibilities.</p>`],
      ['Greedy is not optimal', `<table class="cxt"><tr><th></th><th>Rider 1</th><th>Rider 2</th></tr><tr><th>Order A</th><td>2</td><td>3</td></tr><tr><th>Order B</th><td>3</td><td>9</td></tr></table>
        <p>Greedy: A takes its nearest rider (R1, cost 2), so B is left with R2 (cost 9): <b>total 11</b>. Optimal: A takes R2 (3), B takes R1 (3): <b>total 6</b>. Greedy is locally best, globally poor.</p>`],
      ['How Kuhn-Munkres works', `<ol><li>Maintain <b>potentials</b> <code>u[i]</code> for rows and <code>v[j]</code> for columns so that the <i>reduced cost</i> <code>c[i][j] − u[i] − v[j] ≥ 0</code> always holds.</li><li>Edges with reduced cost 0 are "tight". A matching using only tight edges is optimal (its cost equals Σu + Σv, a lower bound).</li><li>Add rows one at a time. Search for an <b>augmenting path</b> (an alternating path of unmatched and matched tight edges ending at a free column).</li><li>If none exists, find the smallest reduced cost δ among reachable rows × unreachable columns, add δ to reachable rows' potentials and subtract from reachable columns': new tight edges appear, the search continues.</li><li>Flip the matching along the augmenting path: one more row is matched, still optimal for the rows processed so far.</li></ol>`],
      ['Why it is correct', `<p>Linear-programming duality: potentials are feasible dual variables; a matching built from tight edges satisfies complementary slackness, so primal cost = dual value = optimum.</p>`],
      ['Forbidden pairs', `<p>A rule violation is encoded as a cost of <code>BIG = 10⁶</code>, larger than any sum of real costs. The optimiser therefore minimises the <i>number of forbidden pairs first</i>, then the real cost. After solving, pairs with cost ≥ BIG are discarded and the order stays pending. This is the standard way to model forbidden edges in an assignment problem without changing the algorithm.</p>`],
      ['Complexity', `<table class="cxt"><tr><th>This implementation</th><td>O(n² m)</td></tr><tr><th>Brute force</th><td>O(m!/(m−n)!)</td></tr></table>`],
      ['In RideBite', `<p>Switch <b>Dispatch</b> to Hungarian or Nearest, press <b>Burst ×8</b> and compare the tile "Avg pickup cost". The tile "batch saving" accumulates (greedy total − Hungarian total) every time ≥ 2 orders are matched in one batch. Mid-road riders are measured from the node they are driving to, plus the rest of the current edge.</p><div class="callout idea">Real platforms often add penalties (rider rating, ETA fairness, cancellation risk) to the cost matrix: the algorithm stays the same, only <code>c[i][j]</code> changes.</div>`]] },

  { id: 'kmeans', title: 'K-Means demand hotspots', tag: 'Machine learning', color: 'var(--orange)', src: ['kmeans'],
    h: [
      ['Intuition', `<p>Where will the next order appear? Probably near where the last ones did. K-Means groups the last 80 order locations (customers and restaurants) into k = 4 clusters; each centre is a "hotspot". Idle riders drift toward the nearest one, so supply follows demand.</p>`],
      ['How it works (Lloyd)', `<ol><li><b>Seed</b> with k-means++: the first centre is random; every next centre is chosen with probability proportional to its squared distance from the nearest existing centre. This spreads the seeds out and avoids poor local optima.</li><li><b>Assign</b> every point to its nearest centre.</li><li><b>Update</b> every centre to the mean of its points (an empty cluster keeps its old centre).</li><li>Repeat 2-3 until the centres stop moving.</li></ol>`],
      ['Worked example (1-D)', `<p>Points 1, 2, 3, 10, 11, 12, k = 2, initial centres 1 and 12. Assign: {1, 2, 3} → c₁, {10, 11, 12} → c₂. Update: c₁ = 2, c₂ = 11. Assign again: unchanged → converged. Inertia = (1² + 0² + 1²) + (1² + 0² + 1²) = <b>4</b>.</p>`],
      ['Why it terminates', `<p>Both steps never increase the <b>inertia</b> J = Σ|p − centre|²: the assignment step moves each point to a centre that is at least as close; the update step moves each centre to the mean, which is the minimiser of squared distance. J is bounded below and there are finitely many assignments, so the loop ends. (It finds a <i>local</i> optimum, which is why k-means++ seeding helps; the Lab tab plots the inertia per iteration, always decreasing.)</p>`],
      ['Complexity', `<table class="cxt"><tr><th>Per iteration</th><td>O(n · k)</td></tr><tr><th>Total</th><td>O(n · k · iterations)</td></tr></table>`],
      ['In RideBite', `<p>Hotspots are recomputed every 30 simulated minutes (orange glow on the map). In its roaming step an idle rider chooses, with probability 0.5, the neighbouring intersection that is closest to its nearest hotspot; otherwise it takes a random neighbour. Riders still move only along edges: no teleporting.</p>`]] },

  { id: 'tsp', title: 'Multi-stop routes (TSP heuristics)', tag: 'Optimisation', color: 'var(--lav)', src: ['tsp_nearest_neighbor', 'tsp_two_opt', 'tsp_annealing'],
    h: [
      ['The problem', `<p>A rider carrying several orders must visit k stops and return. That is the <b>travelling salesman problem</b>. The distance between two stops is the <i>road</i> distance (k Dijkstra runs fill the matrix D). TSP is NP-hard: k = 8 means 7! = 5,040 tours, k = 20 more than 10¹⁶.</p>`],
      ['1. Nearest neighbour', `<p>Start at the depot, always go to the closest unvisited stop. O(k²), fast, but it can end with a very long closing edge.</p>`],
      ['2. 2-opt local search', `<p>Remove two edges of the tour and reconnect by reversing the segment between them. Example: tour A B C D E; reversing B…D gives A D C B E, replacing edges (A,B) and (D,E) by (A,D) and (B,E). Repeat while any reversal shortens the tour. The result is a <b>local optimum</b>: no single reversal helps, though a better tour may exist.</p>`],
      ['3. Simulated annealing', `<p>Like 2-opt but sometimes accepts a <i>worse</i> tour, with probability <code>exp(−Δ / T)</code>, while the temperature T falls geometrically (T ← 0.995 T). Early on the search wanders and escapes local optima; later it settles. Example: Δ = +0.5. At T = 1 the acceptance chance is e^−0.5 = <b>61 %</b>; at T = 0.1 it is e^−5 = <b>0.7 %</b>.</p>`],
      ['4. Brute force', `<p>Try all (k−1)! tours with the start fixed: exact, but only feasible up to k ≈ 8-10. The Lab uses it as the ground truth to measure the quality gap of the heuristics.</p>`],
      ['Complexity', `<table class="cxt"><tr><th>Nearest neighbour</th><td>O(k²)</td></tr><tr><th>2-opt</th><td>O(k³) per sweep (k² candidate reversals, each re-costed in O(k))</td></tr><tr><th>Simulated annealing</th><td>O(steps · k)</td></tr><tr><th>Brute force</th><td>O(k!)</td></tr></table>`],
      ['In RideBite', `<p>Open <b>Lab → Multi-stop route</b>: eight stops on the road network, four tours with their costs, and a button per method to draw the tour on the map.</p>`]] },

  { id: 'mc', title: 'Monte Carlo ETA', tag: 'Simulation', color: 'var(--cyan)', src: ['monte_carlo_eta'],
    h: [
      ['Intuition', `<p>"ETA 12 minutes" hides uncertainty. Real driving time depends on lights, parking, weather. Monte Carlo replaces one number by a <b>distribution</b>: simulate the trip thousands of times with random noise and look at the results.</p>`],
      ['The noise model', `<ul><li>Each edge time is multiplied by an independent <b>log-normal</b> factor (always positive, right-skewed: delays can be large, speed-ups are limited).</li><li>One <b>shared shock</b> (weather, incident) multiplies the whole trip, so errors on neighbouring edges are <i>correlated</i>. Without it, independent errors would average out over a long route and the ETA would look unrealistically precise.</li></ul>`],
      ['Worked example', `<p>Three edges of 4, 5 and 3 minutes (deterministic ETA 12). With σ = 0.25 the sum has mean ≈ 12.4 (log-normal mean is e^(σ²/2) ≈ 1.03 above the median) and standard deviation ≈ 2.3. The 90th percentile is about <b>15 minutes</b>: telling a customer "12-15 minutes" is honest, "12" is optimistic.</p>`],
      ['Accuracy', `<p>The estimate of the mean has error σ/√N: quadrupling N halves the error. The simulation uses N = 200 per order (fast) and N = 3000 in the Lab. The seed is fixed per order so the ETA does not flicker.</p>`],
      ['Mean vs P90', `<div class="callout idea">Use the <b>mean</b> to plan fleet capacity, the <b>P90</b> for promises to customers. They answer different questions.</div>`],
      ['Complexity', `<table class="cxt"><tr><th>Time</th><td>O(N × path length)</td></tr></table>`]] },

  { id: 'rules', title: 'Rules and "why is it blocked?" (constraints)', tag: 'Constraints', color: 'var(--pink)', src: ['explain_block'],
    h: [
      ['Intuition', `<p>An optimiser that only minimises distance happily assigns a motorbike to a 3-person ride, or a rider whose shift ended. Real operations have <b>hard constraints</b>: rules that must hold, whatever the cost. Dispatch becomes a <b>constraint satisfaction</b> problem layered on top of the assignment problem.</p>`],
      ['The three rules', `<ul><li><b>On shift</b>: the rider is on duty now (AM 06-16, PM 12-22, FULL 06-22; sick riders never) <i>and</i> the predicted finish time is before the shift ends. Starting an order at 15:50 with a 20-minute trip fails for an AM rider.</li><li><b>Vehicle fits</b>: food is always delivered by <b>motorbike</b> (cars never take food); a <b>group ride</b> of 3+ people needs a car (about 12 % of riders are cars, 20 % of rides are groups). Ordinary rides can use either.</li><li><b>Pickup range</b>: road cost to the pickup ≤ 7 units (about 8 minutes), so nobody is sent across the city.</li></ul><p>Each rule is a predicate <code>holds(rule, rider, order, ctx)</code>. A (rider, order) pair is <b>feasible</b> when all active rules hold. Untick a rule in the sidebar to see the effect immediately.</p>`],
      ['Explaining a blocked order', `<p>When every idle rider violates some rule, the order stays pending. Saying only "no rider" is useless to an operator, so the system finds a <b>minimal conflicting rule set</b> with the <b>deletion algorithm</b> (the same idea as a minimal unsatisfiable core in SAT solving):</p>
        <ol><li>Start with all active rules as the candidate core.</li><li>Try removing one rule. If every rider still violates at least one of the remaining rules, the removed rule was not needed: drop it for good.</li><li>Repeat for each rule. What is left is minimal: removing any one of its rules lets some rider through.</li></ol>
        <p>The result reads like "Vehicle fits + On shift conflict for all 12 idle riders": no idle rider is both a car and on duty (for a group ride). The dashboard also shows <code>relax</code> counts: how many riders would become feasible if only one rule were relaxed. That is actionable ("call in a car driver" versus "extend the range").</p>`],
      ['Worked example', `<p>A group ride needs a car. Idle riders: 10 bikes (on shift), 2 cars (both PM shift, current time 09:00, so off duty). Failures: bikes fail <i>vehicle</i>, cars fail <i>shift</i>. Core: try dropping <i>shift</i>: bikes still fail vehicle, cars now pass, so some rider is feasible, so <i>shift</i> is needed. Try dropping <i>vehicle</i>: cars still fail shift, bikes pass, so <i>vehicle</i> is needed. Core = {shift, vehicle}. relax: shift → 2 riders (the cars), vehicle → 10 riders (the bikes), range → 0.</p>`],
      ['Complexity', `<table class="cxt"><tr><th>Feasibility matrix</th><td>O(orders × riders × rules)</td></tr><tr><th>Minimal core by deletion</th><td>O(rules² × riders) (3 rules here)</td></tr></table><p class="m">General SAT is NP-complete; our rules are independent per pair, so this simple filtering is exact and fast. A true SAT/CSP solver is needed only when rules couple several assignments together (for example "max 6 hours per driver per day across all orders").</p>`],
      ['Where to look', `<p>Sidebar "Dispatch rules" checkboxes; the "Rules" KPI tile; orange warning lines in active orders; step 3 of the followed order in the Order flow tab. Use the Rider shortage scenario to provoke blocks.</p>`]] },

  { id: 'sla', title: 'Deadlines (SLA), lateness cost and on-time probability', tag: 'Scheduling', color: 'var(--orange)', src: [],
    h: [
      ['What is an SLA?', `<p>A <b>service-level agreement</b> is a promise: "delivered within X minutes". Each order gets a deadline <code>due</code>: food = cooking time + 22 min; ride = 12 min pickup allowance + 1.3 × the estimated trip time (30 % slack).</p>`],
      ['Lateness in the dispatch cost', `<p>For every (order, rider) pair the dispatcher predicts the completion time: <code>arrive = now + pickup_cost / speed</code>; food waits for the kitchen: <code>start = max(arrive, ready)</code>; <code>finish = start + trip_cost / speed</code>. Predicted lateness is <code>max(0, finish − due)</code>, and the assignment cost becomes</p>
        <p><code>cost = pickup_cost + 2 × late_minutes × speed</code></p><p>so a slightly farther rider who still meets the deadline beats a nearer rider who would be late. Orders are processed <b>earliest deadline first</b> (EDF), the classic optimal rule for meeting deadlines on a single resource. Untick "SLA-aware cost" to compare.</p>`],
      ['On-time probability (Monte Carlo)', `<p>The predicted finish above is a single number. The Monte Carlo run of the chosen path samples 200 random travel times; the share of samples that fit within the remaining time is <b>P(on time)</b>. Example: remaining time to the deadline 15 min, samples ≤ 15 min in 172 of 200 runs: P = 86 %. Under rain the noise σ grows from 0.25 to 0.4, so P drops even if the average is unchanged.</p>`],
      ['KPIs', `<ul><li><b>On time %</b>: completed orders with finish ≤ due.</li><li><b>Avg lateness</b>: mean minutes late over all completed orders (zero for on-time ones).</li></ul>`],
      ['Pitfalls', `<div class="callout warn">The prediction assumes travel at average speed with current traffic; traffic and rain change afterwards, which is why a probability is more honest than a promise. A tight deadline can be impossible for every rider: the system still assigns the best available rider and the order is simply late.</div>`]] },

  { id: 'scenario', title: 'Scenarios and before/after comparison', tag: 'What-if', color: 'var(--cyan)', src: [],
    h: [
      ['Why scenarios?', `<p>A dispatcher must be judged under stress, not only on a calm day. Scenario buttons change the world and show the effect on the same KPIs: this is <b>what-if analysis</b>.</p>`],
      ['The three scenarios', `<ul><li><b>Heavy rain</b>: every road is 35 % slower (weather multiplier 1.35), demand ×1.6, Monte Carlo noise σ = 0.4.</li><li><b>Rider shortage</b>: 40 % of riders go off duty (sick). The shift rule then blocks them, so you will see blocked orders and longer waits.</li><li><b>Road closure</b>: roads within 1.6 units of the city centre cost ×40 for 60 minutes. Routes detour; A* stays correct because costs only increase (the heuristic stays a lower bound).</li></ul>`],
      ['How before/after is measured', `<p>When a scenario starts, the dashboard stores the cumulative totals of completed orders. <b>Before</b> = averages up to that moment. <b>After</b> = averages of orders completed <i>since</i> the scenario started (difference of the totals). Green/red arrows show the change.</p>
        <div class="callout idea">A careful comparison needs enough orders in both windows and, ideally, the same time of day. Rush hour already changes the numbers, so run the comparison at a steady time, or compare repeatedly. This is a demonstration, not a controlled experiment; the Benchmark tab shows how to control for randomness with many seeded trials.</div>`]] },

  { id: 'bench', title: 'Benchmarking method', tag: 'Evaluation', color: 'var(--lav)', src: [],
    h: [
      ['Why many trials?', `<p>One random run can flatter or hurt an algorithm by luck. A benchmark fixes a seed, draws many random cases, runs every algorithm on <b>identical</b> cases and reports summary statistics. Same seed, same numbers: reproducible.</p>`],
      ['What each benchmark shows', `<ul><li><b>Routers</b>: mean and 90th-percentile explored nodes over 200 trips, plus a correctness check (all costs must match: "mismatches = 0").</li><li><b>Dispatch</b>: mean total pickup cost of greedy vs Hungarian over 60 batches, the mean saving in percent, and how often Hungarian is strictly better. It is never worse, because it is optimal.</li><li><b>TSP</b>: the <b>optimality gap</b> <code>(heuristic − optimal) / optimal</code> against brute force on 7-stop instances. Typical result: nearest neighbour ≈ 7 %, 2-opt ≈ 1 %, annealing ≈ 0 %.</li></ul>`],
      ['Reading the numbers', `<p>Use the <b>median / P90</b> as well as the mean: algorithm costs are skewed. Report <b>how often</b> one method wins, not only by how much. Always check correctness first (equal costs, never worse), then speed.</p>`]] },

  { id: 'surge', title: 'Surge pricing', tag: 'Economics', color: 'var(--yellow)', src: [],
    h: [
      ['Formula', `<p><code>fare = (8000 + km × 3500) × surge</code> with <code>surge = 1 + busy / all</code>, rounded to the nearest Rp 500. <code>km</code> is the <b>road</b> length (1 grid unit = 0.4 km).</p>`],
      ['Worked example', `<p>12 grid units = 4.8 km. Base fare: 8000 + 4.8 × 3500 = 24,800. If 30 of 50 riders are busy, surge = 1.6: 24,800 × 1.6 = 39,680 → <b>Rp 39,500</b>.</p>`],
      ['Why surge exists', `<p>It is a feedback controller. High utilisation raises price → some customers wait → demand falls; higher earnings attract more riders → supply rises. Here the multiplier is bounded between 1.0 and 2.0 for predictability.</p>`]] }
];
