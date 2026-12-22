# RideBite Dispatch Lab — Complete Presentation & Live Test Explanation

This document explains **RideBite Dispatch Lab** step by step in English, pairing every section with its exact **cut video clip** (with English voiceover and live comparison tables below the website) and/or **high-resolution PNG snapshot** from [`RideBite_Presentation.mp4`](RideBite_Presentation.mp4).

> **Full combined video (6m 55s, 1920×1080, English narration + subtitles + live tables):** [`RideBite_Presentation.mp4`](RideBite_Presentation.mp4)

### Quick Index (Parts 1–10)

| Part | Topic | Media Included | Cut Clip Duration |
|---|---|---|---|
| **1** | Introduction & Algorithms from `HomeworkNotes.md` | PNG slides + Video | [`part01_intro_homework.mp4`](clips/part01_intro_homework.mp4) (43.1s) |
| **2** | Live Dashboard Tour & 6-Step Order Flow | PNG + Video | [`part02_tour_order_flow.mp4`](clips/part02_tour_order_flow.mp4) (33.7s) |
| **3** | City Map as a Weighted Road Graph | Video | [`part03_road_graph.mp4`](clips/part03_road_graph.mp4) (25.5s) |
| **4** | Route Finder Lab — 5 Live Runs (A\* vs Dijkstra vs Bidirectional) | PNG + Video | [`part04_route_finder_5runs.mp4`](clips/part04_route_finder_5runs.mp4) (71.2s) |
| **5** | Dispatch Lab — 10 Live Runs (Greedy vs Hungarian) + Burst ×8 | PNG + Video | [`part05_dispatch_10runs.mp4`](clips/part05_dispatch_10runs.mp4) (48.4s) |
| **6** | Hard Constraints & Blocked Order UNSAT-Core Diagnosis | PNG + Video | [`part06_blocked_unsat_core.mp4`](clips/part06_blocked_unsat_core.mp4) (23.2s) |
| **7** | K-Means Elbow (`k=1..6`), Multi-Stop TSP & Monte Carlo ETA | PNGs + Video | [`part07_kmeans_tsp_mc.mp4`](clips/part07_kmeans_tsp_mc.mp4) (46.9s) |
| **8** | Live Stress-Test Scenarios (Rain, Shortage, Road Closure) | Video + PNG | [`part08_scenarios.mp4`](clips/part08_scenarios.mp4) (35.9s) |
| **9** | Live Benchmarks, Real Python Source Code & Fleet Inspector | PNG + Video | [`part09_benchmarks_code.mp4`](clips/part09_benchmarks_code.mp4) (57.2s) |
| **10** | Live Results Summary, Honest Limitations & Conclusions | PNG + Video | [`part10_summary_conclusion.mp4`](clips/part10_summary_conclusion.mp4) (29.8s) |

### 1. Introduction & Algorithms from `HomeworkNotes.md`

**RideBite Dispatch Lab** is a real-time ride-hailing and food-delivery dispatch simulator running on the real **OpenStreetMap road network of Balikpapan** (`2,222` road intersections, `2,585` road segments, `50` riders, and `50` real OSM restaurants). Every second, the platform solves three core operational decisions:

1. **Routing:** Which road path is fastest under live congestion?
2. **Dispatch:** Which rider should take which pending order without starving other orders?
3. **Positioning & Risk:** Where should idle riders wait for upcoming demand, and what ETA can be honestly promised?

#### Algorithms Taken from Course Homeworks ([`HomeworkNotes.md`](HomeworkNotes.md))

| Course Source | Algorithm / Concept | How It Is Applied in RideBite | Implementation |
|---|---|---|---|
| **Homework 9** | **A\* Search** (priority queue + heuristic) | Extended from grid Manhattan A\* to a weighted real-world road graph (`h = 0.6 × Euclidean`), compared against Dijkstra and Bidirectional Dijkstra | `algorithms.py :: astar, dijkstra, bidirectional` |
| **Homework 4** | **Iterative Methods & K-Means** | Uses the *Guess → Update → Check Convergence* loop (`k-means++`) to cluster recent demand into `k = 4` hotspots for idle-rider roaming | `algorithms.py :: kmeans` |
| **Homework 8** | **TSP Heuristics** (Nearest Neighbor, 2-opt, Simulated Annealing) | Evaluates greedy construction, 2-opt edge swaps, and Simulated Annealing (Metropolis cooling) against exact Brute Force on real road distances | `algorithms.py :: tsp_nearest_neighbor, tsp_two_opt, tsp_annealing` |
| **Homework 11** | **Monte Carlo Sampling** | Runs 3,000 random traffic trials per route to output a realistic ETA distribution (Mean, Median, **P90**) rather than a single optimistic estimate | `algorithms.py :: monte_carlo_eta` |
| **Homeworks 3 & 12** | **SAT & UNSAT Core** | Models shift, vehicle fit, and 4.5 km pickup range as hard rules; explains blocked orders using minimal conflicting rule sets + relaxation counts | `constraints.py :: explain_block` |
| **Core Extension** | **Hungarian Algorithm** (Kuhn-Munkres) | Extends local-vs-global optimization to bipartite batch dispatch: minimizes total pickup cost across all pending orders simultaneously | `algorithms.py :: hungarian, greedy_assign` |

