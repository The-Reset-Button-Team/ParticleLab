# Discrete Mathematics Project Report: Random Particle Generator

**Domain:** Computer Science — Graph Theory, Network Simulation, and Computational Modeling  
**Core Subtopics:** Simple Graphs, Degree & Handshaking Lemma, Paths & Connectivity, Equivalence Relations, Trees & Minimum Spanning Trees, Graph Coloring, and Random Graph Probability.

---

## 1. Mathematical Foundations & Proofs

### 1.1 Undirected Graphs, Degrees, and the Handshaking Lemma
**Definition.** A *simple undirected graph* is a pair $G = (V, E)$ where $V = \{0, 1, \dots, n-1\}$ is a finite set of vertices and $E \subseteq \binom{V}{2}$ is a set of unordered pairs $\{u, v\}$ with $u \neq v$. The *degree* of $v \in V$ is $\deg(v) = |\{u \in V : \{u, v\} \in E\}|$. Its *adjacency matrix* $A \in \{0, 1\}^{n \times n}$ satisfies $A_{uv} = 1 \iff \{u, v\} \in E$, $A = A^T$, $\operatorname{diag}(A) = 0$, and $|E| \le \binom{n}{2} = \frac{n(n-1)}{2}$.

**Theorem (Handshaking Lemma).** For any finite undirected graph $G = (V, E)$,
$$\sum_{v \in V} \deg(v) = 2|E|.$$

**Proof.** Consider the set of incidences $I = \{(v, e) \in V \times E : v \in e\}$. Counting $I$ by vertices yields $\sum_{v \in V} \deg(v)$, since each vertex $v$ belongs to $\deg(v)$ edges. Counting $I$ by edges yields $\sum_{e \in E} 2 = 2|E|$, since every edge $e = \{u, v\}$ has exactly two distinct endpoints. Equating both counts gives $\sum_{v \in V} \deg(v) = 2|E|$. $\blacksquare$

**Corollary (Odd-Degree Parity).** Every finite undirected graph has an even number of vertices of odd degree.  
*Proof sketch:* Partition $V$ into $V_{\text{even}}$ and $V_{\text{odd}}$. Then $\sum_{v \in V_{\text{odd}}} \deg(v) = 2|E| - \sum_{v \in V_{\text{even}}} \deg(v)$ is even. A sum of odd integers is even only if the number of terms $|V_{\text{odd}}|$ is even. $\blacksquare$

---

### 1.2 Paths, Connectivity, and Equivalence Relations
**Definition.** A *walk* of length $k$ from $u$ to $v$ is a sequence $(v_0, v_1, \dots, v_k)$ with $v_0 = u$, $v_k = v$, and $\{v_i, v_{i+1}\} \in E$. Define the binary relation $\sim$ on $V$ by $u \sim v$ iff there exists a walk (equivalently, a path) from $u$ to $v$.

**Theorem.** The reachability relation $\sim$ is an *equivalence relation* on $V$, and its equivalence classes are precisely the *connected components* of $G$, which partition $V$.

**Proof.**
1. *Reflexive:* For every $v \in V$, $(v)$ is a trivial walk of length $0$ from $v$ to $v$, so $v \sim v$.
2. *Symmetric:* If $u \sim v$ via walk $(v_0, v_1, \dots, v_k)$, then $(v_k, v_{k-1}, \dots, v_0)$ is a valid walk from $v$ to $u$ because $G$ is undirected, so $v \sim u$.
3. *Transitive:* If $u \sim v$ via walk $W_1$ and $v \sim w$ via walk $W_2$, concatenating $W_1$ and $W_2$ at $v$ yields a walk from $u$ to $w$, so $u \sim w$.

Because every equivalence relation partitions its underlying set into pairwise disjoint, non-empty equivalence classes whose union is $V$, the connected components form a partition of $V$. $\blacksquare$

---

### 1.3 Trees, Spanning Trees, and Correctness of Kruskal's Algorithm
**Definition.** A *tree* is a connected acyclic undirected graph. Any tree on $n \ge 1$ vertices has exactly $n - 1$ edges. A *Minimum Spanning Tree (MST)* of a connected weighted graph $(G, w)$ is a spanning tree $T$ minimizing $\sum_{e \in E(T)} w(e)$.

