"""Member 4: Graph Coloring and Special Walks.

Owner: Member 4

Covers proper vertex coloring (greedy <= Delta + 1 bound), BFS 2-coloring
bipartiteness test, DFS cycle detection, Euler circuit existence, and
Euler path existence.
"""

from __future__ import annotations

from collections import deque

from src.connectivity import connected_components
from src.graph_core import Graph


def greedy_coloring(
    graph: Graph, order: str = "largest_first"
) -> dict[int, int]:
    """Owner: Member 4 — Proper vertex coloring using greedy color assignment.

    Definition:
        A proper coloring c: V -> {0, 1, ...} satisfies c(u) != c(v) for
        every {u, v} in E. Always uses at most Delta(G) + 1 colors.

    Complexity:
        Time: O(|V| log |V| + |E|) for largest_first, O(|V| + |E|) for natural
        Space: O(|V|)
    """
    n = graph.num_vertices
    vertices = list(range(n))
    if order == "largest_first":
        vertices.sort(key=lambda v: (-graph.degree(v), v))
    elif order != "natural":
        raise ValueError(f"Unknown ordering '{order}'.")

    colors: dict[int, int] = {}
    for u in vertices:
        used = {colors[v] for v in graph.neighbors(u) if v in colors}
        color = 0
        while color in used:
            color += 1
        colors[u] = color

    return colors


def is_bipartite(graph: Graph) -> tuple[bool, dict[int, int] | None]:
    """Owner: Member 4 — Test whether G is bipartite via BFS 2-coloring.

    Definition:
        G is bipartite iff V can be partitioned into (A, B) with all edges
        crossing between A and B (equivalently, G contains no odd-length cycle).

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    n = graph.num_vertices
    colors: dict[int, int] = {}

    for start in range(n):
        if start in colors:
            continue
        colors[start] = 0
        queue: deque[int] = deque([start])
        while queue:
            u = queue.popleft()
            for v in graph.neighbors(u):
                if v not in colors:
                    colors[v] = 1 - colors[u]
                    queue.append(v)
                elif colors[v] == colors[u]:
                    return False, None

    return True, colors


def has_cycle(graph: Graph) -> bool:
    """Owner: Member 4 — Detect whether an undirected graph contains a cycle via DFS.

    Definition:
        A cycle is a closed walk (v_0, v_1, ..., v_k) with k >= 3, v_0 = v_k,
        and distinct internal vertices.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    n = graph.num_vertices
    visited = [False] * n

    for start in range(n):
        if visited[start]:
            continue
        stack: list[tuple[int, int]] = [(start, -1)]
        while stack:
            u, parent = stack.pop()
            if visited[u]:
                continue
            visited[u] = True
            for v in graph.neighbors(u):
                if not visited[v]:
                    stack.append((v, u))
                elif v != parent:
                    return True

    return False


def has_euler_circuit(graph: Graph) -> bool:
    """Owner: Member 4 — Test whether G has an Euler circuit (closed Eulerian walk).

    Definition (Euler's Theorem):
        A non-empty finite connected undirected graph has an Euler circuit iff
        every vertex has even degree.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    if graph.num_vertices == 0:
        return False
    if any(graph.degree(v) % 2 != 0 for v in range(graph.num_vertices)):
        return False
    return len(connected_components(graph)) == 1


def has_euler_path(graph: Graph) -> bool:
    """Owner: Member 4 — Test whether G has an open or closed Euler path.

    Definition (Euler's Path Theorem):
        A non-empty connected undirected graph (ignoring isolated vertices if
        |E| > 0) has an Euler path iff the number of odd-degree vertices is 0 or 2.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    if graph.num_vertices == 0:
        return False
    if graph.num_edges == 0:
        return graph.num_vertices == 1
    non_isolated = [v for v in range(graph.num_vertices) if graph.degree(v) > 0]
    comps = [c for c in connected_components(graph) if len(c) > 1]
    if len(comps) != 1 or len(comps[0]) != len(non_isolated):
        return False
    odd_count = sum(1 for v in non_isolated if graph.degree(v) % 2 == 1)
    return odd_count in (0, 2)
