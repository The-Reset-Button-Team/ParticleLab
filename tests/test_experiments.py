"""Tests for src.experiments."""

import numpy as np

from src.experiments import (
    binomial_pmf,
    poisson_pmf,
    run_er_connectivity_sweep,
    run_rgg_connectivity_and_percolation,
    run_time_series_simulation,
    theoretical_er_threshold,
)


def test_er_connectivity_sweep_monotonic_trend() -> None:
    res = run_er_connectivity_sweep(
        n=40, p_values=np.array([0.01, 0.15, 0.4]), trials=15, seed=10
    )
    assert res.connected_prob[0] < res.connected_prob[-1]
    assert res.theoretical_threshold == theoretical_er_threshold(40)


def test_rgg_percolation_and_boundary_effect() -> None:
    res = run_rgg_connectivity_and_percolation(
        n=40, radii=np.array([5.0, 20.0, 40.0]), trials=10, seed=11
    )
    giant = res["giant_component_fraction"]
    assert giant[0] < giant[-1]  # type: ignore[index]
    # Measured mean degree in bounded box should be <= infinite-plane formula (up to small sample noise at large r).
    assert np.all(res["measured_mean_degree"] <= res["theoretical_mean_degree"] * 1.15)


def test_pmfs_sum_to_one() -> None:
    k = np.arange(0, 31)
    assert np.isclose(np.sum(binomial_pmf(k, 30, 0.25)), 1.0)
    assert np.isclose(np.sum(poisson_pmf(k, 4.0)), 1.0, atol=1e-6)


def test_time_series_shapes() -> None:
    ts = run_time_series_simulation(n=25, radius=18.0, steps=12, seed=5)
    assert len(ts["step"]) == 12
    assert len(ts["edges"]) == 12
    assert len(ts["components"]) == 12
    assert len(ts["avg_degree"]) == 12
