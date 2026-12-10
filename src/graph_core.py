"""Core undirected Graph data structure and random graph generators.

Mathematical definitions:
    - Simple undirected graph G = (V, E) with V = {0, 1, ..., n - 1} and
      E subset of {{u, v} : u, v in V, u != v}.
    - Adjacency matrix A in {0, 1}^{n x n} with A_{uv} = 1 iff {u, v} in E.
    - Random Geometric Graph RGG(N, r): vertices embedded in R^2 with
      {u, v} in E iff 0 < ||p_u - p_v||_2 <= r.
    - Erdos-Renyi Graph G(n, p): each pair {u, v} is included in E
      independently with probability p.
"""

from __future__ import annotations

from typing import Iterator

import numpy as np


class Graph:
    """Undirected weighted simple graph backed by both an adjacency list and matrix."""

    def __init__(self, num_vertices: int) -> None:
        if num_vertices < 0:
            raise ValueError(f"num_vertices must be >= 0, got {num_vertices}.")
        self._n: int = num_vertices
        self._adj_list: list[dict[int, float]] = [{} for _ in range(num_vertices)]
        self._adj_matrix: np.ndarray = np.zeros((num_vertices, num_vertices), dtype=np.int8)
        self._weight_matrix: np.ndarray = np.zeros((num_vertices, num_vertices), dtype=np.float64)
        self._num_edges: int = 0

    def _validate_vertex(self, v: int) -> None:
        if not (0 <= v < self._n):
            raise IndexError(f"Vertex {v} out of range [0, {self._n - 1}].")

    @property
    def num_vertices(self) -> int:
        """Return |V|, the number of vertices."""
        return self._n

    @property
    def num_edges(self) -> int:
        """Return |E|, the number of undirected edges."""
        return self._num_edges

    @property
    def adj_matrix(self) -> np.ndarray:
        """Return the binary adjacency matrix A of shape (n, n)."""
        return self._adj_matrix

    @property
    def weight_matrix(self) -> np.ndarray:
        """Return the symmetric edge-weight matrix W of shape (n, n)."""
        return self._weight_matrix

    def add_edge(self, u: int, v: int, weight: float = 1.0) -> None:
        """Add undirected edge {u, v} with given weight (no self-loops allowed)."""
        self._validate_vertex(u)
        self._validate_vertex(v)
        if u == v:
            raise ValueError(f"Self-loops are not allowed in a simple graph (u=v={u}).")
        if v not in self._adj_list[u]:
            self._num_edges += 1
        w = float(weight)
        self._adj_list[u][v] = w
        self._adj_list[v][u] = w
        self._adj_matrix[u, v] = 1
        self._adj_matrix[v, u] = 1
        self._weight_matrix[u, v] = w
        self._weight_matrix[v, u] = w

    def remove_edge(self, u: int, v: int) -> None:
        """Remove undirected edge {u, v} if present."""
        self._validate_vertex(u)
        self._validate_vertex(v)
        if v in self._adj_list[u]:
            del self._adj_list[u][v]
            del self._adj_list[v][u]
            self._adj_matrix[u, v] = 0
            self._adj_matrix[v, u] = 0
            self._weight_matrix[u, v] = 0.0
            self._weight_matrix[v, u] = 0.0
            self._num_edges -= 1

    def has_edge(self, u: int, v: int) -> bool:
        """Return True iff {u, v} is in E."""
        self._validate_vertex(u)
        self._validate_vertex(v)
        return v in self._adj_list[u]

    def edge_weight(self, u: int, v: int) -> float:
        """Return weight of edge {u, v} (0.0 if absent)."""
        self._validate_vertex(u)
        self._validate_vertex(v)
        return self._adj_list[u].get(v, 0.0)

    def degree(self, v: int) -> int:
        """Return deg(v) = |N(v)|, the number of edges incident to v."""
        self._validate_vertex(v)
        return len(self._adj_list[v])

    def degrees(self) -> np.ndarray:
        """Return array of vertex degrees [deg(0), ..., deg(n-1)]."""
        return np.array([len(nbrs) for nbrs in self._adj_list], dtype=np.int64)

    def neighbors(self, v: int) -> list[int]:
        """Return the neighbor list N(v) = {u in V : {u, v} in E}."""
        self._validate_vertex(v)
        return list(self._adj_list[v].keys())

    def neighbor_items(self, v: int) -> Iterator[tuple[int, float]]:
        """Yield (neighbor, weight) pairs for vertex v."""
        self._validate_vertex(v)
        return iter(self._adj_list[v].items())

    def edge_list(self) -> list[tuple[int, int, float]]:
        """Return all undirected edges as (u, v, weight) with u < v."""
        edges: list[tuple[int, int, float]] = []
        for u in range(self._n):
            for v, w in self._adj_list[u].items():
                if u < v:
                    edges.append((u, v, w))
        return edges

    def is_symmetric(self) -> bool:
        """Verify that A = A^T and W = W^T."""
        return bool(
            np.array_equal(self._adj_matrix, self._adj_matrix.T)
            and np.allclose(self._weight_matrix, self._weight_matrix.T)
        )


