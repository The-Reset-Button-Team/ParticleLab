"""2D particle simulation with seeded random walk / Brownian motion and reflecting walls.

Owner: Member 1

Mathematical model:
    Each particle i in V = {0, 1, ..., N - 1} has position p_i(t) in [0, W] x [0, H]
    and unit direction u_i(t) in S^1. At each discrete time step t -> t + dt,
    the direction undergoes a seeded Gaussian perturbation, is re-normalized to
    unit length, and the position updates as:
        p_i(t + dt) = bounce(p_i(t) + u_i(t + dt) * speed * dt).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

DistributionMode = Literal["uniform", "clustered"]


def bounce_particles(
    positions: np.ndarray,
    velocities: np.ndarray,
    width: float,
    height: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Owner: Member 1 — Apply reflecting boundary conditions on [0, W] x [0, H].

    Definition:
        For each coordinate c in {x, y} with upper bound L in {width, height}:
        if c < 0 then c <- -c and v_c <- -v_c;
        if c > L then c <- 2L - c and v_c <- -v_c.

    Complexity:
        Time: O(N) (in expectation for bounded step sizes)
        Space: O(N)
    """
    pos = np.array(positions, dtype=np.float64, copy=True)
    vel = np.array(velocities, dtype=np.float64, copy=True)
    bounds = (width, height)

    for axis, limit in enumerate(bounds):
        if limit <= 0:
            raise ValueError(f"Box dimension must be positive, got {limit}.")
        while True:
            low_mask = pos[:, axis] < 0.0
            high_mask = pos[:, axis] > limit
            if not np.any(low_mask) and not np.any(high_mask):
                break
            if np.any(low_mask):
                pos[low_mask, axis] = -pos[low_mask, axis]
                vel[low_mask, axis] = -vel[low_mask, axis]
            if np.any(high_mask):
                pos[high_mask, axis] = 2.0 * limit - pos[high_mask, axis]
                vel[high_mask, axis] = -vel[high_mask, axis]

    return pos, vel


