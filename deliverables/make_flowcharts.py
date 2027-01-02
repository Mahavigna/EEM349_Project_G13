"""
make_flowcharts.py — Generate Publication-Grade Engineering Flowcharts (Separate from EEM349_Project_G13_Code/)
Outputs 3 high-DPI (300 DPI) standalone PNG diagrams matching the exact C-style code in EEM349_Project_G13_Code/:
  1. deliverables/flowchart_system_overview.png  (2-Level Parametric Architecture & Mode A / Mode B Flow)
  2. deliverables/flowchart_ga.png               (Exact Truncation GA Flowchart — algorithms.py :: run_ga)
  3. deliverables/flowchart_aco.png              (Exact Bit-Slot ACO Flowchart  — algorithms.py :: run_aco)
"""

import os
import matplotlib
if os.environ.get("HEADLESS", "1") == "1":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Microsoft Word classic black, white, and blue palette
WORD_BLUE = "#2F5597"
WORD_BLUE_DARK = "#1F3864"
WORD_BLUE_LIGHT = "#D9E2F3"
WORD_BLUE_TINT = "#EDF2F8"
WORD_BLACK = "#1A1A1A"
WORD_GRAY = "#404040"
WORD_WHITE = "#FFFFFF"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": WORD_BLACK,
    "savefig.facecolor": WORD_WHITE,
})


def _draw_box(ax, cx, cy, w, h, title, body="", fc=WORD_WHITE, ec=WORD_BLACK,
              title_color=WORD_BLACK, body_color=WORD_GRAY, lw=1.4, rounding=0.012,
              title_fs=10.5, body_fs=8.8):
    patch = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        boxstyle=f"round,pad=0.004,rounding_size={rounding}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3,
    )
    ax.add_patch(patch)
    if body:
        ax.text(cx, cy + h * 0.28, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, cy - h * 0.12, body, ha="center", va="center",
                fontsize=body_fs, color=body_color, linespacing=1.30, zorder=4)
    else:
        ax.text(cx, cy, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)


def _draw_terminator(ax, cx, cy, w, h, label, fc=WORD_BLUE_DARK, ec=WORD_BLACK, tc=WORD_WHITE, fs=10.2):
    patch = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        boxstyle=f"round,pad=0.006,rounding_size={h * 0.48}",
        facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=3,
    )
    ax.add_patch(patch)
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, zorder=4)


def _draw_diamond(ax, cx, cy, w, h, label, fc=WORD_BLUE_LIGHT, ec=WORD_BLUE_DARK, tc=WORD_BLACK, fs=9.4):
    verts = [(cx, cy + h / 2.0), (cx + w / 2.0, cy), (cx, cy - h / 2.0), (cx - w / 2.0, cy)]
    poly = Polygon(verts, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.5, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, linespacing=1.25, zorder=4)


def _arrow(ax, x1, y1, x2, y2, color=WORD_BLACK, lw=1.5, rad=0.0, ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.65,head_width=0.38",
            color=color, lw=lw, linestyle=ls,
            connectionstyle=f"arc3,rad={rad}",
        ),
        zorder=5,
    )


def _polyline_arrow(ax, pts, color=WORD_BLACK, lw=1.5, ls="-"):
    xs = [p[0] for p in pts[:-1]]
    ys = [p[1] for p in pts[:-1]]
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=4)
    _arrow(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, lw=lw, ls=ls)