**Theorem (Cut Property & Kruskal's Correctness).** Let $S \subset V$ be any non-empty proper subset of vertices, and let $e = \{u, v\}$ be a minimum-weight edge crossing the cut $(S, V \setminus S)$. Then $e$ belongs to some MST of $G$. Consequently, Kruskal's algorithm (which processes edges in non-decreasing weight order and adds each edge connecting two distinct components) produces an MST.

**Proof sketch.** Suppose $T^*$ is an MST not containing $e = \{u, v\}$. Adding $e$ to $T^*$ creates a unique cycle $C$ containing both $u \in S$ and $v \in V \setminus S$. Thus $C$ must contain another edge $e' \neq e$ crossing $(S, V \setminus S)$. Since $e$ has minimum weight across the cut, $w(e) \le w(e')$. Replacing $e'$ with $e$ yields a spanning tree $T' = (T^* \setminus \{e'\}) \cup \{e\}$ with $w(T') \le w(T^*)$, so $T'$ is also an MST containing $e$. At each step where Kruskal's algorithm selects an edge $e = \{u, v\}$ between distinct Disjoint-Set components, $e$ is a minimum-weight edge crossing the cut defined by $u$'s current component, so by induction every chosen edge is safe and the resulting $n - 1$ acyclic edges form an MST. $\blacksquare$

---

### 1.4 Graph Coloring and the $\Delta(G) + 1$ Bound
**Definition.** A *proper $k$-coloring* is a function $c: V \to \{0, 1, \dots, k-1\}$ such that $c(u) \neq c(v)$ for every $\{u, v\} \in E$. The *chromatic number* $\chi(G)$ is the minimum such $k$.

**Theorem ($\Delta + 1$ Greedy Coloring Bound).** Let $\Delta(G) = \max_{v \in V} \deg(v)$. Greedy vertex coloring produces a proper coloring using at most $\Delta(G) + 1$ colors, so $\chi(G) \le \Delta(G) + 1$.

**Proof.** Consider any vertex $u \in V$ when it is colored by the greedy algorithm. At most $\deg(u) \le \Delta(G)$ neighbors of $u$ have already been colored, so at most $\Delta(G)$ colors from $\{0, 1, \dots, \Delta(G)\}$ appear among $N(u)$. By the Pigeonhole Principle, at least one color in $\{0, 1, \dots, \Delta(G)\}$ is unused among $u$'s neighbors, so $u$ is assigned a valid color $\le \Delta(G)$. Hence at most $\Delta(G) + 1$ colors are used in total. $\blacksquare$

---

### 1.5 Random Graphs, Euler Circuits, Walks, and Clustering
- **Random Geometric Graph $\text{RGG}(N, r)$:** $N$ points in $[0, W] \times [0, H]$ with $\{u, v\} \in E \iff \|p_u - p_v\|_2 \le r$. Expected degree ignoring boundaries is $(N - 1)\frac{\pi r^2}{WH}$.
- **Erdős–Rényi $G(n, p)$:** Each of the $\binom{n}{2}$ pairs is present independently with probability $p$. Degree distribution is $\text{Binomial}(n-1, p) \approx \text{Poisson}((n-1)p)$ for sparse graphs. The sharp connectivity threshold is $p^* = \frac{\ln n}{n}$.
- **Euler's Theorem:** A connected graph has an Euler circuit iff every vertex has even degree.
- **Matrix Walks & Triangles:** $(A^k)_{uv}$ counts walks of length $k$ between $u$ and $v$; $\frac{1}{6}\operatorname{tr}(A^3)$ counts triangles.

---

## 2. Concept-to-Implementation Mapping

| Discrete Math Concept | Module | Function / Class |
|---|---|---|
| Dynamic vertex set & Brownian walk in 2D | `src/particles.py` | `ParticleSystem`, `generate_particles`, `step_particles`, `bounce_particles` |
| Simple graph, adjacency list & matrix | `src/graph_core.py` | `Graph` (`add_edge`, `remove_edge`, `degree`, `neighbors`, `edge_list`, `is_symmetric`) |
| Random Geometric Graph $G_t = (V, E_t)$ | `src/graph_core.py` | `build_proximity_graph`, `pairwise_distance_matrix` |
| Erdős–Rényi Random Graph $G(n, p)$ | `src/graph_core.py` | `build_erdos_renyi_graph` |
| Graph traversals & connectivity partition | `src/algorithms.py` | `bfs`, `dfs`, `connected_components` |
| Shortest paths (unweighted & weighted) | `src/algorithms.py` | `shortest_path_unweighted`, `shortest_path_dijkstra` |
| Minimum Spanning Tree (Cut Property) | `src/algorithms.py` | `UnionFind`, `kruskal_mst`, `prim_mst` |
| Graph coloring & bipartiteness | `src/algorithms.py` | `greedy_coloring`, `is_bipartite` |
| Cycles & Euler circuits | `src/algorithms.py` | `has_cycle`, `has_euler_circuit` |
| Matrix walks & triangle counting | `src/algorithms.py` | `count_walks`, `count_triangles` |
| Clustering & diameter | `src/algorithms.py` | `local_clustering_coefficient`, `global_clustering_coefficient`, `largest_component_diameter` |
| Runtime theorem verification | `src/theorems.py` | `verify_all_theorems` (6 `check_*` functions) |
| Threshold, percolation & degree models | `src/experiments.py` | `run_er_connectivity_sweep`, `run_rgg_connectivity_and_percolation`, `binomial_pmf`, `poisson_pmf` |

---

## 3. Algorithm Complexity Table

| Algorithm | Time Complexity | Space Complexity |
|---|---|---|
| `bfs` / `dfs` / `connected_components` | $O(\|V\| + \|E\|)$ | $O(\|V\|)$ |
| `shortest_path_unweighted` | $O(\|V\| + \|E\|)$ | $O(\|V\|)$ |
| `shortest_path_dijkstra` | $O((\|V\| + \|E\|) \log \|V\|)$ | $O(\|V\|)$ |
| `kruskal_mst` | $O(\|E\| \log \|E\| + \|V\|)$ | $O(\|V\| + \|E\|)$ |
| `prim_mst` | $O((\|V\| + \|E\|) \log \|V\|)$ | $O(\|V\| + \|E\|)$ |
| `greedy_coloring` (largest-first) | $O(\|V\| \log \|V\| + \|E\|)$ | $O(\|V\|)$ |
| `is_bipartite` / `has_cycle` / `has_euler_circuit` | $O(\|V\| + \|E\|)$ | $O(\|V\|)$ |
| `count_triangles` ($\operatorname{tr}(A^3)/6$) | $O(\|V\|^3)$ | $O(\|V\|^2)$ |
| `count_walks` ($A^k$ binary exp.) | $O(\|V\|^3 \log k)$ | $O(\|V\|^2)$ |
| `local_clustering_coefficient(v)` | $O(\deg(v)^2)$ | $O(\deg(v))$ |
| `largest_component_diameter` (BFS) | $O(\|C_{\max}\|(\|V\| + \|E\|))$ | $O(\|V\|)$ |

---

## 4. Experiment Results

### 4.1 Connectivity Threshold in $G(n, p)$
As $p$ crosses $p^* = \frac{\ln n}{n}$ ($0.0461$ for $n = 100$), $P(\text{connected})$ transitions sharply from $0$ to $1$.

![Connectivity Threshold](docs/exp_connectivity_threshold.png)

### 4.2 Giant Component (Percolation) in $\text{RGG}(N, r)$
The largest component fraction $|C_{\max}| / N$ undergoes a percolation transition before full connectivity at $r^* \approx \sqrt{\frac{\text{Area}\cdot \ln N}{\pi N}}$.

![Giant Component](docs/exp_giant_component.png)

### 4.3 Expected Degree & Boundary Effect
Particles within distance $r$ of the box walls lose part of their interaction disk outside $[0, 100]^2$, so the measured mean degree lies consistently below the infinite-plane formula $(N - 1)\pi r^2 / \text{Area}$.

![Expected Degree](docs/exp_expected_degree.png)

### 4.4 Degree Distribution vs Binomial & Poisson
Empirical RGG degrees closely follow $\text{Binomial}(N-1, p_{\text{eff}})$ and $\text{Poisson}(\lambda)$.

![Degree Distribution](docs/exp_degree_distribution.png)

### 4.5 Dynamic Evolution Over Time
As particles perform a seeded random walk with reflecting walls, $|E_t|$, component count, and average degree fluctuate around stationary values.

![Time Series](docs/exp_time_series.png)

---

## 5. Limitations

1. **Boundary Effects:** Reflecting walls break spatial homogeneity near edges, lowering mean degree relative to a torus (periodic boundary conditions).
2. **Dense Matrix Scaling:** Storing $A \in \mathbb{R}^{N \times N}$ and computing $A^3$ takes $O(N^2)$ space and $O(N^3)$ time, which is fast for $N \le 500$ but would require sparse matrices / spatial hashing (e.g., cell lists or KD-trees) for $N \ge 10^4$.
3. **Greedy Coloring Suboptimality:** Greedy coloring guarantees $\le \Delta + 1$ colors but does not necessarily find the exact chromatic number $\chi(G)$ (which is NP-hard in general).

---

## 6. Viva Questions & Answers

1. **Q: Why does $\sum_{v \in V} \deg(v) = 2|E|$ always hold?**  
   **A:** Every undirected edge $\{u, v\}$ contributes $1$ to $\deg(u)$ and $1$ to $\deg(v)$, so summing all degrees double-counts every edge.

2. **Q: Why must the number of odd-degree vertices be even?**  
   **A:** Because $2|E|$ is even and the sum of even-degree vertices is even, the sum of odd-degree vertices must also be even, which requires an even number of odd-degree terms.

3. **Q: Why do connected components form a partition of $V$?**  
   **A:** Reachability ("there is a path from $u$ to $v$") is reflexive, symmetric, and transitive, so it is an equivalence relation; equivalence classes always partition the underlying set.

4. **Q: Why is Kruskal's algorithm guaranteed to find an MST?**  
   **A:** Each edge added by Kruskal is a minimum-weight edge crossing the cut between two distinct components, so by the Cut Property it is always part of an MST.

5. **Q: How does Union-Find keep Kruskal's algorithm fast?**  
   **A:** Path compression and union by rank reduce `find` and `union` to $O(\alpha(n))$ amortized time, making edge sorting $O(|E|\log|E|)$ the dominant cost.

6. **Q: Why does greedy coloring never exceed $\Delta(G) + 1$ colors?**  
   **A:** When coloring any vertex $v$, at most $\deg(v) \le \Delta(G)$ neighbors are already colored, leaving at least one free color in $\{0, \dots, \Delta(G)\}$.

7. **Q: How does BFS test bipartiteness in $O(|V| + |E|)$ time?**  
   **A:** A graph is bipartite iff it has no odd cycle, which holds iff BFS can 2-color every component without ever encountering an edge between two same-colored vertices.

8. **Q: Why does $\operatorname{tr}(A^3) / 6$ equal the number of triangles?**  
   **A:** $(A^3)_{vv}$ counts closed walks of length $3$ starting at $v$. Each triangle $\{u, v, w\}$ has $3$ starting vertices and $2$ traversal directions, contributing $6$ to $\operatorname{tr}(A^3)$.

9. **Q: What is the connectivity threshold for $G(n, p)$ and why?**  
   **A:** $p^* = \frac{\ln n}{n}$. Near this threshold, the expected number of isolated vertices $n(1-p)^{n-1} \approx n e^{-np}$ drops through $1$, marking the disappearance of the last isolated vertex.

10. **Q: Why is the measured mean degree in a 2D box smaller than $(n-1)\pi r^2 / \text{Area}$?**  
    **A:** Particles within distance $r$ of the box boundary have part of their radius-$r$ disk outside the box, reducing their expected number of neighbors (the boundary effect).
