"""Computational experiments on Random Geometric Graphs and Erdos-Renyi graphs.

Covers:
    1. Connectivity threshold sweep vs p* = ln(n)/n (and RGG critical radius r*).
    2. Giant component (percolation) curve |C_max| / n vs radius r.
    3. Expected degree vs (n - 1) * pi * r^2 / Area (demonstrating boundary effect).
    4. Empirical degree distribution vs Binomial(n - 1, p) and Poisson(lambda).
    5. Temporal evolution of |E|, component count, and average degree.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.algorithms import connected_components
from src.graph_core import build_erdos_renyi_graph, build_proximity_graph
from src.particles import ParticleSystem, generate_particles


@dataclass(frozen=True)
class ThresholdSweepResult:
    """Results of a connectivity-threshold sweep."""

    params: np.ndarray
    connected_prob: np.ndarray
    theoretical_threshold: float


def theoretical_er_threshold(n: int) -> float:
    """Return Erdos-Renyi connectivity threshold p* = ln(n) / n."""
    if n <= 1:
        return 0.0
    return math.log(n) / n


def theoretical_rgg_radius_threshold(n: int, width: float = 100.0, height: float = 100.0) -> float:
    """Return approximate RGG connectivity threshold r* = sqrt(Area * ln(n) / (pi * n))."""
    if n <= 1:
        return 0.0
    area = width * height
    return math.sqrt(area * math.log(n) / (math.pi * n))


def run_er_connectivity_sweep(
    n: int = 80,
    p_values: np.ndarray | None = None,
    trials: int = 40,
    seed: int = 42,
) -> ThresholdSweepResult:
    """Estimate P(G(n, p) is connected) across p_values and compare to p* = ln(n)/n."""
    if p_values is None:
        p_star = theoretical_er_threshold(n)
        p_values = np.linspace(max(0.0, 0.2 * p_star), min(1.0, 2.5 * p_star), 15)

    rng = np.random.default_rng(seed)
    probs = np.zeros(len(p_values), dtype=np.float64)

    for idx, p in enumerate(p_values):
        connected_count = 0
        for _ in range(trials):
            g = build_erdos_renyi_graph(n, float(p), rng=rng)
            if len(connected_components(g)) == 1:
                connected_count += 1
        probs[idx] = connected_count / trials

    return ThresholdSweepResult(
        params=np.asarray(p_values, dtype=np.float64),
        connected_prob=probs,
        theoretical_threshold=theoretical_er_threshold(n),
    )


def run_rgg_connectivity_and_percolation(
    n: int = 80,
    radii: np.ndarray | None = None,
    trials: int = 30,
    width: float = 100.0,
    height: float = 100.0,
    seed: int = 42,
) -> dict[str, np.ndarray | float]:
    """Sweep radius r to measure P(connected), giant component fraction, and mean degree."""
    if radii is None:
        r_star = theoretical_rgg_radius_threshold(n, width, height)
        radii = np.linspace(2.0, max(35.0, 1.8 * r_star), 16)

    rng = np.random.default_rng(seed)
    area = width * height
    conn_prob = np.zeros(len(radii), dtype=np.float64)
    giant_frac = np.zeros(len(radii), dtype=np.float64)
    measured_deg = np.zeros(len(radii), dtype=np.float64)
    theoretical_deg = (n - 1) * math.pi * (np.asarray(radii, dtype=np.float64) ** 2) / area

    for idx, r in enumerate(radii):
        c_count = 0
        g_sum = 0.0
        d_sum = 0.0
        for _ in range(trials):
            pos, _ = generate_particles(n, width=width, height=height, rng=rng)
            g = build_proximity_graph(pos, radius=float(r))
            comps = connected_components(g)
            if len(comps) == 1:
                c_count += 1
            max_comp = max((len(c) for c in comps), default=0)
            g_sum += max_comp / n
            d_sum += float(np.mean(g.degrees())) if n > 0 else 0.0

        conn_prob[idx] = c_count / trials
        giant_frac[idx] = g_sum / trials
        measured_deg[idx] = d_sum / trials

    return {
        "radii": np.asarray(radii, dtype=np.float64),
        "connected_prob": conn_prob,
        "giant_component_fraction": giant_frac,
        "measured_mean_degree": measured_deg,
        "theoretical_mean_degree": theoretical_deg,
        "theoretical_r_star": theoretical_rgg_radius_threshold(n, width, height),
    }


def binomial_pmf(k_values: np.ndarray, n_trials: int, p: float) -> np.ndarray:
    """Compute Binomial(n_trials, p) probability mass function without scipy."""
    pmf = np.zeros(len(k_values), dtype=np.float64)
    if p <= 0.0:
        pmf[k_values == 0] = 1.0
        return pmf
    if p >= 1.0:
        pmf[k_values == n_trials] = 1.0
        return pmf
    for idx, k in enumerate(k_values):
        ki = int(k)
        if 0 <= ki <= n_trials:
            log_p = (
                math.lgamma(n_trials + 1)
                - math.lgamma(ki + 1)
                - math.lgamma(n_trials - ki + 1)
                + ki * math.log(p)
                + (n_trials - ki) * math.log(1.0 - p)
            )
            pmf[idx] = math.exp(log_p)
    return pmf


def poisson_pmf(k_values: np.ndarray, lam: float) -> np.ndarray:
    """Compute Poisson(lam) probability mass function without scipy."""
    pmf = np.zeros(len(k_values), dtype=np.float64)
    if lam <= 0.0:
        pmf[k_values == 0] = 1.0
        return pmf
    for idx, k in enumerate(k_values):
        ki = int(k)
        if ki >= 0:
            log_p = -lam + ki * math.log(lam) - math.lgamma(ki + 1)
            pmf[idx] = math.exp(log_p)
    return pmf


def run_time_series_simulation(
    n: int = 80,
    radius: float = 16.0,
    steps: int = 50,
    speed: float = 2.5,
    seed: int = 42,
    width: float = 100.0,
    height: float = 100.0,
) -> dict[str, np.ndarray]:
    """Track |E|, component count, and average degree over simulation time steps."""
    ps = ParticleSystem(n=n, width=width, height=height, speed=speed, seed=seed)
    t_arr = np.arange(steps, dtype=np.int64)
    edges_arr = np.zeros(steps, dtype=np.int64)
    comps_arr = np.zeros(steps, dtype=np.int64)
    avg_deg_arr = np.zeros(steps, dtype=np.float64)

    for t in range(steps):
        g = build_proximity_graph(ps.positions, radius=radius)
        edges_arr[t] = g.num_edges
        comps_arr[t] = len(connected_components(g))
        avg_deg_arr[t] = float(np.mean(g.degrees())) if n > 0 else 0.0
        ps.step()

    return {
        "step": t_arr,
        "edges": edges_arr,
        "components": comps_arr,
        "avg_degree": avg_deg_arr,
    }


def generate_all_experiment_plots(output_dir: str | Path = "docs") -> list[Path]:
    """Run all five experiments and save publication-quality PNG plots to output_dir."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # 1. Erdos-Renyi Connectivity Threshold
    er_res = run_er_connectivity_sweep(n=100, trials=40, seed=42)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(er_res.params, er_res.connected_prob, "o-", color="#2563eb", label="Empirical P(connected)")
    ax.axvline(
        er_res.theoretical_threshold,
        color="#dc2626",
        linestyle="--",
        label=f"Theory p* = ln(n)/n = {er_res.theoretical_threshold:.4f}",
    )
    ax.set_title("Erdos-Renyi G(n, p) Connectivity Threshold (n=100)")
    ax.set_xlabel("Edge probability p")
    ax.set_ylabel("P(graph is connected)")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(alpha=0.3)
    ax.legend()
    p1 = out / "exp_connectivity_threshold.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    saved.append(p1)

    # 2. Giant Component (Percolation) vs r
    rgg_res = run_rgg_connectivity_and_percolation(n=100, trials=30, seed=42)
    radii = rgg_res["radii"]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(radii, rgg_res["giant_component_fraction"], "s-", color="#059669", label="|C_max| / n")
    ax.plot(radii, rgg_res["connected_prob"], "o--", color="#2563eb", label="P(connected)")
    ax.axvline(
        float(rgg_res["theoretical_r_star"]),
        color="#dc2626",
        linestyle=":",
        label=f"r* ~ {float(rgg_res['theoretical_r_star']):.2f}",
    )
    ax.set_title("Random Geometric Graph Percolation & Connectivity (N=100)")
    ax.set_xlabel("Interaction radius r")
    ax.set_ylabel("Fraction / Probability")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(alpha=0.3)
    ax.legend()
    p2 = out / "exp_giant_component.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    saved.append(p2)

    # 3. Expected Degree vs (n-1)*pi*r^2 / Area (Boundary Effect)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(radii, rgg_res["theoretical_mean_degree"], "--", color="#dc2626", label="(N-1) * pi * r^2 / Area (infinite plane)")
    ax.plot(radii, rgg_res["measured_mean_degree"], "o-", color="#7c3aed", label="Measured mean degree (bounded box)")
    ax.set_title("Expected Degree & Boundary Effect in [0, 100]^2 (N=100)")
    ax.set_xlabel("Interaction radius r")
    ax.set_ylabel("Mean degree E[deg(v)]")
    ax.grid(alpha=0.3)
    ax.legend()
    p3 = out / "exp_expected_degree.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    saved.append(p3)

    # 4. Degree Distribution vs Binomial/Poisson
    rng = np.random.default_rng(42)
    n_deg = 200
    r_deg = 12.0
    pos, _ = generate_particles(n_deg, width=100.0, height=100.0, rng=rng)
    g_deg = build_proximity_graph(pos, radius=r_deg)
    degs = g_deg.degrees()
    mean_d = float(np.mean(degs))
    p_eff = mean_d / (n_deg - 1)
    k_vals = np.arange(0, int(np.max(degs)) + 3)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.hist(
        degs,
        bins=np.arange(0, int(np.max(degs)) + 2) - 0.5,
        density=True,
        alpha=0.65,
        color="#3b82f6",
        edgecolor="#1d4ed8",
        label="Empirical RGG degrees",
    )
    ax.plot(k_vals, binomial_pmf(k_vals, n_deg - 1, p_eff), "o-", color="#dc2626", label=f"Binomial(n-1, p={p_eff:.3f})")
    ax.plot(k_vals, poisson_pmf(k_vals, mean_d), "s--", color="#059669", label=f"Poisson(lambda={mean_d:.2f})")
    ax.set_title("Degree Distribution vs Binomial & Poisson Models (N=200, r=12)")
    ax.set_xlabel("Degree k")
    ax.set_ylabel("Probability / Density")
    ax.grid(alpha=0.3)
    ax.legend()
    p4 = out / "exp_degree_distribution.png"
    fig.tight_layout()
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    saved.append(p4)

    # 5. Temporal Evolution
    ts = run_time_series_simulation(n=80, radius=16.0, steps=60, speed=2.5, seed=42)
    fig, axes = plt.subplots(3, 1, figsize=(7, 6.2), sharex=True)
    axes[0].plot(ts["step"], ts["edges"], color="#2563eb")
    axes[0].set_ylabel("|E_t|")
    axes[0].set_title("Dynamic Graph Evolution Over Time (N=80, r=16)")
    axes[0].grid(alpha=0.3)

    axes[1].plot(ts["step"], ts["components"], color="#059669")
    axes[1].set_ylabel("Components")
    axes[1].grid(alpha=0.3)

    axes[2].plot(ts["step"], ts["avg_degree"], color="#7c3aed")
    axes[2].set_ylabel("Avg Degree")
    axes[2].set_xlabel("Time step t")
    axes[2].grid(alpha=0.3)

    p5 = out / "exp_time_series.png"
    fig.tight_layout()
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    saved.append(p5)

    return saved
