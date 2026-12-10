"""Property tests for runtime theorem verification in src.theorems."""

import numpy as np

from src.graph_core import Graph, build_erdos_renyi_graph, build_proximity_graph
from src.particles import ParticleSystem
from src.theorems import verify_all_theorems


def test_theorems_hold_across_dynamic_simulation() -> None:
    for dist in ("uniform", "clustered"):
        ps = ParticleSystem(n=60, width=100.0, height=100.0, speed=3.0, seed=42, distribution=dist)  # type: ignore[arg-type]
        for _ in range(15):
            g = build_proximity_graph(ps.positions, radius=18.0)
            results = verify_all_theorems(g)
            assert len(results) == 6
            for res in results:
                assert res.passed, f"{res.name} failed: {res.details}"
            ps.step()


def test_theorems_hold_across_erdos_renyi_samples() -> None:
    rng = np.random.default_rng(101)
    for p in (0.0, 0.05, 0.2, 0.5, 1.0):
        g = build_erdos_renyi_graph(45, p, rng=rng)
        results = verify_all_theorems(g)
        for res in results:
            assert res.passed, f"{res.name} failed at p={p}: {res.details}"


def test_theorems_detect_corrupted_graph() -> None:
    g = Graph(4)
    g.add_edge(0, 1)
    # Manually corrupt symmetry of adjacency matrix to ensure check catches it.
    g._adj_matrix[2, 3] = 1
    results = {r.name: r for r in verify_all_theorems(g)}
    assert not results["Edge Bound & Matrix Invariants"].passed


def test_empty_graph_theorems() -> None:
    g = Graph(0)
    results = verify_all_theorems(g)
    assert all(r.passed for r in results)
