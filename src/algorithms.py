"""Facade re-exporting all hand-written algorithms from the 4 member modules.

Preserves backward-compatible imports across tests and scripts while
attributing ownership to Member 1..4 modules.
"""

from src.coloring_euler import (
    greedy_coloring,
    has_cycle,
    has_euler_circuit,
    has_euler_path,
    is_bipartite,
)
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
from src.random_graph_models import (
    binomial_degree_pmf,
    degree_sequence,
    er_connectivity_threshold,
    expected_er_edges,
    expected_rgg_degree,
    handshaking_summary,
    poisson_degree_pmf,
    rgg_radius_threshold,
)
from src.trees_and_paths import (
    UnionFind,
    kruskal_mst,
    largest_component_diameter,
    prim_mst,
    shortest_path_dijkstra,
    shortest_path_unweighted,
)

__all__ = [
    "UnionFind",
    "average_clustering_coefficient",
    "bfs",
    "binomial_degree_pmf",
    "connected_components",
    "count_triangles",
    "count_walks",
    "degree_sequence",
    "dfs",
    "er_connectivity_threshold",
    "expected_er_edges",
    "expected_rgg_degree",
    "global_clustering_coefficient",
    "greedy_coloring",
    "handshaking_summary",
    "has_cycle",
    "has_euler_circuit",
    "has_euler_path",
    "is_bipartite",
    "kruskal_mst",
    "largest_component_diameter",
    "local_clustering_coefficient",
    "poisson_degree_pmf",
    "prim_mst",
    "rgg_radius_threshold",
    "shortest_path_dijkstra",
    "shortest_path_unweighted",
    "warshall_transitive_closure",
]