# ===========================================================================
# Flowchart 1: End-to-End 2-Level System Architecture
# ===========================================================================
def build_system_overview():
    fig, ax = plt.subplots(figsize=(14.6, 8.6))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    ax.text(0.50, 0.962, "2-Level Parametric Generator Scheduling Architecture (GA vs. ACO)",
            ha="center", va="center", fontsize=14.5, fontweight="bold", color=WORD_BLACK)
    ax.text(0.50, 0.926, "Single Shared Physics Engine (uc_model.py) Tested Across Academic 40-Bit Benchmark & Real 132-Bit Peninsular Malaysia Grid",
            ha="center", va="center", fontsize=9.8, color=WORD_GRAY)

    # Section column headers
    for x, lbl, col in [
        (0.140, "1. DATA MODELS (2 MODES)", WORD_BLUE_DARK),
        (0.495, "2. SHARED 2-LEVEL EVALUATOR (uc_model.py)", WORD_BLACK),
        (0.860, "3. METAHEURISTIC SEARCH (algorithms.py)", WORD_BLUE_DARK),
    ]:
        ax.text(x, 0.875, lbl, ha="center", va="center", fontsize=9.6, fontweight="bold", color=col)

    # Left Column: Mode A & Mode B
    _draw_box(
        ax, 0.140, 0.725, 0.245, 0.215,
        "Mode A: model_kazarlis.py",
        "Academic Benchmark (Kazarlis 1996)\n"
        "• 10 Thermal Units (1,662 MW)\n"
        "• 40-bit space (2^40 = 1.10e12)\n"
        "• District X: DF=1.170, LF=75.3%\n"
        "• D_cut,i = 0 + 100 * q_i  [MW]\n"
        "• 1 day (24h), pure stdlib",
        fc=WORD_BLUE_TINT, ec=WORD_BLUE, title_color=WORD_BLUE_DARK, title_fs=9.6, body_fs=7.9,
    )
    _draw_box(
        ax, 0.140, 0.435, 0.245, 0.255,
        "Mode B: model_gso.py",
        "Real Peninsular Malaysia Grid\n"
        "• 33 TAAC 2024 Stations (28,382 MW)\n"
        "• + 22 LSS Solar (1,090 MW must-run)\n"
        "• 132-bit space (2^132 = 5.44e39)\n"
        "• 31 Real Days GSO Nov 2026 (744 h)\n"
        "• D_cut,i = 12,600 + 600 * q_i [MW]\n"
        "• Train: Low Sun + Peak Thu (2 days)",
        fc=WORD_BLUE_LIGHT, ec=WORD_BLUE_DARK, title_color=WORD_BLUE_DARK, title_fs=9.6, body_fs=7.8,
    )

    # Center Column: Shared 2-Level Evaluator
    _draw_box(
        ax, 0.495, 0.768, 0.295, 0.130,
        "Candidate 4-Bit Chromosome q[0..N-1]",
        "Fixed array of N unsigned 4-bit ints (0..15)\n"
        "Mapped ONCE per candidate to cut-in MW:\n"
        "D_cut,i = D_base + D_step * q_i  (fixed all 24h)",
        fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.5, body_fs=8.0,
    )
    _draw_box(
        ax, 0.495, 0.555, 0.295, 0.195,
        "Level 1: compute_daily_schedule()",
        "Inner Loop: for hour t = 0..23 (ZERO cost math)\n"
        "1. ON/OFF:  u_i(t) = u( D_net(t) - D_cut,i )\n"
        "2. Throttle: alpha(t) = clip((D_net - sum Pmin)/\n"
        "                       sum(Pmax - Pmin), 0, 1)\n"
        "3. Dispatch: G_i(t) = u_i[Pmin + alpha(Pmax-Pmin)]\n"
        "Output: commitment u_i(t) & power G_i(t)",
        fc=WORD_BLUE_TINT, ec=WORD_BLUE, title_color=WORD_BLUE_DARK, title_fs=9.5, body_fs=7.9,
    )
    _draw_box(
        ax, 0.495, 0.318, 0.295, 0.180,
        "Level 2: compute_daily_cost_rm()",
        "Takes (u_i, G_i) directly from Level 1:\n"
        "• Quadratic Fuel: a_i + b_i*G_i + c_i*G_i^2\n"
        "• Var. Maint (VOM*G) + Shift Labour (Lab*u)\n"
        "• Startup SU_i on OFF->ON transitions\n"
        "• Penalties: Blackout, 10% ResDef, Waste, Spill\n"
        "Output: Scalar Fitness C_RM (RM/day)",
        fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.5, body_fs=7.9,
    )

    # Right Column: Optimizers (GA & ACO + Random)
    _draw_box(
        ax, 0.860, 0.725, 0.245, 0.215,
        "Truncation GA (run_ga)",
        "Pairwise Blind Recombination\n"
        "• POP=100 x EPOCHS=50 (5,000 evals)\n"
        "• Cull bottom 80% -> Keep top 20\n"
        "• Distinct parents: rng.sample(20, 2)\n"
        "• 1-pt bitmask crossover (p=0.85)\n"
        "• Per-bit XOR mutation (0.10 / 0.025)",
        fc=WORD_BLUE_TINT, ec=WORD_BLUE, title_color=WORD_BLUE_DARK, title_fs=9.5, body_fs=7.9,
    )
    _draw_box(
        ax, 0.860, 0.455, 0.245, 0.235,
        "Bit-Slot ACO (run_aco)",
        "Parallel Per-Bit Probability Model\n"
        "• POP=100 x EPOCHS=50 (5,000 evals)\n"
        "• Weight tables w0[N][4], w1[N][4]\n"
        "• Sample all 4N bits: w1 / (w0 + w1)\n"
        "• Decay (1 - rho), floor TAU_MIN=0.05\n"
        "• Top 20 elites deposit Q / (C_RM + 1)\n"
        "• rho = 0.20 (Kazarlis) | 0.60 (GSO)",
        fc=WORD_BLUE_LIGHT, ec=WORD_BLUE_DARK, title_color=WORD_BLUE_DARK, title_fs=9.5, body_fs=7.9,
    )
    _draw_box(
        ax, 0.860, 0.255, 0.245, 0.088,
        "Baselines (Same Budget / Rules)",
        "Uniform Random (5,000 evals)\nAll-ON (q=0) & Manual Merit Order",
        fc=WORD_WHITE, ec=WORD_GRAY, title_color=WORD_BLACK, title_fs=8.9, body_fs=7.8,
    )

    # Bottom Validation Bar
    _draw_box(
        ax, 0.500, 0.095, 0.960, 0.115,
        "4. Multi-Core Experimental Harness (sweep.py)  -->  Independent Visualization (plots.py)",
        "50 Deterministic Seeds (0..49, cross-OS ProcessPoolExecutor)  |  Parameter Sensitivity Sweeps (GA p_mut & ACO rho)  |  "
        "31-Day Unseen Out-of-Sample Validation (744 h, Zero Re-Optimization)\n"
        "Exports: 15 Audited CSV Files + 24 Standalone Figures (kazarlis_fig1..9b, gso_fig1..11) — Zero External Metaheuristic Libraries",
        fc=WORD_BLUE_DARK, ec=WORD_BLACK, title_color=WORD_WHITE, body_color=WORD_BLUE_LIGHT, title_fs=9.6, body_fs=8.2,
    )

    lbl_bg = dict(facecolor=WORD_WHITE, edgecolor="none", pad=1.5)

    # Arrows: Mode A / Mode B -> Level 1
    _polyline_arrow(ax, [(0.268, 0.725), (0.305, 0.725), (0.305, 0.595), (0.342, 0.595)], color=WORD_BLUE)
    _polyline_arrow(ax, [(0.268, 0.435), (0.305, 0.435), (0.305, 0.515), (0.342, 0.515)], color=WORD_BLUE_DARK)
    ax.text(0.305, 0.652, "GridModel\nstruct", fontsize=7.5, fontweight="bold", color=WORD_BLACK,
            ha="center", va="center", bbox=lbl_bg, zorder=6)

    # Arrows: Chromosome -> Level 1 -> Level 2
    _arrow(ax, 0.495, 0.698, 0.495, 0.659, color=WORD_BLACK, lw=1.7)
    _arrow(ax, 0.495, 0.452, 0.495, 0.415, color=WORD_BLACK, lw=1.7)

    # Arrows: Level 2 -> Optimizers (Fitness feedback)
    _polyline_arrow(ax, [(0.648, 0.318), (0.706, 0.318), (0.706, 0.670), (0.731, 0.670)], color=WORD_BLACK, lw=1.6)
    _polyline_arrow(ax, [(0.706, 0.455), (0.731, 0.455)], color=WORD_BLACK, lw=1.6)
    ax.text(0.706, 0.375, "C_RM\n(RM/d)", fontsize=7.6, fontweight="bold", color=WORD_BLACK,
    ha="center", va="center", bbox=lbl_bg, zorder=6)
    # Arrows: Optimizers -> Candidate Chromosome (Next epoch proposal)
    _polyline_arrow(ax, [(0.731, 0.785), (0.649, 0.785)], color=WORD_BLUE, lw=1.6)
    _polyline_arrow(ax, [(0.731, 0.540), (0.680, 0.540), (0.680, 0.748), (0.649, 0.748)], color=WORD_BLUE_DARK, lw=1.6)
    ax.text(0.690, 0.818, "q[0..N-1]\n(50 epochs)", fontsize=7.5, fontweight="bold", color=WORD_BLUE_DARK,
    ha="center", va="center", bbox=lbl_bg, zorder=6)
    # Arrow down to Bottom Validation Bar
    _arrow(ax, 0.495, 0.222, 0.495, 0.160, color=WORD_BLACK, lw=1.8)
    ax.text(0.506, 0.191, "Winning q* per seed (50 seeds)", fontsize=7.9, fontweight="bold", color=WORD_BLACK, ha="left", va="center")
    out_path = os.path.join(OUT_DIR, "flowchart_system_overview.png")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved -> {out_path}")

