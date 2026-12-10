"""Unit tests for src.particles."""

import numpy as np
import pytest

from src.particles import (
    ParticleSystem,
    bounce_particles,
    generate_particles,
    step_particles,
)


def test_generate_uniform_bounds_and_shape() -> None:
    rng = np.random.default_rng(123)
    pos, vel = generate_particles(100, width=80.0, height=60.0, speed=3.0, rng=rng)
    assert pos.shape == (100, 2)
    assert vel.shape == (100, 2)
    assert np.all(pos[:, 0] >= 0.0) and np.all(pos[:, 0] <= 80.0)
    assert np.all(pos[:, 1] >= 0.0) and np.all(pos[:, 1] <= 60.0)
    speeds = np.linalg.norm(vel, axis=1)
    assert np.allclose(speeds, 1.0)


def test_generate_clustered_bounds() -> None:
    rng = np.random.default_rng(99)
    pos, vel = generate_particles(
        150, width=100.0, height=100.0, speed=1.5, distribution="clustered", rng=rng
    )
    assert pos.shape == (150, 2)
    assert np.all(pos >= 0.0) and np.all(pos <= 100.0)
    assert vel.shape == (150, 2)


def test_bounce_reflects_positions_and_velocities() -> None:
    pos = np.array([[-2.0, 105.0], [50.0, -5.0], [102.0, 50.0]])
    vel = np.array([[-1.0, 2.0], [0.5, -3.0], [4.0, 0.0]])
    new_pos, new_vel = bounce_particles(pos, vel, width=100.0, height=100.0)

    assert np.allclose(new_pos, [[2.0, 95.0], [50.0, 5.0], [98.0, 50.0]])
    assert np.allclose(new_vel, [[1.0, -2.0], [0.5, 3.0], [-4.0, 0.0]])


def test_step_keeps_particles_inside_box() -> None:
    ps = ParticleSystem(n=80, width=50.0, height=50.0, speed=5.0, seed=7)
    for _ in range(50):
        pos = ps.step()
        assert np.all(pos >= 0.0)
        assert np.all(pos <= 50.0)
    assert ps.time_step == 50


def test_zero_particles_and_invalid_inputs() -> None:
    ps = ParticleSystem(n=0, seed=1)
    assert ps.positions.shape == (0, 2)
    assert ps.step().shape == (0, 2)

    with pytest.raises(ValueError):
        generate_particles(-1)
    with pytest.raises(ValueError):
        generate_particles(10, width=0.0)
    with pytest.raises(ValueError):
        generate_particles(10, distribution="invalid")  # type: ignore[arg-type]