def generate_particles(
    n: int,
    width: float = 100.0,
    height: float = 100.0,
    speed: float = 2.0,
    distribution: DistributionMode = "uniform",
    rng: np.random.Generator | None = None,
    num_clusters: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Owner: Member 1 — Generate N initial particle positions and unit directions.

    Definition:
        - Uniform: p_i ~ Uniform([0, W] x [0, H]).
        - Clustered: p_i ~ N(c_{k(i)}, sigma^2 I_2) around k random cluster
          centers, reflected into [0, W] x [0, H].
        - Directions: u_i = (cos(theta_i), sin(theta_i)), theta_i ~ Uniform(0, 2*pi).

    Complexity:
        Time: O(N)
        Space: O(N)
    """
    if n < 0:
        raise ValueError(f"Number of particles n must be >= 0, got {n}.")
    if width <= 0 or height <= 0:
        raise ValueError("Box width and height must be positive.")
    if speed < 0:
        raise ValueError(f"Speed must be >= 0, got {speed}.")

    generator = rng if rng is not None else np.random.default_rng(0)

    if n == 0:
        return np.empty((0, 2), dtype=np.float64), np.empty((0, 2), dtype=np.float64)

    if distribution == "uniform":
        positions = np.column_stack(
            (
                generator.uniform(0.0, width, size=n),
                generator.uniform(0.0, height, size=n),
            )
        )
    elif distribution == "clustered":
        k = num_clusters if num_clusters is not None else max(2, min(6, n // 10 + 1))
        k = max(1, min(k, n))
        centers = np.column_stack(
            (
                generator.uniform(0.15 * width, 0.85 * width, size=k),
                generator.uniform(0.15 * height, 0.85 * height, size=k),
            )
        )
        assignments = generator.integers(0, k, size=n)
        sigma = 0.08 * min(width, height)
        offsets = generator.normal(0.0, sigma, size=(n, 2))
        positions = centers[assignments] + offsets
    else:
        raise ValueError(f"Unknown distribution '{distribution}'.")

    angles = generator.uniform(0.0, 2.0 * np.pi, size=n)
    unit_dirs = np.column_stack((np.cos(angles), np.sin(angles)))
    positions, unit_dirs = bounce_particles(positions, unit_dirs, width, height)
    # Keep unit_dirs normalized; speed scales displacement in step_particles.
    return positions, unit_dirs


def step_particles(
    positions: np.ndarray,
    velocities: np.ndarray,
    width: float,
    height: float,
    speed: float,
    rng: np.random.Generator,
    dt: float = 1.0,
    brownian_noise: float = 0.5,
) -> tuple[np.ndarray, np.ndarray]:
    """Owner: Member 1 — Advance particles by x += v * speed * dt with reflecting walls.

    Definition:
        u_i(t + dt) = normalize(u_i(t) + eta_i), eta_i ~ N(0, brownian_noise^2 I_2),
        p_i(t + dt) = bounce(p_i(t) + u_i(t + dt) * speed * dt).

    Complexity:
        Time: O(N)
        Space: O(N)
    """
    n = positions.shape[0]
    if n == 0:
        return positions.copy(), velocities.copy()

    if speed == 0.0:
        return positions.copy(), velocities.copy()

    # Normalize incoming direction in case caller passed scaled velocities.
    in_norms = np.linalg.norm(velocities, axis=1, keepdims=True)
    unit_vel = np.where(in_norms > 1e-12, velocities / np.maximum(in_norms, 1e-12), 0.0)

    noise = rng.normal(0.0, brownian_noise, size=(n, 2))
    new_dir = unit_vel + noise

    norms = np.linalg.norm(new_dir, axis=1, keepdims=True)
    zero_mask = norms[:, 0] < 1e-12
    if np.any(zero_mask):
        angles = rng.uniform(0.0, 2.0 * np.pi, size=int(np.sum(zero_mask)))
        new_dir[zero_mask] = np.column_stack((np.cos(angles), np.sin(angles)))
        norms = np.linalg.norm(new_dir, axis=1, keepdims=True)

    new_dir = new_dir / norms
    new_pos = positions + new_dir * (speed * dt)
    return bounce_particles(new_pos, new_dir, width, height)


@dataclass
class ParticleSystem:
    """Owner: Member 1 — Stateful 2D particle system with reproducible seeded dynamics.

    Represents the vertex set V = {0, ..., n - 1} embedded in [0, width] x [0, height].
    """

    n: int
    width: float = 100.0
    height: float = 100.0
    speed: float = 2.0
    seed: int = 42
    distribution: DistributionMode = "uniform"
    dt: float = 1.0
    brownian_noise: float = 0.5
    rng: np.random.Generator = field(init=False, repr=False)
    positions: np.ndarray = field(init=False)
    velocities: np.ndarray = field(init=False)
    time_step: int = field(default=0, init=False)
    last_mean_displacement: float = field(default=0.0, init=False)

    def __post_init__(self) -> None:
        self.reset(seed=self.seed)

    def set_speed(self, speed: float) -> None:
        """Owner: Member 1 — Update particle speed without resetting state.

        Complexity: Time O(1), Space O(1).
        """
        if speed < 0:
            raise ValueError(f"Speed must be >= 0, got {speed}.")
        self.speed = float(speed)

    def reset(self, seed: int | None = None) -> None:
        """Owner: Member 1 — Re-initialize particles from a fresh seeded Generator.

        Complexity: Time O(N), Space O(N).
        """
        if seed is not None:
            self.seed = seed
        self.rng = np.random.default_rng(self.seed)
        self.positions, self.velocities = generate_particles(
            n=self.n,
            width=self.width,
            height=self.height,
            speed=self.speed,
            distribution=self.distribution,
            rng=self.rng,
        )
        self.time_step = 0
        self.last_mean_displacement = 0.0

    def step(self) -> np.ndarray:
        """Owner: Member 1 — Advance the particle system by one time step.

        Complexity: Time O(N), Space O(N).
        """
        prev_pos = self.positions
        self.positions, self.velocities = step_particles(
            positions=self.positions,
            velocities=self.velocities,
            width=self.width,
            height=self.height,
            speed=self.speed,
            rng=self.rng,
            dt=self.dt,
            brownian_noise=self.brownian_noise,
        )
        if self.n > 0:
            self.last_mean_displacement = float(
                np.mean(np.linalg.norm(self.positions - prev_pos, axis=1))
            )
        else:
            self.last_mean_displacement = 0.0
        self.time_step += 1
        return self.positions.copy()
