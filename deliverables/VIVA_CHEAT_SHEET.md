# EEM349 Viva & Demo Cheat Sheet
**Project**: Demand-Driven Parametric Generator Scheduling (GA vs. ACO) — Academic Benchmark & Real Peninsular Malaysia Grid  
**Assessment**: Table 2 — Individual Demonstration, Viva & Presentation (10 min; 10% of course grade: 30% Working Demo, 40% Algorithm/Code Understanding, 30% Presentation & Q&A)

---

## 1. The 30-Second Core Pitch (Say This First)
> "Classical Unit Commitment optimizes a giant $N \times 24$ binary timetable (`240` bits for 10 units, `792` bits for 33 stations) that only works for one fixed day. Instead, we parameterize each generator $i$ with a single 4-bit cut-in demand threshold $q_i \in \{0..15\} \to D_{\text{cut},i}$ (`40` bits / `132` bits). In Level 1 (`compute_daily_schedule`), comparing hourly net demand against $D_{\text{cut},i}$ gives ON/OFF commitment $u_i(t)$, and a closed-form throttle $\alpha(t)$ dispatches online units to meet demand. Level 2 (`compute_daily_cost_rm`) sums 24-hour quadratic fuel, maintenance, labour, startup, and guardrail penalties into one daily RM cost. Under the exact same 5,000-evaluation budget across 50 seeds, GA and ACO tie on the 40-bit academic benchmark (GA wins `28/50`), but scaling to the 132-bit real Peninsular Malaysia grid flips the result decisively: ACO wins `47/50` seeds, beats the manual baseline on `50/50` seeds, and generalizes with `31/31` zero-blackout days across an entire unseen month."

---

## 2. Where Everything Lives in Code (`EEM349_Project_G13_Code/`) — For Criterion 2 (40%)

| File | Role | Libraries Used | Key Functions You Wrote From Scratch |
|---|---|---|---|
| `uc_model.py` | Shared 2-level power-system engine | **Stdlib only** (`os`, `dataclasses`) | `compute_daily_schedule` (Level 1: $u_i, \alpha, G_i$), `compute_daily_cost_rm` (Level 2: RM + penalties), `simulate_day`, `evaluate_integer_chromosome_rm` |
| `model_kazarlis.py` | Mode A data (10-unit Kazarlis 1996 + District X) | **Stdlib only** | `KAZARLIS_GENERATOR_TABLE`, `KAZARLIS_HOURLY_DEMAND_MW`, `load_kazarlis_grid` |
| `model_gso.py` | Mode B data (33 real Malaysia stations + 31d telemetry) | `pandas` (**CSV reading/grouping only**) | RP4 tariff constants, `MALAYSIA_PLANT_CLASS_PARAMETERS`, `_classify_station`, `load_gso_grid`, `actual_gso_operating_cost_rm` |
| `algorithms.py` | All 3 search algorithms (C-style bitmasks) | **Stdlib only** (`random`, `time`) | `run_random`, `run_ga` (80% cull, distinct parents, 1-pt `&/|`, XOR `^=`), `run_aco` (bitwise OR `|=`, decay `1-rho`, top-20 deposit `(word>>b)&1`) |
| `sweep.py` | Baselines, 50-seed parallel runner, sweeps, CSVs | **Stdlib only** (`concurrent.futures`, `csv`, `math`) | `get_manual_baseline`, `run_scenario_sweep`, `run_multi_seed`, `run_param_sweeps`, `init_worker` |
| `plots.py` | Standalone figure generator (0 local imports) | `numpy`, `matplotlib` (**plotting only**) | `plot_convergence`, `plot_boxplot`, `plot_param_study`, `plot_alpha_dispatch`, `plot_model_equations`, `plot_chromosomes`, `plot_all` |
| `main.py` | One-shot CLI selector | **Stdlib only** (`argparse`, `time`) | `run_mode`, `main` (`--mode kazarlis|gso|both`, `--seeds`, `--plot-only`) |

**Key Viva Point**: **Zero external metaheuristic libraries** (no DEAP, PySwarms, or Mealpy). `pandas` is used *only* to load/aggregate the 3 GSO CSVs in `model_gso.py`, and `matplotlib`/`numpy` are used *only* in `plots.py`. Every bitmask operator, selection step, pheromone update, and physics/cost equation is written from scratch in plain C-style Python.

---