![RideBite Introduction Slide](clips/fig01_intro.png)

![Algorithms Taken from HomeworkNotes.md](clips/fig02_homework_algorithms.png)

<video src="clips/part01_intro_homework.mp4" controls width="860"></video>

### 2. Live Dashboard Tour & 6-Step Order Flow

The live web dashboard (`http://127.0.0.1:5000`) is divided into three main areas:

- **Left Sidebar:** Create `+ Food`, `+ Ride`, `Burst ×8`, or `Traffic jam`; adjust demand rate; toggle hard dispatch rules and `SLA cost`; trigger stress-test scenarios (`Rain`, `Shortage`, `Closure`, `Normal`); browse `Active` and `Completed` orders.
- **Center Workspace:** Interactive pseudo-3D Balikpapan map (with extruded OSM buildings, curved roads, traffic colors, hotspots, and heading-up follow camera) above **7 live KPI tiles** (`Fleet utilisation`, `Traffic`, `Completed`, `On time (SLA)`, `Rules`, `Avg pickup cost`, `Nodes per query`).
- **Right Inspector Panel:** Five tabs — `Order flow`, `Algorithms`, `Lab`, `Benchmark`, and `Riders`.

#### 6-Step Food Order Lifecycle

| Step | What Happens Live | Underlying Algorithm |
|---|---|---|
| **1. Order created** | Samples one of 50 real OSM restaurants and a reachable street-side customer spot (`≥ 400 m` away) | Road-graph random sampling |
| **2. Restaurant cooking** | Kitchen prepares food for `8–15` simulated minutes; no rider is wasted waiting at the counter | Just-in-time delayed dispatch |
| **3. Rider search (T−5 min)** | At 5 minutes before ready, all pending orders are matched to eligible idle riders as one batch | Hungarian assignment + hard rules + A\* pickup cost |
| **4. Rider to restaurant** | Assigned rider follows the dashed A\* route along real road geometry | A\* shortest path |
| **5. Delivering** | Fresh A\* route computed with live traffic from restaurant to customer; ETA shown with P90 | A\* + Monte Carlo ETA |
| **6. Completed** | Rider remains at the customer's drop-off node (zero teleporting) and returns to idle roaming | Continuous movement + KPI update |

![Live Dashboard Overview](clips/fig03_dashboard_tour.png)

<video src="clips/part02_tour_order_flow.mp4" controls width="860"></video>

### 3. City Map as a Weighted Road Graph

Computers cannot route on raw map images, so Balikpapan's OpenStreetMap network is converted into a sparse weighted graph:

- **Nodes (Intersections):** `2,222`
- **Edges (Road Segments):** `2,585` (average degree `2.33`, making an adjacency list far more compact than a `2,222 × 2,222` matrix)
- **Dynamic Edge Cost:** `cost(e) = road_length × traffic_factor(e, t)`
  - `traffic_factor` varies with time-of-day rush hours (peaks around `08:30` and `17:30`), rain (`×1.35`), and incidents/closures (`×40`).
  - Every road has a strict lower bound `F_MIN = 0.6` (fastest arterial), guaranteeing that A\*'s heuristic `h(u) = 0.6 × euclid(u, dst)` **never overestimates** the true remaining road cost and therefore always returns the exact optimal route.

<video src="clips/part03_road_graph.mp4" controls width="860"></video>

### 4. Route Finder Lab: 5 Live Runs (A\* vs Dijkstra vs Bidirectional)

In the **Lab → Route finder** card, all three shortest-path algorithms solve the exact same random origin-destination pair on the live road network. Indigo dots visualize every intersection settled during the search.

#### Live 5-Run Comparison Table (Captured in Video)

| Run | A\* (nodes) | Bidirectional (nodes) | Dijkstra (nodes) | Route Cost | Winner |
|---|---:|---:|---:|---:|---|
| Run 1 | **1,360** | 1,584 | 1,967 | 4.12 | `astar` |
| Run 2 | 1,869 | **1,572** | 2,148 | 5.38 | `bidirectional` |
| Run 3 | **787** | 959 | 1,904 | 3.24 | `astar` |
| Run 4 | 1,621 | **1,413** | 1,892 | 5.48 | `bidirectional` |
| Run 5 | 1,731 | **1,628** | 2,030 | 5.04 | `bidirectional` |
| **Mean** | **1,474 (74%)** | **1,431 (71%)** | **1,988 (100%)** | **Identical** | **A\*: 2 · Bidir: 3 · Dijkstra: 0** |

