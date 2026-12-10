"""Cross-validation tests comparing from-scratch algorithms against networkx
on >= 200 random graphs (both Random Geometric Graphs and Erdos-Renyi graphs).
"""

import networkx as nx
import numpy as np
import pytest

from src.algorithms import (
    connected_components,
    count_triangles,
    global_clustering_coefficient,
    has_euler_circuit,
    is_bipartite,
    kruskal_mst,
    prim_mst,
    shortest_path_dijkstra,
    shortest_path_unweighted,
)
from src.graph_core import Graph, build_erdos_renyi_graph, build_proximity_graph
from src.particles import generate_particles


def _to_nx(g: Graph) -> nx.Graph:
    nxg = nx.Graph()
    nxg.add_nodes_from(range(g.num_vertices))
    for u, v, w in g.edge_list():
        nxg.add_edge(u, v, weight=w)
    return nxg


def _generate_220_random_graphs() -> list[Graph]:
    rng = np.random.default_rng(12345)
    graphs: list[Graph] = []

    # 110 Random Geometric Graphs of varying N and r.
    for i in range(110):
        n = int(rng.integers(5, 35))
        radius = float(rng.uniform(10.0, 45.0))
        pos, _ = generate_particles(n, width=100.0, height=100.0, rng=rng)
        graphs.append(build_proximity_graph(pos, radius=radius))

    # 110 Erdos-Renyi Graphs of varying n and p.
    for i in range(110):
        n = int(rng.integers(5, 35))
        p = float(rng.uniform(0.0, 0.6))
        graphs.append(build_erdos_renyi_graph(n, p, rng=rng))

    return graphs


def test_cross_validate_220_random_graphs_against_networkx() -> None:
    graphs = _generate_220_random_graphs()
    assert len(graphs) >= 200

    rng = np.random.default_rng(999)
    for g in graphs:
        nxg = _to_nx(g)

        # 1. Connected components
        my_comps = [set(c) for c in connected_components(g)]
        nx_comps = list(nx.connected_components(nxg))
        assert sorted(my_comps, key=lambda s: (len(s), min(s))) == sorted(
            nx_comps, key=lambda s: (len(s), min(s))
        )

        # 2. Shortest paths (unweighted & weighted) on a random pair (u, v)
        u = int(rng.integers(0, g.num_vertices))
        v = int(rng.integers(0, g.num_vertices))
        my_unw = shortest_path_unweighted(g, u, v)
        my_dij = shortest_path_dijkstra(g, u, v)
        if nx.has_path(nxg, u, v):
            nx_unw_len = nx.shortest_path_length(nxg, u, v)
            nx_w_len = nx.shortest_path_length(nxg, u, v, weight="weight")
            assert my_unw is not None and len(my_unw) - 1 == nx_unw_len
            assert my_dij is not None and my_dij[0] == pytest.approx(nx_w_len)
        else:
            assert my_unw is None
            assert my_dij is None

        # 3. MST total weight (Kruskal & Prim vs NetworkX)
        nx_mst = nx.minimum_spanning_tree(nxg, weight="weight")
        nx_mst_weight = sum(d["weight"] for _, _, d in nx_mst.edges(data=True))
        kw, k_edges = kruskal_mst(g)
        pw, p_edges = prim_mst(g)
        assert kw == pytest.approx(nx_mst_weight)
        assert pw == pytest.approx(nx_mst_weight)
        assert len(k_edges) == nx_mst.number_of_edges()
        assert len(p_edges) == nx_mst.number_of_edges()

        # 4. Triangle count
        nx_triangles = sum(nx.triangles(nxg).values()) // 3
        assert count_triangles(g) == nx_triangles

        # 5. Bipartiteness
        my_bip, _ = is_bipartite(g)
        assert my_bip == nx.is_bipartite(nxg)

        # 6. Global clustering (transitivity) & Euler circuit
        assert global_clustering_coefficient(g) == pytest.approx(nx.transitivity(nxg))
        assert has_euler_circuit(g) == nx.is_eulerian(nxg)
