"""Unit tests for src.algorithms."""

import numpy as np
import pytest

from src.algorithms import (
    average_clustering_coefficient,
    bfs,
    connected_components,
    count_triangles,
    count_walks,
    dfs,
    global_clustering_coefficient,
    greedy_coloring,
    has_cycle,
    has_euler_circuit,
    is_bipartite,
    kruskal_mst,
    largest_component_diameter,
    local_clustering_coefficient,
    prim_mst,
    shortest_path_dijkstra,
    shortest_path_unweighted,
)
from src.graph_core import Graph


def _make_sample_graph() -> Graph:
    """Create a 5-vertex graph with a triangle {0,1,2} and a tail 2-3-4."""
    g = Graph(5)
    g.add_edge(0, 1, 1.0)
    g.add_edge(1, 2, 2.0)
    g.add_edge(0, 2, 4.0)
    g.add_edge(2, 3, 1.5)
    g.add_edge(3, 4, 2.5)
    return g


def test_bfs_and_dfs_and_components() -> None:
    g = _make_sample_graph()
    order, dists = bfs(g, 0)
    assert order[0] == 0
    assert dists == {0: 0, 1: 1, 2: 1, 3: 2, 4: 3}

    dfs_order = dfs(g, 0)
    assert set(dfs_order) == {0, 1, 2, 3, 4}
    assert len(dfs_order) == 5

    g.remove_edge(2, 3)
    comps = connected_components(g)
    assert comps == [[0, 1, 2], [3, 4]]


def test_shortest_paths() -> None:
    g = _make_sample_graph()
    unweighted = shortest_path_unweighted(g, 0, 4)
    assert unweighted == [0, 2, 3, 4]

    res = shortest_path_dijkstra(g, 0, 4)
    assert res is not None
    dist, path = res
    # 0 -> 1 -> 2 -> 3 -> 4 has weight 1 + 2 + 1.5 + 2.5 = 7.0 < 0 -> 2 -> 3 -> 4 (8.0)
    assert dist == pytest.approx(7.0)
    assert path == [0, 1, 2, 3, 4]


def test_mst_kruskal_and_prim() -> None:
    g = _make_sample_graph()
    kw, k_edges = kruskal_mst(g)
    pw, p_edges = prim_mst(g)
    # Optimal MST drops {0, 2} (weight 4.0): 1 + 2 + 1.5 + 2.5 = 7.0
    assert kw == pytest.approx(7.0)
    assert pw == pytest.approx(7.0)
    assert len(k_edges) == 4
    assert len(p_edges) == 4


def test_coloring_bipartite_cycle_euler() -> None:
    # Even cycle C4 is bipartite, has cycle, and has Euler circuit.
    c4 = Graph(4)
    for u, v in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        c4.add_edge(u, v)

    bip, part = is_bipartite(c4)
    assert bip and part is not None
    assert has_cycle(c4)
    assert has_euler_circuit(c4)

    # Triangle K3 is not bipartite, has 1 triangle, Eulerian, 3-colorable.
    k3 = Graph(3)
    k3.add_edge(0, 1)
    k3.add_edge(1, 2)
    k3.add_edge(0, 2)
    bip3, _ = is_bipartite(k3)
    assert not bip3
    assert has_euler_circuit(k3)
    assert count_triangles(k3) == 1

    coloring = greedy_coloring(k3)
    assert len(set(coloring.values())) == 3

    # Tree has no cycle and no Euler circuit.
    tree = Graph(3)
    tree.add_edge(0, 1)
    tree.add_edge(1, 2)
    assert not has_cycle(tree)
    assert not has_euler_circuit(tree)


def test_walks_clustering_and_diameter() -> None:
    k3 = Graph(3)
    k3.add_edge(0, 1)
    k3.add_edge(1, 2)
    k3.add_edge(0, 2)

    a2 = count_walks(k3, 2)
    # In K3, each vertex has 2 walks of length 2 back to itself, 1 to others.
    expected_a2 = np.array([[2, 1, 1], [1, 2, 1], [1, 1, 2]])
    assert np.array_equal(a2, expected_a2)

    assert local_clustering_coefficient(k3, 0) == pytest.approx(1.0)
    assert global_clustering_coefficient(k3) == pytest.approx(1.0)
    assert average_clustering_coefficient(k3) == pytest.approx(1.0)
    assert largest_component_diameter(k3) == pytest.approx(1.0)