## 3. Exact Verified Numbers Cheat Table (50 Seeds `0..49`, `POP=100 × EPOCHS=50 = 5,000` Evals)

| Metric | Mode A: `kazarlis` (10 Units, 40 Bits) | Mode B: `gso` (33 Real Stations, 132 Bits) |
|---|---|---|
| **Search Space** | $2^{40} = 1.10 \times 10^{12}$ | $2^{132} = 5.44 \times 10^{39}$ |
| **Cut-In Formula** | $D_{\text{cut},i} = 0 + 100\,q_i$ (`0..1,500 MW`) | $D_{\text{cut},i} = 12{,}600 + 600\,q_i$ (`12.6..21.6 GW`, `q=15` OFF) |
| **Grid Factors** | $DF=1.170,\; LF=75.28\%,\; UF=90.25\%$ | $DF=1.189,\; LF=82.77\%$ (Peak $86.82\%$), $UF=76.27\%$ |
| **All-ON Baseline** | `RM 1,350.23k/d` (`10,078 MWh` waste) | `RM 136.32M/d` (Peak `150.00M`, `201.0 GWh` waste) |
| **Manual Baseline** | `RM 1,073.34k/d` (`1,847 MWh` waste) | `RM 96.80M/d` (Peak `103.61M`, `23.2 GWh` waste) |
| **Random (50-Seed Mean ± Std)** | `RM 1,085.91k ± 11.15k` | `RM 912.36M ± 184.91M` (fails in $2^{132}$) |
| **GA (Tuned Mean ± Std)** | `p_mut=0.10`: `RM 1,040.44k ± 5.45k` (Best **`1,032.66k`**) | `p_mut=0.025`: `RM 96.64M ± 1.32M` (Best `94.64M`) |
| **ACO (Tuned Mean ± Std)** | `rho=0.20`: `RM 1,040.42k ± 5.95k` (Best `1,032.75k`) | `rho=0.60`: **`RM 94.40M ± 0.73M`** (Best **`92.83M`**, Worst `96.26M`) |
| **Head-to-Head Wins** | **GA `28/50`** vs. ACO `22/50` (`0.001%` mean gap) | **ACO `47/50`** vs. GA `3/50` (`50/50` ACO beat Manual) |
| **Convergence Milestones** | GA leads at Ep 10 (`1,067.4k` vs `1,070.9k`); tie at Ep 50 | ACO escapes blackouts by **Ep 7** (`115.1M` vs GA `238.4M`); ACO beats Manual by **Ep 25** (`96.77M`) vs GA **Ep 49** (`96.72M`) |
| **Best-of-50 Validation** | Waste **−83.7%** (`10,078 → 1,644 MWh`); mean $\alpha$: `56.4% → 79.9%` | Peak waste **−95.0%** (`201.0 → 10.0 GWh`); **31/31 zero-blackout days**; 31d op `RM 96.62M/d` vs Actual GSO `RM 96.86M/d` (**0.25% gap**); mean $\alpha$: `44.9% → 82.5%` |

---

## 4. Top 15 Tough Viva Questions & Direct 2-Sentence Answers

### Q1. Why use 4-bit cut-in thresholds instead of a standard $N \times 24$ binary ON/OFF matrix?
A standard $N \times 24$ matrix requires `240` bits (10 units) or `792` bits (33 stations) and only produces a static lookup timetable for one specific day. Encoding one 4-bit demand cut-in threshold $D_{\text{cut},i}$ per station cuts dimensionality by **6×** (`40` / `132` bits) and turns the chromosome into a **reusable demand-driven control rule** that runs across all 31 real days without re-optimizing.

### Q2. Do GA and ACO run inside every 1-hour block?
No. One candidate chromosome `q[0..N-1]` fixes all $N$ cut-in thresholds for the entire 24-hour day, and the `for hour in range(24):` loop runs **inside** the fitness evaluator (`uc_model.py :: compute_daily_schedule` $\to$ `compute_daily_cost_rm`), returning one scalar RM/day back to GA or ACO.

### Q3. Isn't $\alpha(t)$ circular — how do you compute $\alpha(t)$ before scheduling?
It isn't circular because commitment happens **first** using only the threshold comparison $u_i(t) = u(D_{\text{net}}(t) - D_{\text{cut},i})$. Once the online subset for hour $t$ is known, $\alpha(t) = \text{clip}\big(\frac{D_{\text{net}}(t) - \sum u_i P_{\min,i}}{\sum u_i(P_{\max,i} - P_{\min,i})}, 0, 1\big)$ is a closed-form fleet-wide throttle that makes $\sum G_i(t) = D_{\text{net}}(t)$ in $O(N)$ time.