# ===========================================================================
# Flowchart 2: Truncation Genetic Algorithm (run_ga)
# ===========================================================================
def build_ga_flowchart():
    pink = "#C2185B"
    pink_dark = "#880E4F"
    pink_light = "#F8BBD0"
    pink_tint = "#FCE4EC"

    fig, ax = plt.subplots(figsize=(9.6, 12.8))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")
    ax.text(0.50, 0.970, "Truncation Genetic Algorithm Flowchart (algorithms.py :: run_ga)",
            ha="center", va="center", fontsize=12.8, fontweight="bold", color=pink_dark)
    ax.text(0.50, 0.942, "Direct 4-Bit Integer Matrix population[100][N]  |  Budget: 100 x 50 = 5,000 Evals  |  80% Cull (Keep Top 20)",
            ha="center", va="center", fontsize=8.8, color=WORD_GRAY)
    cx = 0.44
    bw = 0.62

    # 0. Start
    _draw_terminator(ax, cx, 0.892, 0.44, 0.046, "START: run_ga(seed, grid, p_mut)", fc=pink, ec=WORD_BLACK)

    # 1. Initialize
    _draw_box(
        ax, cx, 0.796, bw, 0.076,
        "1. Initialize Random 4-Bit Population",
        "rng = random.Random(seed);  epoch = 0;  best_cost = +inf\n"
        "Allocate population[100][N]: each gene q[i] = rng.randint(0, 15)  (0b0000..0b1111)",
        fc=pink_tint, ec=pink, title_color=pink_dark, title_fs=9.6, body_fs=8.1,
    )

    # 2. Evaluate
    _draw_box(
        ax, cx, 0.672, bw, 0.092,
        "2. Evaluate All 100 Chromosomes (uc_model.py)",
        "For p = 0..99:  cost = evaluate_integer_chromosome_rm(population[p], grid)\n"
        "  • Map q[0..N-1] -> fixed cut-in MW  (D_cut,i = D_base + D_step * q_i)\n"
        "  • Level 1 schedule (u_i, alpha, G_i) -> Level 2 monolithic RM/day cost",
        fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.6, body_fs=8.0,
    )

    # 3. Sort & Best
    _draw_box(
        ax, cx, 0.554, bw, 0.068,
        "3. Sort Cheapest First & Record Best-So-Far",
        "Sort scored_population ascending by RM/day (get_pair_cost)\n"
        "Update (best_cost, best_chromosome) if improved; append to best_cost_history",
        fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.6, body_fs=8.1,
    )

    # 4. Termination Diamond
    _draw_diamond(
        ax, cx, 0.436, 0.38, 0.090,
        "epoch == EPOCHS - 1 ?\n(50 epochs / 5,000 evals)",
        fc=pink_light, ec=pink_dark, tc=WORD_BLACK, fs=8.8,
    )

    # Terminal Return on the right
    _draw_terminator(
        ax, 0.855, 0.436, 0.255, 0.068,
        "RETURN\nbest_chromosome,\nbest_cost, history",
        fc=pink_dark, ec=WORD_BLACK, tc=WORD_WHITE, fs=8.4,
    )

    # 5. Truncation Cull
    _draw_box(
        ax, cx, 0.314, bw, 0.068,
        "4. Truncation Selection — Cull Bottom 80% (Elitism)",
        "Discard worst 80 chromosomes; retain top GA_KEEP_TOP = 20 survivors\n"
        "Copy all 20 survivors unchanged into next_population[0..19]",
        fc=pink_tint, ec=pink, title_color=pink_dark, title_fs=9.6, body_fs=8.1,
    )

    # 6. Crossover
    _draw_box(
        ax, cx, 0.194, bw, 0.094,
        "5. Breed 80 Children — Single-Point Bitmask Crossover",
        "Repeat until len(next_population) == 100:\n"
        "  • Pick 2 DISTINCT parents via rng.sample(survivors, 2)  (prevents self-mating)\n"
        "  • If rng.random() < 0.85: random bit_cut -> split at station=cut//4, offset=cut%4\n"
        "    boundary gene = (p1[s] & high_mask) | (p2[s] & low_mask); else clone p1",
        fc=pink_light, ec=pink_dark, title_color=pink_dark, title_fs=9.5, body_fs=7.9,
    )

    # 7. Mutation
    _draw_box(
        ax, cx, 0.068, bw, 0.082,
        "6. Independent Per-Bit XOR Mutation & Advance Generation",
        "For station i = 0..N-1 and bit = 0..3:\n"
        "  • If rng.random() < p_mut  (0.10 Kazarlis | 0.025 GSO):  child[i] ^= (1 << bit)\n"
        "Append child -> next_population;  set population = next_population;  epoch += 1",
        fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.5, body_fs=8.0,
    )

    # Vertical Arrows
    _arrow(ax, cx, 0.863, cx, 0.839, color=WORD_BLACK)
    _arrow(ax, cx, 0.753, cx, 0.723, color=WORD_BLACK)
    _arrow(ax, cx, 0.621, cx, 0.593, color=WORD_BLACK)
    _arrow(ax, cx, 0.515, cx, 0.483, color=WORD_BLACK)
    _arrow(ax, cx, 0.389, cx, 0.353, color=WORD_BLACK)
    _arrow(ax, cx, 0.275, cx, 0.246, color=WORD_BLACK)
    _arrow(ax, cx, 0.142, cx, 0.114, color=WORD_BLACK)

    # YES branch to Return
    _arrow(ax, cx + 0.19, 0.436, 0.720, 0.436, color=pink_dark, lw=1.7)
    ax.text(0.672, 0.453, "YES", fontsize=8.8, fontweight="bold", color=pink_dark, ha="center")
    ax.text(cx + 0.028, 0.374, "NO", fontsize=8.8, fontweight="bold", color=WORD_BLACK, ha="left")

    # Loop-back rail on left
    _polyline_arrow(
        ax,
        [(cx - bw / 2.0 - 0.005, 0.068), (0.045, 0.068), (0.045, 0.672), (cx - bw / 2.0 - 0.005, 0.672)],
        color=pink, lw=1.7,
    )

    ax.text(0.026, 0.370, "Next Generation (epoch = 1 .. 49)", fontsize=8.8, fontweight="bold",
            color=pink_dark, rotation=90, ha="center", va="center")
    out_path = os.path.join(OUT_DIR, "flowchart_ga.png")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved -> {out_path}")

