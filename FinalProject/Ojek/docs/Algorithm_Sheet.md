# RideBite Dispatch Lab: Algorithm Reference Sheet

A complete map of every algorithm implemented in **RideBite Dispatch Lab**, with its **exact file and line-number range**, course homework origin ([`HomeworkNotes.md`](HomeworkNotes.md)), complexity, and role in the live application.

### Master Algorithm Sheet (Quick Lookup)

| # | Algorithm | Category | Homework Origin | Code Location & Line Range | Time Complexity | Used In |
|---|---|---|---|---|---|---|
| 1 | **OSM Graph Builder & BFS Largest Component** | Graph | HW 9 (BFS) | [`algorithms.py` L25–L114](../algorithms.py#L25-L114) | $O(V + E)$ | Startup map graph (`2,222` nodes, `2,585` edges) |
| 2 | **Time-Varying Traffic Model** | Graph / Weight | Modeling | [`algorithms.py` L117–L128](../algorithms.py#L117-L128) | $O(E)$ per update | Live rush-hour, rain, & incident edge weights |
| 3 | **Dijkstra (Single-Source All-Targets)** | Shortest Path | HW 9 (Search) | [`algorithms.py` L160–L177](../algorithms.py#L160-L177) | $O((V + E)\log V)$ | Pricing all riders per pending order in dispatch |
| 4 | **Dijkstra (Point-to-Point)** | Shortest Path | HW 9 (Search) | [`algorithms.py` L180–L182](../algorithms.py#L180-L182) | $O((V + E)\log V)$ | Baseline router in live dispatch, Lab & Benchmark |
| 5 | **A\* Search (`h = 0.6 × Euclid`)** | Shortest Path | HW 9 (A\*) | [`algorithms.py` L185–L203](../algorithms.py#L185-L203) | $O((V + E)\log V)$ worst; ~35% fewer pops | Default live router, Lab & Benchmark |
| 6 | **Bidirectional Dijkstra** | Shortest Path | HW 9 (Search) | [`algorithms.py` L206–L234](../algorithms.py#L206-L234) | $O((V + E)\log V)$ worst; ~36% fewer pops | Alternative live router, Lab & Benchmark |
| 7 | **Hungarian Algorithm (Kuhn-Munkres)** | Assignment | Global Optimization | [`algorithms.py` L241–L277](../algorithms.py#L241-L277) | $O(n^2 m)$ | Default batch dispatch policy, Lab & Benchmark |
| 8 | **Greedy Nearest Assignment** | Assignment | Baseline Heuristic | [`algorithms.py` L280–L287](../algorithms.py#L280-L287) | $O(nm \log(nm))$ | Comparison dispatch policy, Lab & Benchmark |
| 9 | **Hard Constraint Filter & UNSAT Core** | Logic / CSP | HW 3 & HW 12 (SAT) | [`constraints.py` L20–L55](../constraints.py#L20-L55) | $O(R \cdot |\text{rules}|)$ | Filtering infeasible pairs & explaining blocked orders |
| 10 | **K-Means Clustering (`k-means++`)** | Clustering | HW 4 (Iterative) | [`algorithms.py` L295–L314](../algorithms.py#L295-L314) | $O(I \cdot N \cdot k)$ | Demand hotspots (`k=4`) guiding idle riders |
| 11 | **TSP Nearest Neighbor** | Tour Heuristic | HW 8 (TSP) | [`algorithms.py` L322–L328](../algorithms.py#L322-L328) | $O(k^2)$ | Lab & Benchmark teaching baseline |
| 12 | **TSP 2-opt Local Search** | Tour Heuristic | HW 8 (TSP) | [`algorithms.py` L331–L341](../algorithms.py#L331-L341) | $O(k^3)$ per sweep | Lab & Benchmark edge-uncrossing improvement |
| 13 | **TSP Simulated Annealing** | Metaheuristic | HW 8 (TSP) | [`algorithms.py` L344–L360](../algorithms.py#L344-L360) | $O(T_{\text{steps}} \cdot k)$ | Lab & Benchmark probabilistic global search |
| 14 | **TSP Brute Force (Exact)** | Exact Search | HW 8 (TSP) | [`algorithms.py` L363–L366](../algorithms.py#L363-L366) | $O((k-1)! \cdot k)$ | Exact ground truth for `k ≤ 8` in Lab & Benchmark |
| 15 | **Monte Carlo ETA Simulation** | Stochastic | HW 11 (Monte Carlo) | [`algorithms.py` L370–L390](../algorithms.py#L370-L390) | $O(N_{\text{samples}} \cdot |P|)$ | Live order Mean/P90 ETA, SLA `P(on time)`, & Lab |

### A. Graph Construction & Dynamic Traffic (`algorithms.py`)

| Function / Method | Line Range | What It Does | Key Formula / Invariant |
|---|---|---|---|
| `RoadGraph.__init__` | [`algorithms.py` L34–L55](../algorithms.py#L34-L55) | Builds adjacency list, edge lengths, base road-class factors, and bounding box | Sparse adjacency list (`2,222` nodes, `2,585` edges, avg degree `2.33`) |
| `RoadGraph._osm` | [`algorithms.py` L91–L101](../algorithms.py#L91-L101) | Loads cached Balikpapan OSM graph (`data/balikpapan.json`) | Arterials base `0.65`, collectors `0.85`, streets `1.0` |
| `RoadGraph._connected` | [`algorithms.py` L103–L114](../algorithms.py#L103-L114) | BFS flood-fill keeping only the largest connected component | Guarantees every restaurant and customer node is mutually reachable |
| `RoadGraph.rush` | [`algorithms.py` L117–L120](../algorithms.py#L117-L120) | Bimodal Gaussian rush-hour intensity by simulated time of day | Peaks at `08:30` and `17:30` |
| `RoadGraph.update_traffic` | [`algorithms.py` L122–L128](../algorithms.py#L122-L128) | Updates live edge weight `w[e] = length[e] × factor[e]` | Enforces `factor[e] ≥ F_MIN = 0.6` so A\* stays admissible |

### B. Shortest Path & Routing (`algorithms.py`)

| Function | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `_trace` | [`algorithms.py` L153–L157](../algorithms.py#L153-L157) | Backtracks `prev[]` pointers from destination to source | Reconstructs ordered node path in $O(|P|)$ |
| `dijkstra_all` | [`algorithms.py` L160–L177](../algorithms.py#L160-L177) | Binary min-heap with lazy deletion; computes shortest distance to all nodes (or stops early at `stop`) | Used once per pending order to price every idle rider simultaneously |
| `dijkstra` | [`algorithms.py` L180–L182](../algorithms.py#L180-L182) | Thin wrapper calling `dijkstra_all(g, src, stop=dst)` | Exact optimal; expands uniformly in all directions |
| `astar` | [`algorithms.py` L185–L203](../algorithms.py#L185-L203) | Min-heap ordered by $f(n) = g(n) + 0.6 \cdot \text{euclid}(n, \text{dst})$ | Admissible & consistent (`0.6 = F_MIN`); ~35% fewer nodes than Dijkstra, `0` cost mismatches |
| `bidirectional` | [`algorithms.py` L206–L234](../algorithms.py#L206-L234) | Two simultaneous Dijkstra searches (forward from `src`, backward from `dst`) | Stops when `top_f + top_b ≥ best_mu`; ~36% fewer nodes, lowest P90 worst-case |

### C. Batch Dispatch & Assignment (`algorithms.py` & `simulation.py`)

| Function / Method | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `hungarian` | [`algorithms.py` L241–L277](../algorithms.py#L241-L277) | Shortest-augmenting-path Kuhn-Munkres solver on rectangular $n \times m$ cost matrix (supports `n > m` via transpose) | Globally optimal minimum-cost matching; never worse than greedy |
| `greedy_assign` | [`algorithms.py` L280–L287](../algorithms.py#L280-L287) | Sorts all `(cost, i, j)` pairs ascending and commits greedily | Fast baseline; can steal a critical rider from another order under contention |
| `assignment_cost` | [`algorithms.py` L290–L291](../algorithms.py#L290-L291) | Sums `cost[i][j]` over matched pairs | Used to measure Hungarian saving vs greedy |
| `Simulation._dispatch` | [`simulation.py` L208–L252](../simulation.py#L208-L252) | Sorts pending orders earliest-deadline-first, builds cost matrix (`pickup_cost + SLA_penalty` or `BIG = 1e6` if rule violated), runs selected policy | Rejects pairs with cost `≥ BIG` and triggers `_block()` diagnosis |

### D. Hard Constraints & UNSAT-Core Explanation (`constraints.py` & `simulation.py`)

| Function / Method | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `on_shift` | [`constraints.py` L20–L25](../constraints.py#L20-L25) | Checks `not sick` and that both current time and estimated finish time fall inside `AM (06–16)`, `PM (12–22)`, or `FULL (06–22)` | Prevents assigning late orders that overrun shift end |
| `holds` | [`constraints.py` L28–L37](../constraints.py#L28-L37) | Evaluates one rule (`shift`, `vehicle`, or `range ≤ 4.5 km`) on a `(rider, order, ctx)` tuple | Food requires `bike`; bulky group rides (`3+`) require `car` |
| `violated` | [`constraints.py` L40–L41](../constraints.py#L40-L41) | Returns list of active rules violated by a `(rider, order)` pair | Any non-empty violation sets matrix entry to `BIG = 1e6` |
| `explain_block` | [`constraints.py` L44–L55](../constraints.py#L44-L55) | Deletion-based minimal conflicting rule set (**UNSAT core**) + single-rule `relax` counts & per-rule failing rider counts | Explains *which combination* of rules blocked an order and how many riders relaxing each rule frees |
| `Simulation._block` | [`simulation.py` L254–L262](../simulation.py#L254-L262) | Calls `explain_block` on all idle riders for an unassigned order and attaches explanation to the order card | Displayed live in the sidebar card, `Rules` KPI, and Step 3 of `Order flow` |

### E. Demand Clustering & Idle Repositioning (`algorithms.py` & `simulation.py`)

| Function / Method | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `kmeans` | [`algorithms.py` L295–L314](../algorithms.py#L295-L314) | `k-means++` distance-squared seeding followed by iterative Assign → Recompute Centroids until convergence | Records inertia history per iteration (strictly monotonically non-increasing) |
| `Simulation._refresh_hotspots` | [`simulation.py` L145–L146](../simulation.py#L145-L146) | Runs `kmeans(self.demand, k=4)` every 30 simulated minutes on the recent demand deque | Updates the 4 hotspot centroids shown on the 3D map |
| `Simulation._roam` | [`simulation.py` L265–L273](../simulation.py#L265-L273) | With probability `0.5`, idle riders pick the neighboring intersection closest to the nearest K-Means hotspot | Continuous low-speed cruising; zero teleporting |

### F. Multi-Stop Tour Optimization: TSP Lab (`algorithms.py`)

| Function | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `tour_cost` | [`algorithms.py` L318–L319](../algorithms.py#L318-L319) | Sums closed-loop road distance matrix entries `D[t[i]][t[(i+1)%k]]` | Shared evaluator for all TSP methods |
| `tsp_nearest_neighbor` | [`algorithms.py` L322–L328](../algorithms.py#L322-L328) | Greedy tour construction picking closest unvisited stop each step | Fast baseline; typically ~4% above exact optimum |
| `tsp_two_opt` | [`algorithms.py` L331–L341](../algorithms.py#L331-L341) | Repeatedly reverses tour segments `[i:j]` whenever total length strictly decreases | Eliminates crossing edges; typically `< 0.1%` from optimum |
| `tsp_annealing` | [`algorithms.py` L344–L360](../algorithms.py#L344-L360) | 2-opt segment-reversal proposals accepted if `Δ < 0` or with Metropolis probability $e^{-\Delta/T}$ under exponential cooling | Escapes local minima; hits `0.00%` gap (`12/12` optimal) in 7-stop benchmarks |
| `tsp_brute_force` | [`algorithms.py` L363–L366](../algorithms.py#L363-L366) | Exhaustively evaluates all `(k−1)!` permutations with stop 0 fixed | Exact optimum for `k ≤ 8` (Lab & Benchmark ground truth) |

### G. Uncertainty & Stochastic ETA (`algorithms.py` & `simulation.py`)

| Function / Method | Line Range | Core Mechanism | Optimality & Notes |
|---|---|---|---|
| `monte_carlo_eta` | [`algorithms.py` L370–L390](../algorithms.py#L370-L390) | Samples correlated citywide + per-edge log-normal traffic shocks across `n` runs (`200` live, `3,000` in Lab) | Returns deterministic ETA, Mean, Median (`P50`), **`P90`**, Std dev, histogram, and `P(on time)` |
| `Simulation._set_eta` | [`simulation.py` L200–L206](../simulation.py#L200-L206) | Runs `monte_carlo_eta` with live weather noise (`σ = 0.4` in rain, `0.25` normal) and order SLA deadline | Powers live ETA/P90 badges and on-time probability |

### H. Supporting Simulation, Pricing & Benchmark Modules

| Function / Method | Line Range | Role in Program |
|---|---|---|
| `Simulation.random_spot` & `far_spot` | [`simulation.py` L99–L127](../simulation.py#L99-L127) | Length-weighted road sampling placing customers `~12 m` beside streets and within `45 m` of their stop intersection |
| `Simulation._anchor` & `_move` | [`simulation.py` L136–L140](../simulation.py#L136-L140), [L314–L329](../simulation.py#L314-L329) | Ensures continuous mid-edge rider movement (finishes current edge before turning; zero teleporting) |
| `Simulation.surge` & `_price` | [`simulation.py` L148–L152](../simulation.py#L148-L152) | Dynamic fare `round((8000 + km × 3500) × surge / 500) × 500`, where `surge = 1 + busy/total` |
| `bench_routers` | [`benchmarks.py` L19–L37](../benchmarks.py#L19-L37) | Runs `n = 200` seeded random pairs comparing Dijkstra, A\*, and Bidirectional nodes, P90, and cost agreement |
| `bench_dispatch` | [`benchmarks.py` L40–L55](../benchmarks.py#L40-L55) | Runs `n = 60` seeded random `6 × 9` batches comparing Greedy vs Hungarian cost, saving histogram, and `never_worse` |
| `bench_tsp` | [`benchmarks.py` L58–L71](../benchmarks.py#L58-L71) | Runs `n = 12` seeded 7-stop instances measuring optimality gap of NN, 2-opt, and SA vs Brute Force |
| `api_sources` & `lab_*` endpoints | [`app.py` L39–L45](../app.py#L39-L45), [L145–L218](../app.py#L145-L218) | Serves live Python source code via `inspect.getsource()` and powers all 5 interactive Lab cards |