### Q4. Why does `gso` mode use $D_{\text{cut},i} = 12{,}600 + 600\,q_i$ instead of starting at `0 MW`?
Peninsular Malaysia's real 31-day net demand never drops below `12,698 MW` and peaks at `21,509 MW`. Starting the 4-bit scale at `0 MW` would waste 9 of the 16 binary codes (`0..8`) below minimum night load; bracketing `[12,600 .. 21,600 MW]` increases resolution by **2.4×** (`600 MW` vs. `1,440 MW`), making `q=0` always-ON baseload and `q=15` always-OFF cold standby.

### Q5. Where does the quadratic fuel equation $a_i + b_i^{\text{fuel}}G_i(t) + c_i G_i(t)^2$ come from?
It is the standard power-engineering convex thermal fuel curve from **Vaisakh & Srinivas (2011) Eq. (1) & Table 2** and **Sarjiya et al. (2015) Eq. (1)–(2)**, originally from **Kazarlis et al. (1996)**. In `kazarlis` mode, $(a_i, b_i, c_i, \text{SU}_i)$ are copied verbatim from Table 2; in `gso` mode, `b_fuel` comes from Malaysian ST heat rates × Single Buyer RP4 coal/gas tariffs (`RM 19.14`, `35.00`, `46.00/mmBTU`) with a small convex thermal proxy `c_i = 0.004 * b_fuel / P_max` (`0` for Hydro).

### Q6. Why do GA and ACO tie on 40 bits (`kazarlis`), yet ACO crushes GA `47/50` on 132 bits (`gso`)?
Because the station cut-in problem is weakly coupled across stations, and **Bit-Slot ACO updates all `132` bit probabilities in parallel** from all 20 elites every epoch — combining good coal, CCGT, and peaker bits from *different* winners simultaneously. **GA has no probability table**: single-point crossover only slices at **one** random bit cut per child between two parents, causing linkage disruption across 33 stations, while increasing `p_mut` destroys already-solved baseload units.

### Q7. Is ACO deterministic while GA is random?
No — **both are stochastic** (`run_aco` still samples each bit via `if rng.random() < prob_one:`). The difference is **how information passes between epochs**: ACO maintains an explicit per-bit probability model (`w0[N][4], w1[N][4]`), whereas GA only performs pairwise blind crossover and uniform random bit flips on raw survivor arrays.

### Q8. How did you ensure a fair comparison between GA and ACO?
Identical search encoding (native 4-bit integers `0..15`), identical fitness function (`evaluate_integer_chromosome_rm`), identical evaluation budget (`100 × 50 = 5,000` evals), identical selection pressure (**20% vs. 20%**: GA retains top 20 survivors after 80% cull; ACO deposits from top 20 elites), identical 50 deterministic seeds (`0..49`), and both tuned via parameter sweeps (`p_mut` and `rho`).

### Q9. Why did GA need `p_mut = 0.10` in `kazarlis` but `0.025` in `gso`?
Because mutation is per bit, so expected flips per child equal $p_{\text{mut}} \times L_{\text{bits}}$. On `40` bits, `0.10 × 40 = 4.0` flips/child; on `132` bits, `0.025 × 132 = 3.3` flips/child — keeping roughly `3–4` flips/child! Keeping `p_mut = 0.10` on `132` bits flips `13.2` bits per child and wrecks convergence (`RM 103.0M` vs. `96.64M`).

### Q10. Why did ACO prefer higher evaporation `rho = 0.60` in `gso` vs. `0.20` in `kazarlis`?
In `gso` (`2^132`), early epochs (`1..5`) contain massive blackout-penalty solutions (`RM 1.8B`). Higher evaporation (`rho = 0.60`) rapidly flushes out early bad pheromone deposits so the weight table locks quickly onto the feasible basin (escaping blackouts by Epoch 7), while `TAU_MIN = 0.05` prevents any bit probability from collapsing permanently to `0` or `1`.

### Q11. Why train `gso` on only 2 days instead of all 31 days?
Evaluating all 31 days inside 5,000 evaluations × 50 seeds would be `15.5×` slower and would leak test data. Training only on the real **boundary envelope** (`2026-11-08` minimum Sunday + `2026-11-12` maximum Thursday) brackets the entire month's net demand swing while leaving **29 unseen days** for true out-of-sample generalization testing (`31/31` zero-blackout days!).