# ===========================================================================
# Flowchart 3: Bit-Slot Ant Colony Optimization (run_aco)
# ===========================================================================

def build_aco_flowchart():
    fig, ax = plt.subplots(figsize=(9.6, 12.8))
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")
    ax.text(0.50, 0.970, "Bit-Slot Ant Colony Optimization Flowchart (algorithms.py :: run_aco)",
    ha="center", va="center", fontsize=12.6, fontweight="bold", color=WORD_BLUE_DARK)
    ax.text(0.50, 0.942, "Per-Bit Pheromone Tables w0[N][4], w1[N][4]  |  Budget: 100 x 50 = 5,000 Evals  |  Top 20% Elite Deposit",
    ha="center", va="center", fontsize=8.8, color=WORD_GRAY)
    cx = 0.44
    bw = 0.62
    # 0. Start
    _draw_terminator(ax, cx, 0.892, 0.44, 0.046, "START: run_aco(seed, grid, rho)", fc=WORD_BLUE, ec=WORD_BLACK)
    # 1. Initialize Weight Tables
    _draw_box(
    ax, cx, 0.796, bw, 0.076,
    "1. Initialize Per-Bit Pheromone Weight Tables",
    "rng = random.Random(seed);  epoch = 0;  best_cost = +inf\n"
    "Set weight_zero[N][4] = 1.0 and weight_one[N][4] = 1.0  (initial P(bit=1) = 0.50)",
    fc=WORD_BLUE_TINT, ec=WORD_BLUE, title_color=WORD_BLUE_DARK, title_fs=9.6, body_fs=8.1,
    )
    # 2. Construct Candidates
    _draw_box(
    ax, cx, 0.674, bw, 0.090,
    "2. Sample 100 Fresh Candidates (Bitwise OR Construction)",
    "For p = 0..99, station i = 0..N-1, bit k = 0..3:\n"
    "  • prob_one = w1[i][k] / (w0[i][k] + w1[i][k])\n"
    "  • If rng.random() < prob_one:  gene_word |= (1 << k)   ->  chromosome[i] = gene_word",
    fc=WORD_BLUE_LIGHT, ec=WORD_BLUE_DARK, title_color=WORD_BLUE_DARK, title_fs=9.5, body_fs=8.0,
    )
    # 3. Evaluate & Sort
    _draw_box(
    ax, cx, 0.548, bw, 0.088,
    "3. Evaluate All 100 Ants & Sort Cheapest First (uc_model.py)",
    "For p = 0..99:  cost = evaluate_integer_chromosome_rm(chromosome, grid)\n"
    "Sort candidates ascending by RM/day (get_pair_cost)\n"
    "Update (best_cost, best_chromosome) if improved; append to best_cost_history",
    fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.5, body_fs=8.0,
    )
    # 4. Termination Diamond
    _draw_diamond(
    ax, cx, 0.422, 0.38, 0.090,
    "epoch == EPOCHS - 1 ?\n(50 epochs / 5,000 evals)",
    fc=WORD_BLUE_LIGHT, ec=WORD_BLUE_DARK, tc=WORD_BLACK, fs=8.8,
    )
    # Terminal Return on the right
    _draw_terminator(
    ax, 0.855, 0.422, 0.255, 0.068,
    "RETURN\nbest_chromosome,\nbest_cost, history",
    fc=WORD_BLUE_DARK, ec=WORD_BLACK, tc=WORD_WHITE, fs=8.4,
    )
    # 5. Evaporation + Floor
    _draw_box(
    ax, cx, 0.288, bw, 0.084,
    "4. Pheromone Decay (Evaporation) & Exploration Floor",
    "For every station i = 0..N-1 and bit k = 0..3:\n"
    "  • w0[i][k] = max(TAU_MIN, (1 - rho) * w0[i][k])   (TAU_MIN = 0.05 floor)\n"
    "  • w1[i][k] = max(TAU_MIN, (1 - rho) * w1[i][k])   (rho = 0.20 Kazarlis | 0.60 GSO)",
    fc=WORD_WHITE, ec=WORD_BLACK, title_color=WORD_BLACK, title_fs=9.5, body_fs=8.0,
    )
    # 6. Elite Deposit
    _draw_box(
    ax, cx, 0.125, bw, 0.118,
    "5. Parallel Elite Bit-Slot Deposit (Top 20% Only) & Advance",
    "Discard bottom 80 candidates. For top k = 0..19 elites:\n"
    "  • deposit = Q / (cost + 1.0)    (Q = 1e6 Kazarlis | 1e8 GSO)\n"
    "  • For station i = 0..N-1 and bit b = 0..3: test ((gene_word >> b) & 1)\n"
    "  • If bit == 1: w1[i][b] += deposit;  else: w0[i][b] += deposit\n"
    "Increment epoch += 1  (all 4N bit probabilities updated in parallel)",
    fc=WORD_BLUE_TINT, ec=WORD_BLUE, title_color=WORD_BLUE_DARK, title_fs=9.5, body_fs=8.0,
    )
    # Vertical Arrows
    _arrow(ax, cx, 0.863, cx, 0.839, color=WORD_BLACK)
    _arrow(ax, cx, 0.753, cx, 0.724, color=WORD_BLACK)
    _arrow(ax, cx, 0.624, cx, 0.597, color=WORD_BLACK)
    _arrow(ax, cx, 0.499, cx, 0.469, color=WORD_BLACK)
    _arrow(ax, cx, 0.375, cx, 0.335, color=WORD_BLACK)
    _arrow(ax, cx, 0.241, cx, 0.189, color=WORD_BLACK)
    # YES branch to Return
    _arrow(ax, cx + 0.19, 0.422, 0.720, 0.422, color=WORD_BLUE_DARK, lw=1.7)
    ax.text(0.672, 0.439, "YES", fontsize=8.8, fontweight="bold", color=WORD_BLUE_DARK, ha="center")
    ax.text(cx + 0.028, 0.358, "NO", fontsize=8.8, fontweight="bold", color=WORD_BLACK, ha="left")
    # Loop-back rail on left
    _polyline_arrow(ax, [(cx - bw / 2.0 - 0.005, 0.125), (0.045, 0.125), (0.045, 0.674), (cx - bw / 2.0 - 0.005, 0.674)],
    color=WORD_BLUE, lw=1.7)
    ax.text(0.026, 0.400, "Next Epoch (epoch = 1 .. 49)", fontsize=8.8, fontweight="bold",
    color=WORD_BLUE_DARK, rotation=90, ha="center", va="center")
    out_path = os.path.join(OUT_DIR, "flowchart_aco.png")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Saved -> {out_path}")

if __name__ == "__main__":
    build_system_overview()
    build_ga_flowchart()
    build_aco_flowchart()