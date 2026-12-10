"""Member 3: Trees and Weighted Graph Algorithms.

Owner: Member 3

Covers Disjoint-Set Union (Union-Find), Kruskal's MST (Cut Property),
Prim's MST, unweighted BFS shortest path, weighted Dijkstra shortest path,
and largest-component diameter.
"""

from __future__ import annotations

import heapq
from collections import deque

from src.connectivity import bfs, connected_components
from src.graph_core import Graph


class UnionFind:
    """Owner: Member 3 — Disjoint-Set Union with path compression and union by rank.

    Definition:
        Maintains a dynamic partition of {0, ..., n - 1} supporting near-constant
        amortized find and union operations.
    """

    def __init__(self, n: int) -> None:
        self.parent: list[int] = list(range(n))
        self.rank: list[int] = [0] * n

    def find(self, x: int) -> int:
        """Owner: Member 3 — Find set representative with path compression. Time: O(alpha(n))."""
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, x: int, y: int) -> bool:
        """Owner: Member 3 — Merge sets containing x and y. Time: O(alpha(n))."""
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        return True


def kruskal_mst(graph: Graph) -> tuple[float, list[tuple[int, int, float]]]:
    """Owner: Member 3 — Minimum Spanning Tree (or Forest) via Kruskal's algorithm.

    Definition:
        Sorts edges by non-decreasing weight and greedily adds each edge
        connecting two distinct components (correctness via the Cut Property).
        Produces n - c edges for c connected components (n - 1 when connected).

    Complexity:
        Time: O(|E| log |E| + |V|)
        Space: O(|V| + |E|)
    """
    edges = sorted(graph.edge_list(), key=lambda e: (e[2], e[0], e[1]))
    dsu = UnionFind(graph.num_vertices)
    mst_edges: list[tuple[int, int, float]] = []
    total_weight = 0.0

    for u, v, w in edges:
        if dsu.union(u, v):
            mst_edges.append((u, v, w))
            total_weight += w
            if len(mst_edges) == graph.num_vertices - 1:
                break

    return total_weight, mst_edges


def prim_mst(graph: Graph) -> tuple[float, list[tuple[int, int, float]]]:
    """Owner: Member 3 — Minimum Spanning Tree (or Forest) via Prim's algorithm.

    Definition:
        Grows a spanning tree from an arbitrary root per component by repeatedly
        selecting the minimum-weight edge crossing the cut (S, V \\ S).

    Complexity:
        Time: O((|V| + |E|) log |V|)
        Space: O(|V| + |E|)
    """
    n = graph.num_vertices
    visited = [False] * n
    mst_edges: list[tuple[int, int, float]] = []
    total_weight = 0.0

    for root in range(n):
        if visited[root]:
            continue
        visited[root] = True
        heap: list[tuple[float, int, int]] = []
        for v, w in graph.neighbor_items(root):
            heapq.heappush(heap, (w, root, v))

        while heap:
            w, u, v = heapq.heappop(heap)
            if visited[v]:
                continue
            visited[v] = True
            a, b = (u, v) if u < v else (v, u)
            mst_edges.append((a, b, w))
            total_weight += w
            for nxt, nw in graph.neighbor_items(v):
                if not visited[nxt]:
                    heapq.heappush(heap, (nw, v, nxt))

    return total_weight, mst_edges


def shortest_path_unweighted(
    graph: Graph, source: int, target: int
) -> list[int] | None:
    """Owner: Member 3 — Shortest unweighted path (fewest edges) via BFS.

    Definition:
        Minimizes hop count |P| over all paths from source to target.

    Complexity:
        Time: O(|V| + |E|)
        Space: O(|V|)
    """
    if not (0 <= source < graph.num_vertices and 0 <= target < graph.num_vertices):
        raise IndexError("Source or target vertex out of range.")
    if source == target:
        return [source]

    parent: dict[int, int | None] = {source: None}
    queue: deque[int] = deque([source])

    while queue:
        u = queue.popleft()
        for v in graph.neighbors(u):
            if v not in parent:
                parent[v] = u
                if v == target:
                    path: list[int] = []
                    cur: int | None = target
                    while cur is not None:
                        path.append(cur)
                        cur = parent[cur]
                    path.reverse()
                    return path
                queue.append(v)

    return None


def shortest_path_dijkstra(
    graph: Graph, source: int, target: int
) -> tuple[float, list[int]] | None:
    """Owner: Member 3 — Shortest weighted path via Dijkstra's algorithm.

    Definition:
        Minimizes total edge weight sum_{(u,v) in P} w(u, v) for non-negative
        weights using a min-heap priority queue.

    Complexity:
        Time: O((|V| + |E|) log |V|)
        Space: O(|V|)
    """
    if not (0 <= source < graph.num_vertices and 0 <= target < graph.num_vertices):
        raise IndexError("Source or target vertex out of range.")
    if source == target:
        return 0.0, [source]

    n = graph.num_vertices
    dist = [float("inf")] * n
    parent: list[int | None] = [None] * n
    dist[source] = 0.0
    heap: list[tuple[float, int]] = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == target:
            path: list[int] = []
            cur: int | None = target
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
            return dist[target], path
        for v, w in graph.neighbor_items(u):
            if w < 0:
                raise ValueError("Dijkstra requires non-negative edge weights.")
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))

    return None


def largest_component_diameter(graph: Graph, weighted: bool = False) -> float:
    """Owner: Member 3 — Diameter of the largest connected component of G.

    Definition:
        diam(C_max) = max_{u, v in C_max} d(u, v), where d is unweighted hop
        distance (or weighted shortest-path distance when weighted=True).

    Complexity:
        Time: O(|C_max| * (|V| + |E|)) unweighted, or
              O(|C_max| * (|V| + |E|) log |V|) weighted.
        Space: O(|V|)
    """
    comps = connected_components(graph)
    if not comps:
        return 0.0
    largest = max(comps, key=len)
    if len(largest) <= 1:
        return 0.0

    max_dist = 0.0
    if not weighted:
        for u in largest:
            _, dists = bfs(graph, u)
            comp_max = max(dists[v] for v in largest)
            if comp_max > max_dist:
                max_dist = float(comp_max)
        return max_dist

    largest_set = set(largest)
    for u in largest:
        dist: dict[int, float] = {u: 0.0}
        heap: list[tuple[float, int]] = [(0.0, u)]
        while heap:
            d, cur = heapq.heappop(heap)
            if d > dist[cur]:
                continue
            for nxt, w in graph.neighbor_items(cur):
                if nxt not in largest_set:
                    continue
                nd = d + w
                if nd < dist.get(nxt, float("inf")):
                    dist[nxt] = nd
                    heapq.heappush(heap, (nd, nxt))
        comp_max = max(dist[v] for v in largest)
        if comp_max > max_dist:
            max_dist = comp_max
    return max_dist
