"""Unit tests for src.graph_core."""

import numpy as np
import pytest

from src.graph_core import (
    Graph,
    build_erdos_renyi_graph,
    build_proximity_graph,
    pairwise_distance_matrix,
)


def test_graph_basic_operations() -> None:
    g = Graph(4)
    assert g.num_vertices == 4
    assert g.num_edges == 0
    assert g.is_symmetric()

    g.add_edge(0, 1, 2.5)
    g.add_edge(1, 2, 1.0)
    assert g.num_edges == 2
    assert g.has_edge(0, 1) and g.has_edge(1, 0)
    assert g.edge_weight(0, 1) == pytest.approx(2.5)
    assert g.degree(1) == 2
    assert set(g.neighbors(1)) == {0, 2}
    assert g.is_symmetric()
    assert len(g.edge_list()) == 2

    g.remove_edge(0, 1)
    assert g.num_edges == 1
    assert not g.has_edge(0, 1)
    assert g.degree(0) == 0
    assert g.is_symmetric()


def test_graph_rejects_self_loop_and_bad_index() -> None:
    g = Graph(3)
    with pytest.raises(ValueError):
        g.add_edge(1, 1)
    with pytest.raises(IndexError):
        g.add_edge(0, 3)


def test_proximity_graph_exact_geometry() -> None:
    positions = np.array([[0.0, 0.0], [3.0, 4.0], [10.0, 10.0]])
    dist = pairwise_distance_matrix(positions)
    assert dist[0, 1] == pytest.approx(5.0)
    assert np.allclose(np.diag(dist), 0.0)

    g = build_proximity_graph(positions, radius=5.0)
    assert g.num_edges == 1
    assert g.has_edge(0, 1)
    assert not g.has_edge(0, 2)
    assert g.edge_weight(0, 1) == pytest.approx(5.0)
    assert g.is_symmetric()


def test_erdos_renyi_bounds_and_density() -> None:
    rng = np.random.default_rng(42)
    g0 = build_erdos_renyi_graph(20, 0.0, rng)
    assert g0.num_edges == 0

    g1 = build_erdos_renyi_graph(20, 1.0, rng)
    assert g1.num_edges == 20 * 19 // 2
    assert g1.is_symmetric()

    g_mid = build_erdos_renyi_graph(100, 0.3, rng)
    expected = 0.3 * (100 * 99 / 2)
    assert abs(g_mid.num_edges - expected) < 200
    assert g_mid.is_symmetric()
