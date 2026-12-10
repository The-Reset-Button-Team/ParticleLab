"""Runtime discrete mathematics theorem verification.

Every simulation frame is checked against six foundational graph-theory
theorems and invariants, returning structured PASS/FAIL results.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.algorithms import (
    connected_components,
    greedy_coloring,
    has_cycle,
    kruskal_mst,
)
from src.graph_core import Graph


@dataclass(frozen=True)
class TheoremResult:
    """Result of a single runtime theorem verification."""

    name: str
    passed: bool
    details: str

    @property
    def status(self) -> str:
        return "PASS" if self.passed else "FAIL"


def check_handshaking_lemma(graph: Graph) -> TheoremResult:
    """Verify Handshaking Lemma: sum_{v in V} deg(v) = 2|E|."""
    deg_sum = int(np.sum(graph.degrees()))
    twice_edges = 2 * graph.num_edges
    passed = deg_sum == twice_edges
    return TheoremResult(
        name="Handshaking Lemma",
        passed=passed,
        details=f"sum(deg) = {deg_sum}, 2|E| = {twice_edges}",
    )


def check_odd_degree_parity(graph: Graph) -> TheoremResult:
    """Verify Corollary: the number of odd-degree vertices is even."""
    odd_count = int(np.sum(graph.degrees() % 2 == 1))
    passed = odd_count % 2 == 0
    return TheoremResult(
        name="Odd-Degree Parity",
        passed=passed,
        details=f"|{{v : deg(v) odd}}| = {odd_count} (even={passed})",
    )


def check_edge_bound_and_matrix(graph: Graph) -> TheoremResult:
    """Verify |E| <= C(n, 2), A = A^T, and diag(A) = 0."""
    n = graph.num_vertices
    m = graph.num_edges
    max_edges = n * (n - 1) // 2
    sym = graph.is_symmetric()
    zero_diag = bool(np.all(np.diag(graph.adj_matrix) == 0)) if n > 0 else True
    passed = (m <= max_edges) and sym and zero_diag
    return TheoremResult(
        name="Edge Bound & Matrix Invariants",
        passed=passed,
        details=f"|E|={m} <= C({n},2)={max_edges}, symmetric={sym}, zero_diag={zero_diag}",
    )


def check_equivalence_relation_partition(
    graph: Graph,
    components: list[list[int]] | None = None,
) -> TheoremResult:
    """Verify connected components partition V and reachability is an equivalence relation."""
    n = graph.num_vertices
    comps = components if components is not None else connected_components(graph)

    if n == 0:
        passed = len(comps) == 0
        return TheoremResult(
            name="Connectivity Equivalence & Partition",
            passed=passed,
            details="Empty vertex set V = {} trivially partitioned.",
        )

    # 1. Partition check: non-empty, pairwise disjoint, union == V.
    seen: list[int] = []
    non_empty = all(len(c) > 0 for c in comps)
    for c in comps:
        seen.extend(c)
    is_partition = non_empty and (len(seen) == n) and (set(seen) == set(range(n)))

    # 2. Equivalence relation checks via component indicator matrix M (n x k).
    k = len(comps)
    indicator = np.zeros((n, k), dtype=np.int8)
    comp_id = np.empty(n, dtype=np.int64)
    for idx, c in enumerate(comps):
        indicator[c, idx] = 1
        comp_id[c] = idx

    reach = (indicator @ indicator.T) > 0  # Boolean reachability relation R
    reflexive = bool(np.all(np.diag(reach)))
    symmetric = bool(np.array_equal(reach, reach.T))
    # Transitivity: (R o R) subset of R, and since reflexive, R o R == R.
    transitive = bool(np.array_equal((reach.astype(np.int8) @ reach.astype(np.int8)) > 0, reach))

    # Every edge must lie within a single component.
    edges_respect_partition = all(
        comp_id[u] == comp_id[v] for u, v, _ in graph.edge_list()
    )

    passed = is_partition and reflexive and symmetric and transitive and edges_respect_partition
    return TheoremResult(
        name="Connectivity Equivalence & Partition",
        passed=passed,
        details=(
            f"components={k}, partition={is_partition}, "
            f"refl={reflexive}, sym={symmetric}, trans={transitive}"
        ),
    )


def check_mst_properties(
    graph: Graph,
    components: list[list[int]] | None = None,
    mst_edges: list[tuple[int, int, float]] | None = None,
) -> TheoremResult:
    """Verify MST has n-1 edges (or n-c for c components) and contains no cycles."""
    n = graph.num_vertices
    comps = components if components is not None else connected_components(graph)
    edges = mst_edges if mst_edges is not None else kruskal_mst(graph)[1]

    if n == 0:
        return TheoremResult(
            name="MST Edge Count & Acyclicity",
            passed=len(edges) == 0,
            details="Empty graph: 0 MST edges, acyclic=True",
        )

    c = len(comps)
    expected_edges = n - c
    edge_count_ok = len(edges) == expected_edges

    mst_graph = Graph(n)
    for u, v, w in edges:
        mst_graph.add_edge(u, v, w)
    acyclic = not has_cycle(mst_graph)

    passed = edge_count_ok and acyclic
    label = f"n-1={n - 1}" if c == 1 else f"n-c={expected_edges} (c={c})"
    return TheoremResult(
        name="MST Edge Count & Acyclicity",
        passed=passed,
        details=f"edges={len(edges)} == {label}, acyclic={acyclic}",
    )


def check_greedy_coloring_bound(
    graph: Graph,
    coloring: dict[int, int] | None = None,
) -> TheoremResult:
    """Verify greedy coloring is proper and uses at most Delta(G) + 1 colors."""
    n = graph.num_vertices
    colors = coloring if coloring is not None else greedy_coloring(graph)

    if n == 0:
        return TheoremResult(
            name="Greedy Coloring (Delta + 1 Bound)",
            passed=len(colors) == 0,
            details="Empty graph: 0 colors used <= 1",
        )

    all_colored = len(colors) == n and all(v in colors for v in range(n))
    proper = all(colors[u] != colors[v] for u, v, _ in graph.edge_list())
    num_colors = len(set(colors.values()))
    max_deg = int(np.max(graph.degrees()))
    bound_ok = num_colors <= max_deg + 1

    passed = all_colored and proper and bound_ok
    return TheoremResult(
        name="Greedy Coloring (Delta + 1 Bound)",
        passed=passed,
        details=f"proper={proper}, colors={num_colors} <= Delta+1={max_deg + 1}",
    )


def verify_all_theorems(
    graph: Graph,
    components: list[list[int]] | None = None,
    mst_edges: list[tuple[int, int, float]] | None = None,
    coloring: dict[int, int] | None = None,
) -> list[TheoremResult]:
    """Run all six runtime discrete mathematics theorem checks on graph."""
    comps = components if components is not None else connected_components(graph)
    return [
        check_handshaking_lemma(graph),
        check_odd_degree_parity(graph),
        check_edge_bound_and_matrix(graph),
        check_equivalence_relation_partition(graph, components=comps),
        check_mst_properties(graph, components=comps, mst_edges=mst_edges),
        check_greedy_coloring_bound(graph, coloring=coloring),
    ]
