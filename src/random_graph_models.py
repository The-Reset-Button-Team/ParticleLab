"""Member 1: Counting and Probability on Random Graphs.

Owner: Member 1

Covers degree sequences, Handshaking Lemma counting, expected edges C(n, 2)p,
expected geometric degree (n - 1) * pi * r^2 / Area, connectivity thresholds
p* = ln(n)/n and r*, and Binomial/Poisson degree distributions.
"""

from __future__ import annotations

import math

import numpy as np

from src.graph_core import Graph


def degree_sequence(graph: Graph) -> list[int]:
    """Owner: Member 1 — Return the sorted non-increasing degree sequence of G.

    Definition:
        d(G) = (deg(v_1), deg(v_2), ..., deg(v_n)) with deg(v_1) >= ... >= deg(v_n).

    Complexity:
        Time: O(|V| log |V|)
        Space: O(|V|)
    """
    return sorted((int(d) for d in graph.degrees()), reverse=True)


def handshaking_summary(graph: Graph) -> dict[str, int | bool]:
    """Owner: Member 1 — Compute Handshaking Lemma quantities on G.

    Definition:
        Verifies sum_{v in V} deg(v) = 2|E| and counts odd-degree vertices.

    Complexity:
        Time: O(|V|)
        Space: O(|V|)
    """
    degs = graph.degrees()
    deg_sum = int(np.sum(degs))
    two_e = 2 * graph.num_edges
    odd_count = int(np.sum(degs % 2 == 1))
    return {
        "sum_degrees": deg_sum,
        "two_e": two_e,
        "odd_degree_count": odd_count,
        "handshaking_holds": deg_sum == two_e,
        "odd_count_even": (odd_count % 2 == 0),
    }


def expected_er_edges(n: int, p: float) -> float:
    """Owner: Member 1 — Expected number of edges E[|E|] = C(n, 2) * p in G(n, p).

    Definition:
        By linearity of expectation over all C(n, 2) = n(n - 1)/2 unordered pairs,
        each present with probability p, E[|E|] = n(n - 1)p / 2.

    Complexity:
        Time: O(1)
        Space: O(1)
    """
    if n < 0 or not (0.0 <= p <= 1.0):
        raise ValueError("Require n >= 0 and p in [0, 1].")
    return (n * (n - 1) / 2.0) * p


def expected_rgg_degree(
    n: int, radius: float, width: float = 100.0, height: float = 100.0
) -> float:
    """Owner: Member 1 — Infinite-plane expected degree (n - 1) * pi * r^2 / Area.

    Definition:
        Ignoring boundary effects, a particle's radius-r disk covers fraction
        pi * r^2 / (width * height) of the box, yielding (n - 1) * pi * r^2 / Area
        expected neighbors.

    Complexity:
        Time: O(1)
        Space: O(1)
    """
    if n <= 1:
        return 0.0
    if radius < 0 or width <= 0 or height <= 0:
        raise ValueError("Require radius >= 0 and positive box dimensions.")
    return (n - 1) * math.pi * (radius ** 2) / (width * height)


def er_connectivity_threshold(n: int) -> float:
    """Owner: Member 1 — Theoretical Erdos-Renyi connectivity threshold p* = ln(n)/n.

    Definition:
        Sharp threshold where P(G(n, p) is connected) transitions from 0 to 1
        as the expected number of isolated vertices n(1 - p)^{n-1} crosses 1.

    Complexity:
        Time: O(1)
        Space: O(1)
    """
    if n <= 1:
        return 0.0
    return math.log(n) / n


def rgg_radius_threshold(
    n: int, width: float = 100.0, height: float = 100.0
) -> float:
    """Owner: Member 1 — Approximate RGG critical radius r* = sqrt(Area * ln(n) / (pi * n)).

    Definition:
        Radius at which pi * r^2 / Area matches the ln(n)/n connectivity threshold.

    Complexity:
        Time: O(1)
        Space: O(1)
    """
    if n <= 1:
        return 0.0
    return math.sqrt((width * height) * math.log(n) / (math.pi * n))


def binomial_degree_pmf(k_values: np.ndarray, n: int, p: float) -> np.ndarray:
    """Owner: Member 1 — Exact Binomial(n - 1, p) degree PMF for G(n, p).

    Definition:
        P(deg(v) = k) = C(n - 1, k) * p^k * (1 - p)^{n - 1 - k}.

    Complexity:
        Time: O(|k_values|)
        Space: O(|k_values|)
    """
    n_trials = max(0, n - 1)
    pmf = np.zeros(len(k_values), dtype=np.float64)
    if p <= 0.0:
        pmf[k_values == 0] = 1.0
        return pmf
    if p >= 1.0:
        pmf[k_values == n_trials] = 1.0
        return pmf
    for idx, k in enumerate(k_values):
        ki = int(k)
        if 0 <= ki <= n_trials:
            log_p = (
                math.lgamma(n_trials + 1)
                - math.lgamma(ki + 1)
                - math.lgamma(n_trials - ki + 1)
                + ki * math.log(p)
                + (n_trials - ki) * math.log(1.0 - p)
            )
            pmf[idx] = math.exp(log_p)
    return pmf


def poisson_degree_pmf(k_values: np.ndarray, lam: float) -> np.ndarray:
    """Owner: Member 1 — Poisson(lambda) degree PMF approximation for sparse graphs.

    Definition:
        P(deg(v) = k) = e^{-lambda} * lambda^k / k!, where lambda = E[deg(v)].

    Complexity:
        Time: O(|k_values|)
        Space: O(|k_values|)
    """
    pmf = np.zeros(len(k_values), dtype=np.float64)
    if lam <= 0.0:
        pmf[k_values == 0] = 1.0
        return pmf
    for idx, k in enumerate(k_values):
        ki = int(k)
        if ki >= 0:
            log_p = -lam + ki * math.log(lam) - math.lgamma(ki + 1)
            pmf[idx] = math.exp(log_p)
    return pmf
