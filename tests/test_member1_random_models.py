"""Member 1 unit tests: Counting and Probability on Graphs (8+ tests)."""

import math
import numpy as np
import pytest

from src.graph_core import Graph, build_erdos_renyi_graph
from src.random_graph_models import (
    binomial_degree_pmf,
    degree_sequence,
    er_connectivity_threshold,
    expected_er_edges,
    expected_rgg_degree,
    handshaking_summary,
    poisson_degree_pmf,
    rgg_radius_threshold,
)


def test_degree_sequence_sorted_descending() -> None:
    g = Graph(4)
    g.add_edge(0, 1)
    g.add_edge(0, 2)
    g.add_edge(0, 3)
    g.add_edge(1, 2)
    assert degree_sequence(g) == [3, 2, 2, 1]


def test_handshaking_summary_exact() -> None:
    g = Graph(5)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    hs = handshaking_summary(g)
    assert hs["sum_degrees"] == 6
    assert hs["two_e"] == 6
    assert hs["odd_degree_count"] == 2
    assert hs["handshaking_holds"] is True
    assert hs["odd_count_even"] is True


def test_expected_er_edges() -> None:
    assert expected_er_edges(10, 0.5) == pytest.approx(22.5)
    assert expected_er_edges(10, 0.0) == 0.0
    assert expected_er_edges(10, 1.0) == 45.0


def test_expected_rgg_degree() -> None:
    deg = expected_rgg_degree(101, radius=10.0, width=100.0, height=100.0)
    assert deg == pytest.approx(100.0 * math.pi * 100.0 / 10000.0)


def test_er_connectivity_threshold() -> None:
    assert er_connectivity_threshold(1) == 0.0
    assert er_connectivity_threshold(100) == pytest.approx(math.log(100) / 100.0)


def test_rgg_radius_threshold() -> None:
    r_star = rgg_radius_threshold(100, 100.0, 100.0)
    assert r_star == pytest.approx(math.sqrt(10000.0 * math.log(100) / (math.pi * 100)))


def test_binomial_and_poisson_pmf_normalization() -> None:
    k = np.arange(0, 40)
    b = binomial_degree_pmf(k, n=30, p=0.2)
    p = poisson_degree_pmf(k, lam=5.0)
    assert np.sum(b) == pytest.approx(1.0, abs=1e-6)
    assert np.sum(p) == pytest.approx(1.0, abs=1e-6)


def test_er_empirical_edge_count_near_expectation() -> None:
    rng = np.random.default_rng(42)
    n, p = 80, 0.25
    counts = [build_erdos_renyi_graph(n, p, rng=rng).num_edges for _ in range(20)]
    assert abs(np.mean(counts) - expected_er_edges(n, p)) < 40.0
