"""Member 4 unit tests: Graph Coloring and Special Walks (8+ tests)."""

import pytest

from src.coloring_euler import (
    greedy_coloring,
    has_cycle,
    has_euler_circuit,
    has_euler_path,
    is_bipartite,
)
from src.graph_core import Graph


def test_greedy_coloring_proper_and_bounded() -> None:
    g = Graph(4)
    for u, v in [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]:
        g.add_edge(u, v)
    colors = greedy_coloring(g)
    assert len(colors) == 4
    assert all(colors[u] != colors[v] for u, v, _ in g.edge_list())
    assert len(set(colors.values())) <= int(g.degrees().max()) + 1


def test_greedy_coloring_natural_order() -> None:
    g = Graph(3)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    colors = greedy_coloring(g, order="natural")
    assert colors[0] == 0 and colors[1] == 1 and colors[2] == 0


def test_bipartite_even_cycle() -> None:
    c4 = Graph(4)
    for u, v in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        c4.add_edge(u, v)
    ok, part = is_bipartite(c4)
    assert ok and part is not None
    assert all(part[u] != part[v] for u, v, _ in c4.edge_list())


def test_non_bipartite_odd_cycle() -> None:
    c3 = Graph(3)
    c3.add_edge(0, 1)
    c3.add_edge(1, 2)
    c3.add_edge(0, 2)
    ok, part = is_bipartite(c3)
    assert not ok and part is None


def test_has_cycle_tree_vs_cycle() -> None:
    tree = Graph(4)
    tree.add_edge(0, 1)
    tree.add_edge(1, 2)
    tree.add_edge(1, 3)
    assert not has_cycle(tree)
    tree.add_edge(2, 3)
    assert has_cycle(tree)


def test_euler_circuit_even_degrees() -> None:
    c4 = Graph(4)
    for u, v in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        c4.add_edge(u, v)
    assert has_euler_circuit(c4)


def test_euler_path_two_odd_vertices() -> None:
    p4 = Graph(4)
    p4.add_edge(0, 1)
    p4.add_edge(1, 2)
    p4.add_edge(2, 3)
    assert not has_euler_circuit(p4)
    assert has_euler_path(p4)


def test_euler_path_four_odd_vertices_false() -> None:
    star = Graph(4)
    star.add_edge(0, 1)
    star.add_edge(0, 2)
    star.add_edge(0, 3)
    assert not has_euler_path(star)
    with pytest.raises(ValueError):
        greedy_coloring(star, order="invalid")