**Key takeaway:** All three algorithms return the **exact same optimal route cost** in every run, proving correctness. Dijkstra never wins because it expands blindly in every direction, whereas A\*'s admissible compass and Bidirectional's two-sided search cut explored intersections dramatically.

![5-Run Route Finder Live Comparison Table](clips/fig04_routers_5runs.png)

<video src="clips/part04_route_finder_5runs.mp4" controls width="860"></video>

### 5. Batch Dispatch Lab: 10 Live Runs (Greedy vs Hungarian) + Burst ×8

When multiple orders wait for a rider at the same time:
- **Greedy (nearest first)** assigns one order at a time, which can steal the only convenient rider for another order.
- **Hungarian (Kuhn-Munkres)** solves the full bipartite cost matrix simultaneously to guarantee the minimum total pickup cost across all pending orders.

#### Live 10-Run Dispatch Table (6 Orders vs 9 Riders, Captured in Video)

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Hungarian Saving vs Greedy** | **`24.7%`** | `0.0%` | `3.6%` | `0.0%` | `0.0%` | `0.0%` | `0.4%` | `6.5%` | `11.5%` | `15.9%` |

- **Mean saving:** **`6.3%`** · **Peak saving:** **`24.7%`** · **Exact `0.0%` ties:** **`4 / 10`** · **Never worse than greedy:** **`YES`**
- **When saving is `0%`:** Every order has a distinct nearest rider, so greedy is already optimal.
- **When saving is large:** Multiple orders compete for the same rider (also demonstrated live via **Burst ×8** on the map).

![10-Run Dispatch Lab Live Comparison Table](clips/fig05_dispatch_10runs.png)

<video src="clips/part05_dispatch_10runs.mp4" controls width="860"></video>

### 6. Hard Constraints & Blocked Order UNSAT-Core Diagnosis

Real dispatch must respect three hard feasibility rules (any violating `(rider, order)` pair is assigned cost `BIG = 1e6` in the assignment matrix):

1. **On shift:** Rider must be healthy (`not sick`) and their shift window (`AM`, `PM`, `FULL`) must cover the full trip.
2. **Vehicle fits:** Food orders require a motorbike; bulky group rides (`3+` passengers) require a car.
3. **Pickup range:** Road pickup cost must be `≤ 4.5 km`.

#### Live Blocked Order Breakdown (Shortage + 50 Rides → Order `#5`, 49 Idle Riders)

| Hard Dispatch Rule | Failing Idle Riders | Freed if Relaxed Alone | In Minimal Conflicting Core? |
|---|---:|---:|---|
| **On shift** (healthy & shift covers trip) | `20 / 49` | `8 riders` | **YES** |
| **Vehicle fits** (food = bike, group = car) | `40 / 49` | `18 riders` | **YES** |
| **Pickup range** (road cost ≤ 4.5 km) | `16 / 49` | `5 riders` | **YES** |

Inspired by **SAT UNSAT cores** (`HomeworkNotes.md`, HW 3 & 12), `constraints.explain_block()` proves that group Order `#5` is blocked not because the city is empty (49 riders are idle), but because **no single rider satisfies the minimal conflicting combination `{shift, vehicle, range}`**. Relaxing a single rule frees `8` riders for shift, `18` for vehicle, or `5` for range — showing the root cause is an operational fleet shortage, not a dispatcher bug.

![Blocked Order UNSAT-Core Rule Breakdown](clips/fig06_blocked_unsat_core.png)

<video src="clips/part06_blocked_unsat_core.mp4" controls width="860"></video>

### 7. Complementary Algorithms: K-Means Elbow, TSP & Monte Carlo ETA

#### 7.1 K-Means Demand Hotspots & Elbow Curve (Homework 4)
Idle riders roam slowly toward the nearest of `k = 4` K-Means centroids computed from recent order locations (`43` points, converged in `5` iterations in the live Lab). To justify `k = 4`, a live elbow sweep over `200` Balikpapan demand points confirms steep inertia drops through `k = 4`, after which gains flatten:

| Clusters (`k`) | Final Inertia | Reduction vs Previous | Reading |
|---|---:|---:|---|
| `k = 1` | `537.5` | — | Large gain |
| `k = 2` | `271.7` | `-49%` | Large gain |
| `k = 3` | `186.4` | `-31%` | Large gain |
| **`k = 4`** | **`129.6`** | **`-30%`** | **Chosen elbow (used in live app)** |
| `k = 5` | `99.4` | `-23%` | Diminishing return |
| `k = 6` | `90.7` | `-9%` | Diminishing return |

