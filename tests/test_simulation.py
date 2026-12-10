"""Unit tests for SimulationController and linear speed scaling (Part D)."""

import numpy as np
import pytest

from src.simulation import SimulationController


def test_controller_initial_state() -> None:
    ctrl = SimulationController(n=30, speed=2.0, seed=42)
    assert ctrl.step_count == 0
    assert not ctrl.running
    assert ctrl.mean_displacement == 0.0
    assert ctrl.graph.num_vertices == 30


def test_play_pause_and_step_ignored_while_running() -> None:
    ctrl = SimulationController(n=25, speed=2.0, seed=7)
    ctrl.play()
    assert ctrl.running
    # Step must be ignored while running.
    assert ctrl.step() is False
    assert ctrl.step_count == 0

    # Tick advances while running.
    assert ctrl.tick() is True
    assert ctrl.step_count == 1

    # Pause stops playback and allows step().
    ctrl.pause()
    assert not ctrl.running
    assert ctrl.tick() is False
    assert ctrl.step() is True
    assert ctrl.step_count == 2


def test_reset_restores_initial_state_and_stops_playback() -> None:
    ctrl = SimulationController(n=25, speed=2.5, seed=11)
    init_pos = ctrl.positions.copy()
    init_adj = ctrl.graph.adj_matrix.copy()

    ctrl.play()
    ctrl.tick()
    ctrl.tick()
    assert ctrl.step_count == 2

    ctrl.reset()
    assert not ctrl.running
    assert ctrl.step_count == 0
    assert ctrl.mean_displacement == 0.0
    assert np.array_equal(ctrl.positions, init_pos)
    assert np.array_equal(ctrl.graph.adj_matrix, init_adj)


def test_speed_applied_without_resetting_and_scales_linearly() -> None:
    ctrl_low = SimulationController(n=80, speed=1.5, seed=99)
    ctrl_high = SimulationController(n=80, speed=4.5, seed=99)

    ctrl_low.step()
    ctrl_high.step()

    # Mean displacement scales linearly with speed (ratio ~ 3.0, minor wall bounce tolerance).
    assert ctrl_low.mean_displacement > 0.0
    ratio = ctrl_high.mean_displacement / ctrl_low.mean_displacement
    assert ratio == pytest.approx(3.0, rel=0.12)

    # Updating speed mid-run takes effect on the very next step without resetting.
    ctrl_low.set_speed(6.0)
    assert ctrl_low.step_count == 1
    ctrl_low.step()
    assert ctrl_low.step_count == 2
    assert ctrl_low.mean_displacement == pytest.approx(6.0, rel=0.15)


def test_determinism_for_fixed_seed() -> None:
    c1 = SimulationController(n=35, speed=2.0, seed=1234)
    c2 = SimulationController(n=35, speed=2.0, seed=1234)
    for _ in range(10):
        c1.step()
        c2.step()
        assert np.array_equal(c1.positions, c2.positions)
        assert np.array_equal(c1.graph.adj_matrix, c2.graph.adj_matrix)


def test_erdos_renyi_fixed_vs_resample_mode() -> None:
    ctrl = SimulationController(n=30, p_er=0.2, seed=5, mode="Erdos-Renyi", resample_er=False)
    adj0 = ctrl.graph.adj_matrix.copy()
    pos0 = ctrl.positions.copy()
    ctrl.step()
    assert not np.array_equal(ctrl.positions, pos0)
    assert np.array_equal(ctrl.graph.adj_matrix, adj0)

    ctrl.set_mode("Erdos-Renyi", resample_er=True)
    ctrl.step()
    assert not np.array_equal(ctrl.graph.adj_matrix, adj0)
