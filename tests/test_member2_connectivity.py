"""Member 2 unit tests: Relations, Equivalence and Connectivity (8+ tests)."""

import numpy as np
import pytest

from src.connectivity import (
    average_clustering_coefficient,
    bfs,
    connected_components,
    count_triangles,
    count_walks,
    dfs,
    global_clustering_coefficient,
    local_clustering_coefficient,
    warshall_transitive_closure,
)
from src.graph_core import Graph


def _sample_two_comp_graph() -> Graph:
    g = Graph(5)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(0, 2)
    g.add_edge(3, 4)
    return g


def test_bfs_distances_and_order() -> None:
    g = _sample_two_comp_graph()
    order, dists = bfs(g, 0)
    assert order[0] == 0
    assert dists == {0: 0, 1: 1, 2: 1}


def test_dfs_visits_component() -> None:
    g = _sample_two_comp_graph()
    assert set(dfs(g, 3)) == {3, 4}


def test_connected_components_partition() -> None:
    g = _sample_two_comp_graph()
    comps = connected_components(g)
    assert comps == [[0, 1, 2], [3, 4]]


def test_warshall_transitive_closure_is_equivalence() -> None:
    g = _sample_two_comp_graph()
    r = warshall_transitive_closure(g)
    assert np.all(np.diag(r))
    assert np.array_equal(r, r.T)
    assert r[0, 2] and not r[0, 3]


def test_count_walks_matrix_powers() -> None:
    g = Graph(3)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    a0 = count_walks(g, 0)
    a2 = count_walks(g, 2)
    assert np.array_equal(a0, np.eye(3, dtype=np.int64))
    assert a2[0, 2] == 1
    assert a2[1, 1] == 2


def test_count_triangles_trace_a3() -> None:
    g = _sample_two_comp_graph()
    assert count_triangles(g) == 1


def test_local_and_global_clustering() -> None:
    g = _sample_two_comp_graph()
    assert local_clustering_coefficient(g, 0) == pytest.approx(1.0)
    assert local_clustering_coefficient(g, 3) == pytest.approx(0.0)
    assert global_clustering_coefficient(g) == pytest.approx(1.0)


def test_average_clustering_coefficient() -> None:
    g = _sample_two_comp_graph()
    # Vertices 0,1,2 have C=1.0; vertices 3,4 have C=0.0 -> mean = 3/5 = 0.6
    assert average_clustering_coefficient(g) == pytest.approx(0.6)