#### 7.2 Multi-Stop TSP Lab (Homework 8)
Compares 8 real stops on the road-distance matrix: **Nearest Neighbor** lags behind optimal, while **NN + 2-opt** and **Simulated Annealing** match **Brute Force (optimal)**. Kept as a Lab teaching demo because live dispatch enforces 1 rider = 1 order.

#### 7.3 Monte Carlo ETA Distribution (Homework 11)
Runs **3,000 random traffic samples** on one live route:
- **Deterministic ETA:** `6.4 min` · **Mean:** `6.7 min` · **P90:** **`7.9 min`**
- Because jams delay trips more than free flow can speed them up, the distribution is right-skewed; promising **P90** keeps 9 out of 10 deliveries on time.

![K-Means Elbow Table & Live Lab](clips/fig07_kmeans_elbow.png)

![Monte Carlo ETA Live Lab & Histogram](clips/fig08_montecarlo_eta.png)

<video src="clips/part07_kmeans_tsp_mc.mp4" controls width="860"></video>

### 8. Live Stress-Test Scenarios (Rain, Shortage, Road Closure)

After warming up the city with baseline orders so the `Before / Now` comparison panel is populated, all three stress scenarios were tested live at `2×` speed:

| Scenario | Baseline (Before) | Live Active (Now) | Observed Behavior |
|---|---|---|---|
| **Heavy Rain** (`×1.35` road cost, `1.6×` demand) | Factor `1.46` (`49%` slow) | Factor **`1.96`** (**`82%`** slow) | Streets turn amber/red citywide; trips lengthen |
| **Rider Shortage** (`40%` riders fall sick) | `50` riders on duty | **`30`** riders on duty | Sick riders turn grey (off duty); normal demand clears, bursts block |
| **Road Closure** (`40×` city-centre jam, 60 min) | Factor `1.46` | Factor **`3.26`** (surge `×1.06`) | Red jam marker appears; A\* automatically detours around hub |

<video src="clips/part08_scenarios.mp4" controls width="860"></video>

![Live Scenarios Before vs Now Comparison](clips/fig09_scenarios_comparison.png)

### 9. Live Benchmarks, Real Python Source Code & Fleet Inspector

Because a single random trial can be noisy, the **Benchmark** tab runs seeded multi-trial experiments directly on the live graph and compares cleanly against our reference documentation (`Presentasi_ID.md` / `Report.md`):

| Benchmark | Live Website Run (Now) | Reference (`Presentasi_ID.md`) | Status |
|---|---|---|---|
| **Routers (200 random trips)** | Dijkstra `1512.8` · A\* `977.2` (**`65%`**) · Bidir `970.4` (**`64%`**) · **`0` mismatches** | A\* `65%` · Bidir `64%` · `0` mismatches | **MATCH** |
| **Dispatch (60 batches, 6×9)** | Greedy `10.80` vs Hungarian `9.97` · Avg **`-7.1%`** · Best **`-32%`** · `Never worse: true` | Avg `-6.7%` · Best `-32.7%` · `Never worse` | **MATCH** |
| **TSP (12 instances, 7 stops)** | NN **`4.01%`** · NN + 2-opt **`0.07%`** · SA **`0.00%`** (**`12/12`** optimal) | NN `3.94%` · 2-opt `0.02%` · SA `0.00%` | **MATCH** |

This part also inspects the **Algorithms** tab (displaying live syntax-highlighted Python fetched directly from `algorithms.py` via `/api/sources` so code and explanations never drift) and the **Riders** tab (tracking all 50 riders' vehicle, shift, live state, and assigned order).

![Live Benchmarks vs Reference Table](clips/fig10_benchmarks_comparison.png)

<video src="clips/part09_benchmarks_code.mp4" controls width="860"></video>

### 10. Summary, Honest Limitations & Conclusions

- **Verified correctness:** All **11 / 11 automated tests** (`tests/test_algorithms.py` + `tests/test_simulation.py`) pass, checking router optimality agreement, A\* node reduction, Hungarian optimality, K-Means monotonicity, hard rules, UNSAT-core minimalism, and continuous non-teleporting rider movement.
- **Honest limitations:**
  1. Traffic speeds and rush-hour curves are modeled assumptions rather than live GPS telemetry.
  2. All road edges are currently two-way (no one-way streets yet).
  3. Orders are sampled synthetically rather than replayed from historical demand logs.
  4. Live dispatch assigns one order per rider (multi-stop TSP remains a Lab teaching demo).
- **Future work:** Directed one-way road graphs, real historical demand datasets, and multi-order batched delivery using TSP heuristics.

![Final Summary & Conclusions Slide](clips/fig11_final_summary.png)

<video src="clips/part10_summary_conclusion.mp4" controls width="860"></video>