### Q12. Why did you fix parent selection with `rng.sample(survivors, 2)`?
Using `rng.choice(survivors)` twice allows `parent_1 == parent_2` (self-mating / inbreeding), which turns crossover into a no-op clone and wastes evaluations. `rng.sample(survivors, 2)` guarantees two distinct parents for every child.

### Q13. How does your multi-core `ProcessPoolExecutor` keep results reproducible across Linux, Windows, and macOS?
Each worker receives a fixed integer `seed` (`0..49`) and creates its own isolated `random.Random(seed)` instance — never touching Python's global `random` state. Combined with top-level picklable worker functions (`init_worker`, `execute_worker_job`) and Windows' `61`-worker cap, serial and multi-core runs produce bit-for-bit identical results.

### Q14. What are the real engineering limitations compared to TNB / Single Buyer's commercial PLEXOS MILP?
Our model omits inter-hour thermal minimum up/down time locks, MW/h ramp-rate limits, hot-vs-cold startup cooling curves, AC transmission network constraints, and exact $\lambda$-iteration economic dispatch (using uniform $\alpha(t)$ instead). Also, GA and ACO are stochastic metaheuristics with no mathematical global optimality certificate — though our Best ACO operating cost (`RM 96.62M/d`) lands within **0.25%** of Actual GSO's estimated operating cost (`RM 96.86M/d`).

### Q15. How did you use AI tools, and what parts are yours?
State transparently per Rubric §4.2: we designed the 2-level demand-threshold formulation, 4-bit gene representation, Malaysian GSO/TAAC dataset integration, 80% truncation / 20% elite experimental protocol, and scaling analysis; AI assistance was used for Python refactoring, matplotlib plotting boilerplate, and documentation formatting, and we audited every equation and C-style loop line by line.

---

## 5. 3–5 Minute Demo Video Script (PO5 Compulsory Evidence)

**Checklist before recording**:
- [ ] Show your **Group Number (`EEM349_Project_G13`)** clearly on screen in the first 5 seconds (slide 1 or terminal banner).
- [ ] Record at 1080p, readable terminal font (`>= 14 pt`), 3:30–4:45 total runtime, save as `EEM349_Project_G13_Demo.mp4`.

| Timestamp | On Screen | Exact Command / Action & What to Narrate |
|---|---|---|
| **0:00 – 0:25** | Title slide (`EEM349_Project_G13`) + `EEM349_Project_G13_Code/` folder tree | State project title, group number, and clean 7-file C-style structure (`uc_model.py`, `model_kazarlis.py`, `model_gso.py`, `algorithms.py`, `sweep.py`, `plots.py`, `main.py`). |
| **0:25 – 1:45** | Terminal running live optimization | Run: `python3 EEM349_Project_G13_Code/main.py --mode both --seeds 1` (takes ~10–15 s on 12 cores). Point out: (1) Grid audit & measured `DF/LF/UF`, (2) Manual baseline sweep, (3) Live multi-seed GA vs. ACO table, (4) Live parallel parameter sweep progress/ETA bar, (5) Standalone PNG generation. |
| **1:45 – 2:30** | Quick peek at `algorithms.py` & `uc_model.py` | Show `run_ga` (80% cull + bitmask `&/|/^`), `run_aco` (`w0/w1` + `Q/(cost+1)`), and `compute_daily_schedule` $\to$ `compute_daily_cost_rm` — highlight zero external metaheuristic libraries. |
| **2:30 – 3:40** | Open pre-generated **50-seed** key figures (`EEM349_Project_G13_Code/`) | Walk through: (1) `kazarlis_fig1_convergence.png` vs `gso_fig1_convergence.png` (40-bit tie vs 132-bit ACO dominance), (2) `gso_fig3` & `gso_fig4` (parameter tuning optima), (3) `gso_fig5b_alpha_dispatch.png` & `gso_fig9b_chromosomes.png` (decoded 132-bit schedule + $\alpha(t)$). |
| **3:40 – 4:20** | Open `gso_fig10_fuel_mix_vs_gso.png` & `gso_fig11_31day_validation.png` | Conclude with real-world validation: Best ACO achieves `31/31` zero-blackout days, cuts peak waste `−95.0%`, and tracks Actual GSO operating cost within `0.25%`. |
