"""Pure-Python simulation controller independent of Streamlit.

Owner: Member 3

Manages playback state (running/paused), step execution, parameter updates
(without unwanted resets), and dynamic graph construction for both
Random Geometric and Erdos-Renyi modes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from src.graph_core import Graph, build_erdos_renyi_graph, build_proximity_graph
from src.particles import DistributionMode, ParticleSystem

GraphMode = Literal["Geometric", "Erdos-Renyi"]


@dataclass
class SimulationController:
    """Owner: Member 3 — Stateful simulation controller for dynamic graph evolution.

    Definition:
        Coordinates a ParticleSystem P_t with a graph builder G_t = (V, E_t),
        supporting play(), pause(), step() (only while paused), tick() (while
        running), and reset().
    """

    n: int = 60
    radius: float = 18.0
    p_er: float = 0.08
    speed: float = 2.5
    seed: int = 42
    distribution: DistributionMode = "uniform"
    mode: GraphMode = "Geometric"
    resample_er: bool = False
    width: float = 100.0
    height: float = 100.0
    running: bool = field(default=False, init=False)
    ps: ParticleSystem = field(init=False)
    graph: Graph = field(init=False)
    _er_graph: Graph = field(init=False, repr=False)
    _er_rng: np.random.Generator = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.ps = ParticleSystem(
            n=self.n,
            width=self.width,
            height=self.height,
            speed=self.speed,
            seed=self.seed,
            distribution=self.distribution,
        )
        self._init_er_graph()
        self._rebuild_graph()

    def _init_er_graph(self) -> None:
        self._er_rng = np.random.default_rng(self.seed + 10_000)
        self._er_graph = build_erdos_renyi_graph(self.n, self.p_er, rng=self._er_rng)

    def _rebuild_graph(self, force_resample_er: bool = False) -> None:
        if self.mode == "Geometric":
            self.graph = build_proximity_graph(self.ps.positions, radius=self.radius)
        else:
            if self.resample_er or force_resample_er:
                self._er_graph = build_erdos_renyi_graph(
                    self.n, self.p_er, rng=self._er_rng
                )
            self.graph = self._er_graph

    @property
    def step_count(self) -> int:
        """Owner: Member 3 — Return current discrete time step t. Time: O(1)."""
        return self.ps.time_step

    @property
    def positions(self) -> np.ndarray:
        """Owner: Member 3 — Return current particle positions (N, 2). Time: O(1)."""
        return self.ps.positions

    @property
    def mean_displacement(self) -> float:
        """Owner: Member 3 — Return mean Euclidean displacement on last step. Time: O(1)."""
        return self.ps.last_mean_displacement

    def play(self) -> None:
        """Owner: Member 3 — Start continuous playback. Time: O(1)."""
        self.running = True

    def pause(self) -> None:
        """Owner: Member 3 — Pause playback while preserving state. Time: O(1)."""
        self.running = False

    def step(self) -> bool:
        """Owner: Member 3 — Advance exactly one step (ignored while running).

        Complexity: Time O(N^2) in Geometric mode, O(N) in fixed Erdos-Renyi mode.
        """
        if self.running:
            return False
        self.ps.step()
        self._rebuild_graph()
        return True

    def tick(self) -> bool:
        """Owner: Member 3 — Advance one playback frame when running is True.

        Complexity: Time O(N^2) in Geometric mode, O(N) in fixed Erdos-Renyi mode.
        """
        if not self.running:
            return False
        self.ps.step()
        self._rebuild_graph()
        return True

    def reset(
        self,
        n: int | None = None,
        seed: int | None = None,
        distribution: DistributionMode | None = None,
    ) -> None:
        """Owner: Member 3 — Stop playback and restore initial state for seed/params.

        Complexity: Time O(N^2).
        """
        self.running = False
        if n is not None:
            self.n = n
            self.ps.n = n
        if seed is not None:
            self.seed = seed
        if distribution is not None:
            self.distribution = distribution
            self.ps.distribution = distribution
        self.ps.set_speed(self.speed)
        self.ps.reset(seed=self.seed)
        self._init_er_graph()
        self._rebuild_graph()

    def set_speed(self, speed: float) -> None:
        """Owner: Member 3 — Update speed without resetting simulation. Time: O(1)."""
        self.speed = float(speed)
        self.ps.set_speed(self.speed)

    def set_radius(self, radius: float) -> None:
        """Owner: Member 3 — Update radius r and refresh Geometric graph. Time: O(N^2)."""
        if abs(radius - self.radius) > 1e-12:
            self.radius = float(radius)
            if self.mode == "Geometric":
                self._rebuild_graph()

    def set_p_er(self, p_er: float) -> None:
        """Owner: Member 3 — Update Erdos-Renyi p and resample ER graph. Time: O(N^2)."""
        if abs(p_er - self.p_er) > 1e-12:
            self.p_er = float(p_er)
            self._er_graph = build_erdos_renyi_graph(self.n, self.p_er, rng=self._er_rng)
            if self.mode == "Erdos-Renyi":
                self.graph = self._er_graph

    def set_mode(self, mode: GraphMode, resample_er: bool | None = None) -> None:
        """Owner: Member 3 — Switch graph mode or ER resampling without resetting particles.

        Complexity: Time O(N^2) when rebuilding Geometric graph, O(1) otherwise.
        """
        changed = False
        if mode != self.mode:
            self.mode = mode
            changed = True
        if resample_er is not None and resample_er != self.resample_er:
            self.resample_er = resample_er
        if changed:
            self._rebuild_graph()
