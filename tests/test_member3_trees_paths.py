"""Member 3 unit tests: Trees and Weighted Graph Algorithms (8+ tests)."""

import pytest

from src.graph_core import Graph
from src.trees_and_paths import (
    UnionFind,
    kruskal_mst,
    largest_component_diameter,
    prim_mst,
    shortest_path_dijkstra,
    shortest_path_unweighted,
)


def _weighted_graph() -> Graph:
    g = Graph(5)
    g.add_edge(0, 1, 1.0)
    g.add_edge(1, 2, 2.0)
    g.add_edge(0, 2, 5.0)
    g.add_edge(2, 3, 1.5)
    g.add_edge(3, 4, 2.5)
    return g


def test_union_find_operations() -> None:
    dsu = UnionFind(4)
    assert dsu.union(0, 1) is True
    assert dsu.union(1, 2) is True
    assert dsu.find(0) == dsu.find(2)
    assert dsu.union(0, 2) is False


def test_kruskal_mst_weight_and_edges() -> None:
    g = _weighted_graph()
    w, edges = kruskal_mst(g)
    assert w == pytest.approx(7.0)
    assert len(edges) == 4


def test_prim_mst_matches_kruskal() -> None:
    g = _weighted_graph()
    kw, _ = kruskal_mst(g)
    pw, p_edges = prim_mst(g)
    assert pw == pytest.approx(kw)
    assert len(p_edges) == 4


def test_mst_on_disconnected_graph_is_forest() -> None:
    g = Graph(4)
    g.add_edge(0, 1, 2.0)
    g.add_edge(2, 3, 3.0)
    kw, k_edges = kruskal_mst(g)
    pw, p_edges = prim_mst(g)
    assert kw == pytest.approx(5.0)
    assert pw == pytest.approx(5.0)
    assert len(k_edges) == 2
    assert len(p_edges) == 2


def test_shortest_path_unweighted() -> None:
    g = _weighted_graph()
    assert shortest_path_unweighted(g, 0, 4) == [0, 2, 3, 4]
    assert shortest_path_unweighted(g, 2, 2) == [2]


def test_shortest_path_dijkstra() -> None:
    g = _weighted_graph()
    res = shortest_path_dijkstra(g, 0, 4)
    assert res is not None
    dist, path = res
    assert dist == pytest.approx(7.0)
    assert path == [0, 1, 2, 3, 4]


def test_shortest_path_unreachable_returns_none() -> None:
    g = Graph(3)
    g.add_edge(0, 1, 1.0)
    assert shortest_path_unweighted(g, 0, 2) is None
    assert shortest_path_dijkstra(g, 0, 2) is None


def test_largest_component_diameter_unweighted_and_weighted() -> None:
    g = _weighted_graph()
    assert largest_component_diameter(g, weighted=False) == pytest.approx(3.0)
    assert largest_component_diameter(g, weighted=True) == pytest.approx(7.0)
