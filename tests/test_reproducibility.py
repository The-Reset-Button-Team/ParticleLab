"""Reproducibility tests verifying seeded determinism across runs."""

import numpy as np

from src.graph_core import build_erdos_renyi_graph, build_proximity_graph
from src.particles import ParticleSystem


def test_particle_and_graph_sequence_reproducibility() -> None:
    ps1 = ParticleSystem(n=40, width=100.0, height=100.0, speed=2.5, seed=2026)
    ps2 = ParticleSystem(n=40, width=100.0, height=100.0, speed=2.5, seed=2026)

    for _ in range(25):
        g1 = build_proximity_graph(ps1.positions, radius=20.0)
        g2 = build_proximity_graph(ps2.positions, radius=20.0)
        assert np.array_equal(ps1.positions, ps2.positions)
        assert np.array_equal(g1.adj_matrix, g2.adj_matrix)
        assert g1.edge_list() == g2.edge_list()
        ps1.step()
        ps2.step()


def test_different_seeds_diverge() -> None:
    ps1 = ParticleSystem(n=30, seed=1)
    ps2 = ParticleSystem(n=30, seed=2)
    assert not np.allclose(ps1.positions, ps2.positions)


def test_erdos_renyi_reproducibility() -> None:
    g1 = build_erdos_renyi_graph(50, 0.15, np.random.default_rng(77))
    g2 = build_erdos_renyi_graph(50, 0.15, np.random.default_rng(77))
    assert np.array_equal(g1.adj_matrix, g2.adj_matrix)
    assert g1.edge_list() == g2.edge_list()
