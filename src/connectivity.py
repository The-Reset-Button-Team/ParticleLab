"""Member 2: Relations, Equivalence, and Connectivity.

Owner: Member 2

Covers BFS, DFS, connected components (equivalence classes of reachability),
Warshall's transitive closure, walks of length k via A^k, triangle counting
via tr(A^3)/6, and local/global clustering coefficients.
"""

from __future__ import annotations

from collections import deque

import numpy as np

from src.graph_core import Graph


def bfs(graph: Graph, start: int) -> tuple[list[int], dict[int, int]]:
    """Owner: Member 2 — Breadth-First Search from start vertex.

    Definition:
        Explores vertices in non-decreasing order of unweighted hop distance
        d(start, v) from the source vertex.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    if not (0 <= start < graph.num_vertices):
        raise IndexError(f"Start vertex {start} out of range.")
    visited = {start}
    distances: dict[int, int] = {start: 0}
    order: list[int] = []
    queue: deque[int] = deque([start])

    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph.neighbors(u):
            if v not in visited:
                visited.add(v)
                distances[v] = distances[u] + 1
                queue.append(v)

    return order, distances


def dfs(graph: Graph, start: int) -> list[int]:
    """Owner: Member 2 — Depth-First Search from start vertex (iterative).

    Definition:
        Explores as far as possible along each branch before backtracking.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    if not (0 <= start < graph.num_vertices):
        raise IndexError(f"Start vertex {start} out of range.")
    visited: set[int] = set()
    order: list[int] = []
    stack: list[int] = [start]

    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        order.append(u)
        for v in reversed(graph.neighbors(u)):
            if v not in visited:
                stack.append(v)

    return order


def connected_components(graph: Graph) -> list[list[int]]:
    """Owner: Member 2 — Partition V into equivalence classes of reachability.

    Definition:
        Connected components are the equivalence classes of the relation
        u ~ v ("there exists a walk from u to v"), which is reflexive,
        symmetric, and transitive on undirected graphs.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    n = graph.num_vertices
    visited = [False] * n
    components: list[list[int]] = []

    for start in range(n):
        if visited[start]:
            continue
        comp: list[int] = []
        queue: deque[int] = deque([start])
        visited[start] = True
        while queue:
            u = queue.popleft()
            comp.append(u)
            for v in graph.neighbors(u):
                if not visited[v]:
                    visited[v] = True
                    queue.append(v)
        comp.sort()
        components.append(comp)

    return components


def warshall_transitive_closure(graph: Graph) -> np.ndarray:
    """Owner: Member 2 — Compute reflexive-transitive closure R* via Warshall's algorithm.

    Definition:
        R*_{uv} = 1 iff u = v or there exists a path from u to v in G.
        Iteratively updates R[i, j] |= R[i, k] & R[k, j] for k = 0..n-1.

    Complexity:
        Time: O(|V|^3) (vectorized per intermediate vertex k)
        Space: O(|V|^2)
    """
    n = graph.num_vertices
    reach = graph.adj_matrix.astype(bool).copy()
    np.fill_diagonal(reach, True)
    for k in range(n):
        reach |= np.outer(reach[:, k], reach[k, :])
    return reach


def count_walks(graph: Graph, k: int) -> np.ndarray:
    """Owner: Member 2 — Compute A^k whose (u, v) entry counts walks of length k.

    Definition:
        (A^k)_{uv} equals the number of sequences (v_0, v_1, ..., v_k) with
        v_0 = u, v_k = v, and {v_i, v_{i+1}} in E for all i.

    Complexity:
        Time: O(|V|^3 log k) using binary matrix exponentiation
        Space: O(|V|^2)
    """
    if k < 0:
        raise ValueError(f"Walk length k must be >= 0, got {k}.")
    n = graph.num_vertices
    result = np.eye(n, dtype=np.int64)
    if k == 0:
        return result

    base = graph.adj_matrix.astype(np.int64)
    exp = k
    while exp > 0:
        if exp & 1:
            result = result @ base
        exp >>= 1
        if exp > 0:
            base = base @ base
    return result


def count_triangles(graph: Graph) -> int:
    """Owner: Member 2 — Count triangles (3-cycles) in G using trace(A^3) / 6.

    Definition:
        (A^3)_{vv} counts closed walks of length 3 starting at v. Each triangle
        contributes 2 orientations x 3 starting vertices = 6 to tr(A^3).

    Complexity:
        Time: O(|V|^3)
        Space: O(|V|^2)
    """
    if graph.num_vertices < 3 or graph.num_edges < 3:
        return 0
    a = graph.adj_matrix.astype(np.int64)
    a2 = a @ a
    trace_a3 = int(np.sum(a2 * a))
    return trace_a3 // 6


def local_clustering_coefficient(graph: Graph, v: int) -> float:
    """Owner: Member 2 — Compute the local clustering coefficient C(v) of vertex v.

    Definition:
        C(v) = 2 * e_v / (deg(v) * (deg(v) - 1)) for deg(v) >= 2, else 0.0,
        where e_v is the number of edges among neighbors N(v).

    Complexity:
        Time: O(deg(v)^2)
        Space: O(deg(v))
    """
    nbrs = graph.neighbors(v)
    k = len(nbrs)
    if k < 2:
        return 0.0
    edges_between = 0
    for i, u in enumerate(nbrs):
        for w in nbrs[i + 1 :]:
            if graph.has_edge(u, w):
                edges_between += 1
    return (2.0 * edges_between) / (k * (k - 1))


def global_clustering_coefficient(graph: Graph) -> float:
    """Owner: Member 2 — Compute the global clustering coefficient (transitivity) of G.

    Definition:
        C = (3 * triangles) / (connected triples)
          = tr(A^3) / sum_{v in V} deg(v) * (deg(v) - 1).

    Complexity:
        Time: O(|V|^3)
        Space: O(|V|^2)
    """
    degs = graph.degrees()
    triples = int(np.sum(degs * (degs - 1)))
    if triples == 0:
        return 0.0
    triangles = count_triangles(graph)
    return (6.0 * triangles) / triples


def average_clustering_coefficient(graph: Graph) -> float:
    """Owner: Member 2 — Compute mean local clustering (1 / |V|) sum_{v in V} C(v).

    Definition:
        Arithmetic mean of local clustering coefficients over all vertices.

    Complexity:
        Time: O(sum_v deg(v)^2)
        Space: O(max_v deg(v))
    """
    n = graph.num_vertices
    if n == 0:
        return 0.0
    return sum(local_clustering_coefficient(graph, v) for v in range(n)) / n