def pairwise_distance_matrix(positions: np.ndarray) -> np.ndarray:
    """Compute the N x N Euclidean distance matrix D_{ij} = ||p_i - p_j||_2."""
    n = positions.shape[0]
    if n == 0:
        return np.empty((0, 0), dtype=np.float64)
    pos = np.asarray(positions, dtype=np.float64)
    sq_norms = np.sum(pos * pos, axis=1, keepdims=True)
    dist_sq = sq_norms + sq_norms.T - 2.0 * (pos @ pos.T)
    np.maximum(dist_sq, 0.0, out=dist_sq)
    np.fill_diagonal(dist_sq, 0.0)
    return np.sqrt(dist_sq)


def build_proximity_graph(positions: np.ndarray, radius: float) -> Graph:
    """Build a Random Geometric Graph from particle positions and interaction radius r.

    Definition:
        {u, v} in E iff u != v and ||p_u - p_v||_2 <= r.
        Edge weight equals Euclidean distance ||p_u - p_v||_2.
    """
    if radius < 0:
        raise ValueError(f"Radius must be >= 0, got {radius}.")
    n = positions.shape[0]
    g = Graph(n)
    if n <= 1:
        return g

    dist_matrix = pairwise_distance_matrix(positions)
    rows, cols = np.where(np.triu(dist_matrix <= radius, k=1))

    # Populate matrix and adjacency list in bulk for interactive speed at N <= 500.
    g._adj_matrix[rows, cols] = 1
    g._adj_matrix[cols, rows] = 1
    weights = dist_matrix[rows, cols]
    g._weight_matrix[rows, cols] = weights
    g._weight_matrix[cols, rows] = weights
    g._num_edges = int(len(rows))

    adj_list = g._adj_list
    for u, v, w in zip(rows.tolist(), cols.tolist(), weights.tolist()):
        adj_list[u][v] = w
        adj_list[v][u] = w

    return g


def build_erdos_renyi_graph(
    n: int,
    p: float,
    rng: np.random.Generator | None = None,
) -> Graph:
    """Build an Erdos-Renyi random graph G(n, p).

    Definition:
        Each unordered pair {u, v} with u < v is included independently
        with probability p in [0, 1] and unit weight 1.0.
    """
    if not (0.0 <= p <= 1.0):
        raise ValueError(f"Probability p must be in [0, 1], got {p}.")
    g = Graph(n)
    if n <= 1 or p == 0.0:
        return g

    generator = rng if rng is not None else np.random.default_rng(0)
    upper_tri_mask = np.triu(np.ones((n, n), dtype=bool), k=1)
    rand_vals = generator.random((n, n))
    rows, cols = np.where(upper_tri_mask & (rand_vals < p))

    g._adj_matrix[rows, cols] = 1
    g._adj_matrix[cols, rows] = 1
    g._weight_matrix[rows, cols] = 1.0
    g._weight_matrix[cols, rows] = 1.0
    g._num_edges = int(len(rows))

    adj_list = g._adj_list
    for u, v in zip(rows.tolist(), cols.tolist()):
        adj_list[u][v] = 1.0
        adj_list[v][u] = 1.0

    return g
