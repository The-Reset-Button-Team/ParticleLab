"""Build script for docs/Team_Study_Guide.docx.

Generates architecture/data-flow/integration diagrams as PNGs and builds
a structured, equal-length 4-member Word study guide using python-docx.

Run:
    python docs/build_team_guide.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


# ---------------------------------------------------------------------------
# 1. Diagram Generation (Matplotlib -> PNG)
# ---------------------------------------------------------------------------
def _draw_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    facecolor: str,
    edgecolor: str = "#1e293b",
) -> None:
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=1.4,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color="#0f172a",
    )


def _draw_arrow(ax: plt.Axes, x1: float, y1: float, x2: float, y2: float) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops={"arrowstyle": "->", "lw": 1.5, "color": "#334155"},
    )


def generate_diagrams() -> tuple[Path, Path, Path]:
    DOCS.mkdir(parents=True, exist_ok=True)

    # Architecture diagram
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _draw_box(ax, 0.04, 0.72, 0.24, 0.18, "Member 1\nsrc/particles.py\nsrc/random_graph_models.py", "#dbeafe")
    _draw_box(ax, 0.38, 0.72, 0.24, 0.18, "Member 2\nsrc/graph_core.py\nsrc/connectivity.py", "#dcfce7")
    _draw_box(ax, 0.72, 0.72, 0.24, 0.18, "Member 3\nsrc/trees_and_paths.py\nsrc/simulation.py", "#fef3c7")
    _draw_box(ax, 0.38, 0.40, 0.24, 0.18, "Member 4\nsrc/coloring_euler.py\ntests/ & Exports", "#fce7f3")
    _draw_box(ax, 0.25, 0.08, 0.50, 0.18, "Streamlit Interactive App (app/main.py)\nLive Simulation + 4 Concept Tabs + Experiments", "#e2e8f0")
    _draw_arrow(ax, 0.16, 0.72, 0.38, 0.26)
    _draw_arrow(ax, 0.50, 0.72, 0.50, 0.58)
    _draw_arrow(ax, 0.50, 0.40, 0.50, 0.26)
    _draw_arrow(ax, 0.84, 0.72, 0.62, 0.26)
    ax.set_title("System Architecture: Random Particle Generator", fontsize=11, fontweight="bold")
    p_arch = DOCS / "diag_architecture.png"
    fig.tight_layout()
    fig.savefig(p_arch, dpi=150)
    plt.close(fig)

    # Data flow diagram
    fig, ax = plt.subplots(figsize=(8.2, 2.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _draw_box(ax, 0.02, 0.30, 0.19, 0.40, "1. Controls\nPlay/Pause/Step\nSpeed & Seed", "#e0e7ff")
    _draw_box(ax, 0.27, 0.30, 0.20, 0.40, "2. ParticleSystem\nx += v * speed * dt\nReflecting Walls", "#dbeafe")
    _draw_box(ax, 0.53, 0.30, 0.20, 0.40, "3. Graph Builder\nRGG ||p_u-p_v||<=r\nor Fixed G(n,p)", "#dcfce7")
    _draw_box(ax, 0.79, 0.30, 0.19, 0.40, "4. Algorithms & UI\nPlotly + Overlays\n4 Concept Tabs", "#fef3c7")
    _draw_arrow(ax, 0.21, 0.50, 0.27, 0.50)
    _draw_arrow(ax, 0.47, 0.50, 0.53, 0.50)
    _draw_arrow(ax, 0.73, 0.50, 0.79, 0.50)
    ax.set_title("Per-Step Simulation Data Flow", fontsize=11, fontweight="bold")
    p_flow = DOCS / "diag_dataflow.png"
    fig.tight_layout()
    fig.savefig(p_flow, dpi=150)
    plt.close(fig)

    # Integration diagram
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _draw_box(ax, 0.05, 0.68, 0.40, 0.22, "Member 1: Counting & Probability\nDegrees, Handshaking, Thresholds, Particles", "#dbeafe")
    _draw_box(ax, 0.55, 0.68, 0.40, 0.22, "Member 2: Relations & Connectivity\nBFS/DFS, Equivalence, Warshall, Triangles", "#dcfce7")
    _draw_box(ax, 0.05, 0.10, 0.40, 0.22, "Member 3: Trees & Weighted Paths\nKruskal, Prim, Dijkstra, SimulationController", "#fef3c7")
    _draw_box(ax, 0.55, 0.10, 0.40, 0.22, "Member 4: Coloring & Special Walks\nGreedy Coloring, Bipartite, Euler, Pytest", "#fce7f3")
    _draw_box(ax, 0.33, 0.42, 0.34, 0.16, "Shared Graph(V, E)\napp/main.py", "#f1f5f9")
    _draw_arrow(ax, 0.25, 0.68, 0.42, 0.58)
    _draw_arrow(ax, 0.75, 0.68, 0.58, 0.58)
    _draw_arrow(ax, 0.25, 0.32, 0.42, 0.42)
    _draw_arrow(ax, 0.75, 0.32, 0.58, 0.42)
    ax.set_title("How the Four Member Parts Fit Together", fontsize=11, fontweight="bold")
    p_int = DOCS / "diag_integration.png"
    fig.tight_layout()
    fig.savefig(p_int, dpi=150)
    plt.close(fig)

    return p_arch, p_flow, p_int


# ---------------------------------------------------------------------------
# 2. Word Styling Helpers
# ---------------------------------------------------------------------------
def _add_page_number_footer(doc: Document) -> None:
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run("Random Particle Generator — Team Study Guide   |   Page ")
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(100, 116, 139)

        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        p._p.append(fld)


def _style_table(table: Any, header_hex: str = "1E3A8A") -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            if row_idx == 0:
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{header_hex}"/>')
                cell._tc.get_or_add_tcPr().append(shading)
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(255, 255, 255)
                        r.font.size = Pt(9.5)
            else:
                if row_idx % 2 == 0:
                    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
                    cell._tc.get_or_add_tcPr().append(shading)
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9.0)


def _add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for c, h in enumerate(headers):
        table.rows[0].cells[c].text = h
    for r_idx, row_vals in enumerate(rows, start=1):
        for c, val in enumerate(row_vals):
            table.rows[r_idx].cells[c].text = val
    _style_table(table)
    doc.add_paragraph("")


def _add_code_block(doc: Document, code: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(code)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)


def _count_words(text_parts: list[str]) -> int:
    return sum(len(t.split()) for t in text_parts)


# ---------------------------------------------------------------------------
# 3. Four Equal-Length Member Chapter Specs
# ---------------------------------------------------------------------------
MEMBER_CHAPTERS: list[dict[str, Any]] = [
    {
        "member": "Member 1",
        "title": "Counting and Probability on Graphs",
        "tab_name": "Counting & Probability",
        "files": "src/random_graph_models.py, src/particles.py, src/experiments.py",
        "tech": "NumPy vectorized arrays, seeded np.random.Generator, uniform & clustered particle initialization, and specular reflecting walls.",
        "theory": (
            "A finite simple graph G = (V, E) has vertex set V = {0, ..., n - 1} and edge set E subset of C(V, 2), "
            "where C(n, 2) = n(n - 1)/2 is the maximum possible number of undirected edges. The degree deg(v) counts "
            "edges incident to v, and sorting all degrees in non-increasing order gives the degree sequence d(G). "
            "In an Erdos-Renyi graph G(n, p), each of the C(n, 2) pairs is included independently with probability p, "
            "so the degree of any single vertex follows Binomial(n - 1, p), which is closely approximated by Poisson(lambda) "
            "with lambda = (n - 1)p when n is large and p is small. In a Random Geometric Graph RGG(N, r) on a box of "
            "area A = W * H, a particle's interaction disk has area pi * r^2, giving an infinite-plane expected degree "
            "of (N - 1) * pi * r^2 / A. Near the box walls, part of the disk falls outside [0, W] x [0, H], creating "
            "the boundary effect that slightly lowers the observed mean degree.\n\n"
            "Worked Example: Let n = 5 and p = 0.4 in G(5, 0.4). There are C(5, 2) = 10 possible edges, so the expected "
            "number of edges is E[|E|] = 10 * 0.4 = 4.0, and the expected degree of each vertex is (5 - 1) * 0.4 = 1.6. "
            "If a specific realization has degrees (3, 2, 2, 1, 0), then sum(deg) = 8 = 2 * 4 = 2|E|, and the number of "
            "odd-degree vertices is 2 (vertices with degrees 3 and 1), which is even."
        ),
        "theorem_name": "Handshaking Lemma & Odd-Degree Parity Corollary",
        "proof": (
            "Theorem: For every finite undirected graph G = (V, E), sum_{v in V} deg(v) = 2|E|.\n"
            "Proof (Double Counting): Define the incidence set I = {(v, e) in V x E : v in e}. "
            "First, group pairs in I by vertex v: each vertex v appears in exactly deg(v) pairs, so |I| = sum_{v in V} deg(v). "
            "Second, group pairs in I by edge e: every undirected edge e = {u, w} has two distinct endpoints u and w, "
            "so e contributes 2 pairs to I, giving |I| = 2|E|. Equating the two counts yields sum_{v in V} deg(v) = 2|E|. QED.\n"
            "Corollary: Partition V into V_even and V_odd. Then sum_{v in V_odd} deg(v) = 2|E| - sum_{v in V_even} deg(v). "
            "Since 2|E| is even and every term in V_even is even, the left-hand side must be even. A sum of odd integers "
            "is even if and only if the count |V_odd| is even."
        ),
        "algo_name": "Degree Sequence, Binomial/Poisson PMF & Threshold Sweeps",
        "algo_idea": (
            "To evaluate degree distributions without external libraries, we compute log-factorials via math.lgamma "
            "so Binomial(n - 1, p) and Poisson(lambda) probabilities never overflow for N up to 500. For connectivity "
            "thresholds, we sweep p around p* = ln(n)/n and r around r* = sqrt(Area * ln(n) / (pi * n)), running "
            "Monte Carlo trials with a seeded Generator and measuring the fraction of connected realizations."
        ),
        "pseudocode": (
            "function BINOMIAL_PMF(k, n, p):\n"
            "    m <- n - 1\n"
            "    log_p <- lgamma(m+1) - lgamma(k+1) - lgamma(m-k+1) + k*ln(p) + (m-k)*ln(1-p)\n"
            "    return exp(log_p)\n\n"
            "function ER_THRESHOLD_SWEEP(n, p_list, trials, rng):\n"
            "    for each p in p_list:\n"
            "        count <- 0\n"
            "        repeat trials times: if |connected_components(G(n,p))| == 1: count += 1\n"
            "        prob[p] <- count / trials\n"
            "    return prob"
        ),
        "traced_example": (
            "Trace for n = 4, p = 0.5, k = 2: m = 3. C(3, 2) = 3, p^2 = 0.25, (1 - p)^1 = 0.5, so P(deg = 2) = 3 * 0.125 = 0.375. "
            "For k = 0, 1, 2, 3, the PMF values are (0.125, 0.375, 0.375, 0.125), summing to 1.0."
        ),
        "code_map": [
            ["Degree sequence", "src/random_graph_models.py", "degree_sequence(graph)"],
            ["Handshaking summary", "src/random_graph_models.py", "handshaking_summary(graph)"],
            ["Expected ER edges & RGG degree", "src/random_graph_models.py", "expected_er_edges, expected_rgg_degree"],
            ["Connectivity thresholds", "src/random_graph_models.py", "er_connectivity_threshold, rgg_radius_threshold"],
            ["Particle motion & bounce", "src/particles.py", "ParticleSystem, step_particles, bounce_particles"],
        ],
        "tech_detail": (
            "NumPy vectorized operations compute positions and velocities for N = 500 particles in O(N) per step without "
            "Python loops. A single seeded np.random.default_rng(seed) guarantees exact reproducibility. "
            "Common mistakes: forgetting to normalize direction vectors before multiplying by speed * dt; using global "
            "np.random.seed instead of an explicit Generator; computing C(n, k) with raw factorials."
        ),
        "demo": (
            "1. In the sidebar, set N = 100, Mode = Geometric, Seed = 42, and click Play.\n"
            "2. Open the 'Counting & Probability' tab to show Sum of Degrees == 2|E| and the odd-degree count.\n"
            "3. Adjust Particle Speed from 2.5 to 8.0 and point out the live 'Mean displacement / step' metric.\n"
            "4. Show the Binomial/Poisson overlay matching the empirical degree histogram and explain the boundary effect plot."
        ),
        "experiment": (
            "The connectivity threshold plot sweeps p across p* = ln(n)/n (0.0461 for n = 100), showing a sharp S-curve "
            "transition from 0 to 1. The expected-degree plot compares (N - 1)*pi*r^2/Area against measured mean degree, "
            "illustrating how reflecting walls reduce neighbor counts near the boundary."
        ),
        "viva": [
            ("Why does sum(deg(v)) always equal 2|E|?", "Each edge has two endpoints, so summing vertex degrees counts every edge twice."),
            ("Why must the number of odd-degree vertices be even?", "2|E| is even and even-degree terms sum to an even number, so odd terms must pair up."),
            ("What is the expected number of edges in G(n, p)?", "C(n, 2) * p = n(n - 1)p / 2 by linearity of expectation."),
            ("Why is Binomial(n - 1, p) the exact degree law in G(n, p)?", "Each vertex independently tests n - 1 potential neighbors with success probability p."),
            ("When does Poisson(lambda) approximate Binomial(n - 1, p)?", "When n is large, p is small, and lambda = (n - 1)p stays moderate."),
            ("What is the Erdos-Renyi connectivity threshold?", "p* = ln(n)/n, where the expected number of isolated vertices drops through 1."),
            ("What is the infinite-plane expected degree in RGG(N, r)?", "(N - 1) * pi * r^2 / Area."),
            ("Why is measured RGG degree lower than (N - 1) * pi * r^2 / Area?", "The boundary effect: particles near walls have part of their disk outside the box."),
            ("How does clustered initialization differ from uniform?", "Particles are sampled from k Gaussian clusters around random centers, raising local degree."),
            ("Why use np.random.default_rng instead of np.random.seed?", "Explicit Generator objects isolate state and guarantee reproducible streams per component."),
        ],
        "problems": [
            ("A graph has 8 vertices, each of degree 3. How many edges does it have?", "2|E| = 8 * 3 = 24, so |E| = 12."),
            ("Can a simple graph have degree sequence (4, 3, 2, 1)?", "No: a 4-vertex simple graph has max degree 3."),
            ("Compute p* = ln(n)/n for n = 100.", "ln(100)/100 = 4.605 / 100 = 0.0461."),
            ("In [0, 100]^2 with N = 101 and r = 10, find infinite-plane E[deg].", "100 * pi * 100 / 10000 = pi ~ 3.1416."),
            ("In G(6, 0.5), what is E[|E|]?", "C(6, 2) * 0.5 = 15 * 0.5 = 7.5."),
        ],
        "glossary": (
            "Degree deg(v): number of incident edges | Degree Sequence: sorted degrees | Handshaking Lemma: sum(deg) = 2|E| | "
            "G(n, p): independent random edges | p* = ln(n)/n: connectivity threshold | Boundary Effect: wall clipping of disks."
        ),
    },
    {
        "member": "Member 2",
        "title": "Relations, Equivalence and Connectivity",
        "tab_name": "Relations & Connectivity",
        "files": "src/connectivity.py, src/graph_core.py",
        "tech": "Dual adjacency-list and adjacency-matrix Graph class, vectorized NumPy distance matrix, and Plotly interactive canvas.",
        "theory": (
            "A binary relation R on V is an equivalence relation if it is reflexive (u R u), symmetric (u R v implies v R u), "
            "and transitive (u R v and v R w implies u R w). Define reachability u ~ v to mean there exists a walk from u to v "
            "in an undirected graph G = (V, E). Because G is undirected, ~ is an equivalence relation whose equivalence classes "
            "are the connected components of G, partitioning V into disjoint non-empty subsets. "
            "Representing G by its binary adjacency matrix A in {0, 1}^{n x n}, the (u, v) entry of A^k counts the exact "
            "number of walks of length k from u to v. In particular, (A^3)_{vv} counts closed walks of length 3 starting at v, "
            "so tr(A^3)/6 equals the number of triangles in G. Local clustering C(v) = 2e_v / (deg(v)(deg(v) - 1)) measures "
            "how close N(v) is to a clique.\n\n"
            "Worked Example: Consider a triangle on {0, 1, 2} plus an isolated edge {3, 4}. Reachability partitions V into "
            "{0, 1, 2} and {3, 4}. For vertex 0, neighbors are {1, 2} with 1 edge between them, so C(0) = 2(1)/(2*1) = 1.0. "
            "Meanwhile tr(A^3) = 6, giving 6 / 6 = 1 triangle."
        ),
        "theorem_name": "Reachability as an Equivalence Relation & Component Partition",
        "proof": (
            "Theorem: On an undirected graph G = (V, E), reachability u ~ v is an equivalence relation, and its classes partition V.\n"
            "Proof: (1) Reflexivity: For every v in V, the trivial walk (v) of length 0 connects v to v, so v ~ v. "
            "(2) Symmetry: If u ~ v via walk (v_0, v_1, ..., v_k), then since every {v_i, v_{i+1}} in E is undirected, "
            "the reversed sequence (v_k, ..., v_1, v_0) is a valid walk from v to u, so v ~ u. "
            "(3) Transitivity: If u ~ v via walk W_1 and v ~ w via walk W_2, concatenating W_1 and W_2 at v produces a walk "
            "from u to w, so u ~ w. By the Fundamental Theorem of Equivalence Relations, the equivalence classes of ~ are "
            "pairwise disjoint, non-empty, and their union is V. QED."
        ),
        "algo_name": "BFS/DFS, Warshall Transitive Closure, Matrix Walks A^k & Triangles",
        "algo_idea": (
            "Connected components are found in O(|V| + |E|) time using BFS over unvisited vertices. Warshall's algorithm "
            "computes the full Boolean transitive closure R* in O(|V|^3) by iteratively allowing intermediate vertices k = 0..n-1. "
            "Walks of length k are computed in O(|V|^3 log k) via binary exponentiation of A, and triangles are counted as "
            "sum((A^2) * A) // 6 without forming the full A^3 product."
        ),
        "pseudocode": (
            "function WARSHALL_CLOSURE(A, n):\n"
            "    R <- A | I_n\n"
            "    for k from 0 to n - 1:\n"
            "        for i, j: R[i, j] <- R[i, j] OR (R[i, k] AND R[k, j])\n"
            "    return R\n\n"
            "function COUNT_TRIANGLES(A):\n"
            "    A2 <- A * A\n"
            "    return sum_{u,v} (A2[u,v] * A[u,v]) / 6"
        ),
        "traced_example": (
            "Trace on path 0-1-2: A has 1s at (0,1),(1,0),(1,2),(2,1). A^2 has (A^2)_{0,2} = 1 (walk 0-1-2) and "
            "(A^2)_{1,1} = 2 (walks 1-0-1 and 1-2-1). Sum of (A^2 * A) is 0, so triangles = 0. Warshall sets R* = all 1s."
        ),
        "code_map": [
            ["BFS & DFS traversals", "src/connectivity.py", "bfs(graph, start), dfs(graph, start)"],
            ["Equivalence classes", "src/connectivity.py", "connected_components(graph)"],
            ["Warshall closure", "src/connectivity.py", "warshall_transitive_closure(graph)"],
            ["Walks A^k & triangles", "src/connectivity.py", "count_walks(graph, k), count_triangles(graph)"],
            ["Clustering & Graph core", "src/connectivity.py, src/graph_core.py", "global_clustering_coefficient, Graph"],
        ],
        "tech_detail": (
            "Graph maintains both an adjacency list (O(1) neighbor iteration for BFS/DFS) and a NumPy adjacency matrix "
            "(BLAS-accelerated matrix multiplication for A^k and tr(A^3)). Proximity graphs are built via a vectorized "
            "Euclidean distance matrix D_{ij} = sqrt(||p_i||^2 + ||p_j||^2 - 2 p_i . p_j). Common mistakes: (1) forgetting "
            "to clamp tiny negative floating-point values before sqrt; (2) allowing self-loops on the diagonal; (3) using "
            "O(N^3) Python loops instead of vectorized NumPy outer products."
        ),
        "demo": (
            "1. Keep Mode = Geometric, N = 60, r = 18.0, and show particles colored by connected component.\n"
            "2. Open the 'Relations & Connectivity' tab to display the live Warshall Transitive Closure R* matrix.\n"
            "3. Point out the block-diagonal structure of R* (after grouping by component) and the A^2 2-step walk heatmap.\n"
            "4. Explain why RGG has high clustering (~0.6) compared to Erdos-Renyi (~0.06) using the percolation plot."
        ),
        "experiment": (
            "The giant component percolation curve tracks |C_max| / N as radius r increases across [2, 35]. Below the "
            "percolation threshold, components remain small and fragmented; once r crosses the critical radius, a giant "
            "component rapidly absorbs most vertices before full connectivity at r*. Comparing RGG against G(n, p) at the "
            "same edge density also confirms that spatial proximity creates much higher clustering and triangle counts "
            "because nearby particles share common neighbors via the Euclidean triangle inequality."
        ),
        "viva": [
            ("What three properties define an equivalence relation?", "Reflexivity, symmetry, and transitivity."),
            ("Why is reachability symmetric in an undirected graph?", "Any walk from u to v can be reversed edge-by-edge to walk from v to u."),
            ("What do the entries of A^k represent?", "(A^k)_{uv} is the number of walks of length k from u to v."),
            ("Why divide tr(A^3) by 6 to count triangles?", "Each triangle has 3 starting vertices and 2 orientations (3 * 2 = 6)."),
            ("What is the time complexity of BFS?", "O(|V| + |E|) using an adjacency list."),
            ("What does Warshall's algorithm compute?", "The reflexive-transitive closure R* of adjacency in O(|V|^3) time."),
            ("Why does RGG have much higher clustering than G(n, p)?", "Triangle inequality in R^2 makes neighbors of a point likely to be close to each other."),
            ("Why store both an adjacency list and matrix?", "Adjacency lists give O(deg(v)) traversal; matrices give fast linear algebra for A^k."),
            ("What is the difference between a walk and a path?", "A walk may repeat vertices/edges; a simple path has all distinct vertices."),
            ("What happens to components as r increases?", "Small equivalence classes merge until |C_max|/N -> 1 (percolation)."),
        ],
        "problems": [
            ("In K_4, how many triangles does tr(A^3)/6 give?", "C(4, 3) = 4 triangles (tr(A^3) = 24)."),
            ("If vertex v has deg(v) = 4 and 3 edges among its neighbors, find C(v).", "2 * 3 / (4 * 3) = 0.5."),
            ("In a path P_3 (0-1-2), what is (A^2)_{1,1}?", "2 (walks 1-0-1 and 1-2-1)."),
            ("If G has components of sizes 10, 5, 1, how many pairs are in R*?", "10^2 + 5^2 + 1^2 = 126."),
            ("Is reachability transitive in a directed graph?", "Yes, but not necessarily symmetric."),
        ],
        "glossary": (
            "Equivalence Relation: reflexive + symmetric + transitive | Partition: disjoint union = V | Warshall R*: transitive closure | "
            "A^k: walk count matrix | tr(A^3)/6: triangle count | Clustering C(v): neighbor density."
        ),
    },
    {
        "member": "Member 3",
        "title": "Trees and Weighted Graph Algorithms",
        "tab_name": "Trees & Weighted Paths",
        "files": "src/trees_and_paths.py, src/simulation.py, app/main.py",
        "tech": "Streamlit UI architecture, session_state, 2x2 callback buttons, SimulationController, st.fragment playback loop, MST & path overlays.",
        "theory": (
            "A tree is a connected, acyclic undirected graph. Every tree on n >= 1 vertices has exactly n - 1 edges, "
            "and adding any edge creates a unique cycle while removing any edge disconnects it. For a weighted graph (G, w), "
            "a Minimum Spanning Tree (MST) is a spanning tree minimizing total edge weight sum_{e in T} w(e); if G has c "
            "components, a Minimum Spanning Forest has n - c edges. Both Kruskal's and Prim's algorithms rely on the Cut "
            "Property to greedily build an MST. For shortest paths with non-negative weights (such as Euclidean distances "
            "in RGG), Dijkstra's algorithm relaxes edges in increasing order of tentative distance using a min-heap, "
            "and the diameter of the largest component is max_{u,v in C_max} d(u, v).\n\n"
            "Worked Example: On a triangle {0,1,2} with weights w(0,1)=1, w(1,2)=2, w(0,2)=5, Kruskal sorts edges as "
            "(0,1;1), (1,2;2), (0,2;5). It adds (0,1) and (1,2) for weight 3.0, and skips (0,2) because 0 and 2 are "
            "already in the same Union-Find set. Shortest path from 0 to 2 by Dijkstra is 0 -> 1 -> 2 (cost 3.0 < 5.0)."
        ),
        "theorem_name": "Cut Property & Correctness of Kruskal's Algorithm",
        "proof": (
            "Theorem (Cut Property): Let S subset of V be any non-empty proper subset, and let e = {u, v} be a minimum-weight "
            "edge crossing the cut (S, V \\ S). Then e belongs to some MST of G.\n"
            "Proof (Exchange Argument): Suppose T* is an MST not containing e. Adding e to T* forms a unique cycle C "
            "containing u in S and v in V \\ S. Thus C must contain at least one other edge e' != e crossing (S, V \\ S). "
            "By minimality of e, w(e) <= w(e'). Replacing e' with e gives a spanning tree T' = (T* \\ {e'}) U {e} with "
            "w(T') = w(T*) - w(e') + w(e) <= w(T*), so T' is also an MST containing e. "
            "In Kruskal's algorithm, whenever edge e = {u, v} connects two distinct DSU components, e is a minimum-weight "
            "edge crossing the cut (Comp(u), V \\ Comp(u)), so every selected edge is safe by induction. QED."
        ),
        "algo_name": "Kruskal (Union-Find), Prim, Dijkstra & Component Diameter",
        "algo_idea": (
            "Kruskal sorts all |E| edges by weight and uses Disjoint-Set Union (path compression + union by rank) to merge "
            "components in O(alpha(n)) amortized time per check. Prim grows an MST from each component root via a binary "
            "min-heap. Dijkstra maintains finalized distances from source s, popping the closest unvisited vertex u and "
            "relaxing its outgoing edges."
        ),
        "pseudocode": (
            "function KRUSKAL_MST(V, E):\n"
            "    sort E by weight ascending; DSU <- UnionFind(|V|); T <- []\n"
            "    for (u, v, w) in E:\n"
            "        if DSU.union(u, v): T.append((u, v, w))\n"
            "    return T\n\n"
            "function DIJKSTRA(G, s, t):\n"
            "    dist[s] <- 0; pq <- [(0, s)]\n"
            "    while pq not empty:\n"
            "        (d, u) <- pop_min(pq); if u == t: return path\n"
            "        for (v, w) in N(u): if d + w < dist[v]: dist[v] <- d + w; push(pq, (dist[v], v))"
        ),
        "traced_example": (
            "Trace Dijkstra on 0-1(w=1), 1-2(w=2), 0-2(w=5) from s=0: pop (0,0) -> relax 1(1), 2(5). Pop (1,1) -> "
            "relax 2: 1+2=3 < 5, update dist[2]=3, parent[2]=1. Pop (3,2) -> target reached, path [0,1,2], cost 3."
        ),
        "code_map": [
            ["Disjoint-Set Union", "src/trees_and_paths.py", "UnionFind (find, union)"],
            ["Kruskal & Prim MST", "src/trees_and_paths.py", "kruskal_mst(graph), prim_mst(graph)"],
            ["BFS & Dijkstra shortest paths", "src/trees_and_paths.py", "shortest_path_unweighted, shortest_path_dijkstra"],
            ["Component diameter", "src/trees_and_paths.py", "largest_component_diameter(graph)"],
            ["Simulation & UI controls", "src/simulation.py, app/main.py", "SimulationController, _playback_driver"],
        ],
        "tech_detail": (
            "SimulationController isolates all state transitions (play, pause, step, reset, set_speed) from Streamlit so "
            "they are unit-testable in pure Python. In app/main.py, a 2x2 button grid with on_click callbacks prevents "
            "label truncation and stale state, while @st.fragment(run_every=1/sps) drives smooth playback when running. "
            "Common mistakes: (1) resetting session_state on slider changes; (2) allowing Step while Play is active; "
            "(3) running Dijkstra on negative weights."
        ),
        "demo": (
            "1. Click Play to show automatic stepping via st.fragment, adjust Steps per second, then click Pause.\n"
            "2. Click Step to advance exactly one frame and Reset to return cleanly to Step 0.\n"
            "3. Toggle 'Overlay MST (Kruskal)' and 'Overlay Shortest Path' between two vertices u and v.\n"
            "4. Open the 'Trees & Weighted Paths' tab to compare Kruskal vs Prim MST weights and view n - c edges."
        ),
        "experiment": (
            "The temporal evolution plot tracks |E_t|, component count, and average degree across 60 simulation steps. "
            "Even as particles continuously move by Brownian steps and bounce off reflecting walls, these global graph "
            "invariants fluctuate around stationary values determined by N, r, and the box area. Meanwhile, comparing "
            "Kruskal and Prim MST weights on every frame confirms both algorithms always agree on the exact optimal weight."
        ),
        "viva": [
            ("How many edges does a tree on n vertices have?", "Exactly n - 1 edges (and n - c for a forest of c components)."),
            ("What does the Cut Property state?", "The minimum-weight edge crossing any cut (S, V \\ S) belongs to some MST."),
            ("What is the time complexity of Kruskal's algorithm?", "O(|E| log |E| + |V|) dominated by edge sorting."),
            ("How do path compression and union by rank help Union-Find?", "They reduce find/union amortized time to O(alpha(n)), nearly constant."),
            ("When do Kruskal and Prim return identical total weights?", "Always on undirected graphs (unique MST if edge weights are distinct)."),
            ("Why does Dijkstra require non-negative edge weights?", "Once a vertex is popped from the min-heap, Dijkstra assumes no future path can lower its cost."),
            ("What is the difference between BFS and Dijkstra shortest paths?", "BFS minimizes hop count; Dijkstra minimizes sum of edge weights."),
            ("How is the diameter of the largest component computed?", "By taking the maximum shortest-path distance over all pairs in C_max."),
            ("Why put SimulationController in src/simulation.py without Streamlit?", "It decouples business logic from UI so pytest can verify play/pause/step/speed directly."),
            ("Why use on_click callbacks and st.fragment in Streamlit?", "Callbacks update state before rerender, and st.fragment schedules clean periodic ticks."),
        ],
        "problems": [
            ("A connected graph has 12 vertices and 12 edges. How many cycles does it have?", "1 cycle (a tree has 11 edges; 1 extra edge creates 1 cycle)."),
            ("A forest on 20 vertices has 4 components. How many edges does it have?", "20 - 4 = 16 edges."),
            ("In Dijkstra, if |V|=100, |E|=400, what is the heap complexity?", "O((100 + 400) log 100)."),
            ("If Kruskal and Prim both run on a disconnected graph with 3 components and n=15, how many edges?", "15 - 3 = 12 edges."),
            ("Why is the weighted shortest path in RGG >= Euclidean distance ||p_u - p_v||?", "By the triangle inequality over intermediate hops."),
        ],
        "glossary": (
            "Tree: connected acyclic graph | MST: min-weight spanning tree | Cut Property: min cut edge is MST-safe | "
            "Union-Find: O(alpha(n)) DSU | Dijkstra: non-negative shortest path | Diameter: max shortest path."
        ),
    },
    {
        "member": "Member 4",
        "title": "Graph Coloring and Special Walks",
        "tab_name": "Coloring & Euler Walks",
        "files": "src/coloring_euler.py, tests/, README.md, app/main.py (exports)",
        "tech": "pytest test suite, networkx cross-validation (tests only), CSV/PNG export, repository structure, and README.md.",
        "theory": (
            "A proper k-coloring is a map c: V -> {0, 1, ..., k - 1} such that c(u) != c(v) for every edge {u, v} in E. "
            "The minimum such k is the chromatic number chi(G). A graph is bipartite iff chi(G) <= 2, which holds if and "
            "only if G contains no odd-length cycle. A cycle is detected in O(|V| + |E|) via DFS parent tracking. "
            "An Euler circuit is a closed walk traversing every edge of G exactly once; by Euler's Theorem, a connected "
            "graph has an Euler circuit iff every vertex has even degree, and an open Euler path iff exactly 0 or 2 "
            "vertices have odd degree.\n\n"
            "Worked Example: Consider the 4-cycle C_4 (0-1-2-3-0). Every vertex has degree 2 (even), so C_4 has an Euler "
            "circuit. BFS 2-coloring assigns c(0)=0, c(1)=1, c(2)=0, c(3)=1 with no conflicts, so C_4 is bipartite. "
            "Adding edge {0, 2} creates triangle {0, 1, 2} (an odd cycle), making it non-bipartite and requiring 3 colors."
        ),
        "theorem_name": "Greedy Coloring Bound chi(G) <= Delta(G) + 1",
        "proof": (
            "Theorem: Let Delta(G) = max_{v in V} deg(v). Greedy vertex coloring always produces a proper coloring using "
            "at most Delta(G) + 1 colors, hence chi(G) <= Delta(G) + 1.\n"
            "Proof: Process vertices in any order (e.g., largest-first). When coloring vertex u, at most deg(u) <= Delta(G) "
            "neighbors of u have already been assigned colors. Therefore, at most Delta(G) distinct colors from the palette "
            "{0, 1, ..., Delta(G)} are forbidden for u. Since the palette has Delta(G) + 1 colors, by the Pigeonhole "
            "Principle at least one color in {0, 1, ..., Delta(G)} remains unused among u's neighbors. Assigning the "
            "smallest available color guarantees c(u) != c(v) for all colored neighbors v and never exceeds color index "
            "Delta(G). Thus at most Delta(G) + 1 colors are used. QED."
        ),
        "algo_name": "Greedy Coloring, BFS 2-Coloring, DFS Cycle & Euler Tests",
        "algo_idea": (
            "Greedy coloring sorts vertices by degree descending (largest-first) and assigns the smallest non-negative "
            "integer not used by already-colored neighbors. Bipartiteness runs BFS assigning alternating colors 0 and 1, "
            "returning False if any edge connects two same-colored vertices. Cycle detection uses DFS with parent tracking, "
            "and Euler tests combine connected_components with degree parity."
        ),
        "pseudocode": (
            "function GREEDY_COLORING(G):\n"
            "    sort V by deg(v) descending\n"
            "    for u in V:\n"
            "        used <- {color[v] : v in N(u) and v colored}\n"
            "        color[u] <- min {c >= 0 : c not in used}\n"
            "    return color\n\n"
            "function IS_BIPARTITE(G):\n"
            "    for each unvisited start: BFS with color[v] <- 1 - color[u]; if conflict return False\n"
            "    return True"
        ),
        "traced_example": (
            "Trace greedy_coloring on K_3 + tail 2-3 (deg(2)=3, deg(0)=2, deg(1)=2, deg(3)=1): order [2, 0, 1, 3]. "
            "color[2]=0; color[0]=1 (0 neighbors={2}); color[1]=2 (neighbors={0,2}); color[3]=1 (neighbor={2}). "
            "Total colors = 3 <= Delta + 1 = 4."
        ),
        "code_map": [
            ["Greedy vertex coloring", "src/coloring_euler.py", "greedy_coloring(graph, order)"],
            ["BFS 2-coloring bipartiteness", "src/coloring_euler.py", "is_bipartite(graph)"],
            ["DFS cycle detection", "src/coloring_euler.py", "has_cycle(graph)"],
            ["Euler circuit & path tests", "src/coloring_euler.py", "has_euler_circuit, has_euler_path"],
            ["Testing, cross-check & exports", "tests/, app/main.py", "test_cross_validation.py, _render_csv_bytes, _render_png_bytes"],
        ],
        "tech_detail": (
            "pytest runs 64+ unit, property, reproducibility, and cross-validation tests across the entire codebase. "
            "networkx is imported ONLY inside tests/test_cross_validation.py to verify our from-scratch algorithms against "
            "an independent reference on 220 random geometric and Erdos-Renyi graphs (checking components, shortest paths, "
            "MST weights, triangles, bipartiteness, and Euler circuits). CSV and PNG exports use Python's csv module and "
            "Matplotlib BytesIO for instant browser downloads. Common mistakes: (1) importing networkx in src/; (2) forgetting "
            "disconnected components in BFS 2-coloring; (3) treating the parent edge in undirected DFS as a back-edge cycle."
        ),
        "demo": (
            "1. Toggle 'Overlay Greedy Coloring' in the sidebar to color vertices by greedy assignment.\n"
            "2. Open the 'Coloring & Euler Walks' tab to inspect Colors Used <= Delta + 1, Bipartite, Has Cycle, and Euler flags.\n"
            "3. Reduce radius r so edges vanish/form trees and show Bipartite switching to True when odd cycles disappear.\n"
            "4. Click 'Export Edge List (CSV)' and 'Export Canvas (PNG)' to download the current frame."
        ),
        "experiment": (
            "The degree distribution experiment highlights why random geometric graphs rarely satisfy Euler's even-degree "
            "condition (many vertices have odd degree) and why spatial triangles immediately make RGG non-bipartite once "
            "triangles appear. By sweeping radius r from small to large, we observe the transition from acyclic bipartite "
            "forests (2-colorable, no odd cycles) to dense clustered networks where greedy coloring stays strictly below "
            "the Delta(G) + 1 upper bound. Comparing Geometric and Erdos-Renyi modes at equal average degree also shows "
            "that geometric clustering drives up local clique sizes, requiring more colors than sparse random graphs."
        ),
        "viva": [
            ("What is a proper vertex coloring?", "An assignment of colors to V such that no two adjacent vertices share a color."),
            ("Why does greedy coloring use at most Delta(G) + 1 colors?", "Each vertex has <= Delta neighbors, leaving >= 1 free color in a (Delta + 1)-color palette."),
            ("Does greedy coloring always find the exact chromatic number?", "No; finding chi(G) is NP-hard, and greedy coloring is an upper bound."),
            ("What is the cycle characterization of bipartite graphs?", "A graph is bipartite iff it contains no odd-length cycle."),
            ("How does BFS test bipartiteness in O(|V| + |E|)?", "It 2-colors vertices by level parity and checks for same-color edges."),
            ("Why track the parent vertex in undirected DFS cycle detection?", "To avoid mistaking the immediate tree edge {u, parent} for a cycle."),
            ("When does a connected graph have an Euler circuit?", "If and only if every vertex has even degree."),
            ("When does a connected graph have an open Euler path?", "If and only if exactly 2 vertices have odd degree (start and end)."),
            ("Why is networkx restricted to tests/ only?", "To guarantee all core graph structures and algorithms are implemented from scratch."),
            ("How do you verify correctness across 220 random graphs?", "tests/test_cross_validation.py compares components, paths, MST, triangles, and bipartiteness against networkx."),
        ],
        "problems": [
            ("What is chi(K_5) and what bound does Delta + 1 give?", "chi(K_5) = 5; Delta + 1 = 4 + 1 = 5."),
            ("Is C_7 bipartite?", "No, because 7 is an odd cycle."),
            ("How many colors does any non-empty tree require?", "2 colors (trees have no cycles, hence no odd cycles)."),
            ("Does K_4 have an Euler circuit or path?", "Neither: all 4 vertices have odd degree 3."),
            ("Does K_5 have an Euler circuit?", "Yes: it is connected and all 5 vertices have even degree 4."),
        ],
        "glossary": (
            "Chromatic Number chi(G): min proper colors | Bipartite: 2-colorable / no odd cycle | Delta(G): max degree | "
            "Euler Circuit: closed walk using every edge once | Euler Path: 0 or 2 odd vertices."
        ),
    },
]


def build_docx() -> Path:
    p_arch, p_flow, p_int = generate_diagrams()
    doc = Document()
    _add_page_number_footer(doc)

    # Normal style font
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    # ------------------------------------------------------------------
    # 1. Title Page
    # ------------------------------------------------------------------
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Inches(1.5)
    r_t = p_title.add_run("Random Particle Generator\nDynamic Graph Theory Lab")
    r_t.bold = True
    r_t.font.size = Pt(26)
    r_t.font.color.rgb = RGBColor(30, 58, 138)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s = p_sub.add_run(
        "\nDiscrete Mathematics Team Study Guide\n"
        "Four-Member Equal Split: Theory, Proofs, Algorithms, Code & Viva Prep\n\n"
        "Team Members: Member 1  |  Member 2  |  Member 3  |  Member 4"
    )
    r_s.font.size = Pt(13)
    r_s.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 2. Table of Contents
    # ------------------------------------------------------------------
    doc.add_heading("Table of Contents", level=1)
    toc_rows = [
        ["Section 1", "Shared Project Overview (Architecture, Data Flow, Tech Stack)", "All Members"],
        ["Chapter 1", "Counting and Probability on Graphs", "Member 1"],
        ["Chapter 2", "Relations, Equivalence and Connectivity", "Member 2"],
        ["Chapter 3", "Trees and Weighted Graph Algorithms", "Member 3"],
        ["Chapter 4", "Graph Coloring and Special Walks", "Member 4"],
        ["Appendix", "Project Complexity, Libraries, Bug Fixes & Integration", "All Members"],
    ]
    _add_table(doc, ["Section", "Topic", "Owner"], toc_rows)
    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3. Shared Project Overview
    # ------------------------------------------------------------------
    doc.add_heading("1. Shared Project Overview", level=1)
    doc.add_paragraph(
        "The Random Particle Generator models N particles moving inside a 2D box [0, W] x [0, H] "
        "as a dynamic Random Geometric Graph G_t = (V, E_t), where two particles share an edge iff "
        "their Euclidean distance is at most r. For comparison, the app also supports an Erdos-Renyi "
        "G(n, p) mode. All graph data structures and algorithms are implemented from scratch in Python "
        "and NumPy; networkx is used solely inside pytest for cross-validation."
    )
    doc.add_picture(str(p_arch), width=Inches(6.2))
    doc.add_picture(str(p_flow), width=Inches(6.2))

    doc.add_heading("Folder Structure & Commands", level=2)
    _add_code_block(
        doc,
        "w:\\RandomParticleGenerator\\\n"
        "├── app/main.py                # Streamlit UI, controls, 4 concept tabs\n"
        "├── src/\n"
        "│   ├── particles.py           # M1: seeded 2D particle motion & bounce\n"
        "│   ├── random_graph_models.py # M1: degrees, Handshaking, thresholds\n"
        "│   ├── graph_core.py          # M2: Graph class (adj list + matrix)\n"
        "│   ├── connectivity.py        # M2: BFS/DFS, Warshall, A^k, triangles\n"
        "│   ├── trees_and_paths.py     # M3: Union-Find, Kruskal, Prim, Dijkstra\n"
        "│   ├── simulation.py          # M3: pure-Python SimulationController\n"
        "│   ├── coloring_euler.py      # M4: greedy coloring, bipartite, Euler\n"
        "│   └── experiments.py         # Monte Carlo threshold & degree sweeps\n"
        "├── tests/                     # pytest suite (64 tests incl. networkx)\n"
        "└── docs/                      # Plots, diagrams, Team_Study_Guide.docx\n\n"
        "Run app:   streamlit run app/main.py\n"
        "Run tests: python -m pytest -v",
    )

    # ------------------------------------------------------------------
    # 4. Four Member Chapters (equal template, new page each)
    # ------------------------------------------------------------------
    chapter_word_counts: dict[str, int] = {}
    for idx, ch in enumerate(MEMBER_CHAPTERS, start=1):
        doc.add_page_break()
        parts: list[str] = []

        def add_h(text: str, lvl: int = 2) -> None:
            doc.add_heading(text, level=lvl)
            parts.append(text)

        def add_p(text: str) -> None:
            doc.add_paragraph(text)
            parts.append(text)

        add_h(f"Chapter {idx} ({ch['member']}): {ch['title']}", lvl=1)

        add_h("a. What You Own")
        add_p(
            f"Concept: {ch['title']} (UI Tab: '{ch['tab_name']}').\n"
            f"Owned Files: {ch['files']}.\n"
            f"Supporting Technology: {ch['tech']}"
        )

        add_h("b. Theory from Zero")
        add_p(ch["theory"])

        add_h(f"c. Theorem and Proof: {ch['theorem_name']}")
        add_p(ch["proof"])

        add_h(f"d. Algorithms: {ch['algo_name']}")
        add_p(ch["algo_idea"])
        _add_code_block(doc, ch["pseudocode"])
        parts.append(ch["pseudocode"])
        add_p(f"Traced Example: {ch['traced_example']}")

        add_h("e. Code Walkthrough")
        _add_table(doc, ["Concept", "File", "Function / Class"], ch["code_map"])
        for row in ch["code_map"]:
            parts.extend(row)

        add_h("f. Supporting Technology")
        add_p(ch["tech_detail"])

        add_h("g. How to Demo Your Part in 2 Minutes")
        add_p(ch["demo"])

        add_h("h. Experiment & Plot Interpretation")
        add_p(ch["experiment"])

        add_h("i. 10 Viva Questions & 5 Practice Problems")
        for q_i, (q, a) in enumerate(ch["viva"], start=1):
            add_p(f"Q{q_i}. {q}  Answer: {a}")
        for p_i, (pq, pa) in enumerate(ch["problems"], start=1):
            add_p(f"Problem {p_i}. {pq}  Solution: {pa}")

        add_h("j. Glossary & One-Page Cheat Sheet")
        add_p(ch["glossary"])

        chapter_word_counts[ch["member"]] = _count_words(parts)

    # ------------------------------------------------------------------
    # 5. Shared Appendix
    # ------------------------------------------------------------------
    doc.add_page_break()
    doc.add_heading("Shared Appendix", level=1)

    doc.add_heading("Project Complexity Summary", level=2)
    _add_table(
        doc,
        ["Algorithm / Operation", "Owner", "Time", "Space"],
        [
            ["step_particles / bounce_particles", "Member 1", "O(N)", "O(N)"],
            ["binomial_degree_pmf / poisson_degree_pmf", "Member 1", "O(|k|)", "O(|k|)"],
            ["bfs / dfs / connected_components", "Member 2", "O(|V| + |E|)", "O(|V|)"],
            ["warshall_transitive_closure / count_triangles", "Member 2", "O(|V|^3)", "O(|V|^2)"],
            ["count_walks(A^k)", "Member 2", "O(|V|^3 log k)", "O(|V|^2)"],
            ["kruskal_mst", "Member 3", "O(|E| log |E| + |V|)", "O(|V| + |E|)"],
            ["prim_mst / shortest_path_dijkstra", "Member 3", "O((|V| + |E|) log |V|)", "O(|V| + |E|)"],
            ["greedy_coloring (largest_first)", "Member 4", "O(|V| log |V| + |E|)", "O(|V|)"],
            ["is_bipartite / has_cycle / has_euler_*", "Member 4", "O(|V| + |E|)", "O(|V|)"],
        ],
    )

    doc.add_heading("Libraries & Tools Used", level=2)
    _add_table(
        doc,
        ["Library / Tool", "One-Line Purpose"],
        [
            ["Python 3.11+", "Core programming language"],
            ["NumPy", "Vectorized particle motion, distance matrices, and A^k linear algebra"],
            ["Plotly", "Interactive 2D particle and graph canvas with hover inspection"],
            ["Matplotlib", "Degree histograms, heatmaps, experiment plots, and PNG export"],
            ["Streamlit", "Web UI, sidebar controls, st.fragment playback, and concept tabs"],
            ["pytest", "Unit, property, reproducibility, and SimulationController test runner"],
            ["networkx", "Test-only reference oracle for 220-graph cross-validation"],
            ["python-docx", "Programmatic generation of this Word study guide"],
        ],
    )

    doc.add_heading("Bug-Fix Notes (Speed Slider & Control Buttons)", level=2)
    doc.add_paragraph(
        "1. Particle Speed Slider Fix: Previously, speed was part of the session_state reset key, so adjusting the slider "
        "reset the simulation to Step 0. SimulationController.set_speed() now updates speed in place, step_particles() "
        "applies x += u * speed * dt with unit direction u, Erdos-Renyi mode keeps edges fixed unless 'Resample graph each step' "
        "is enabled, and a live 'Mean displacement / step' metric confirms linear scaling.\n"
        "2. Control Buttons Fix: Replaced squeezed 4-column sidebar buttons with a 2x2 grid (use_container_width=True) "
        "showing full labels ('Play', 'Pause', 'Step', 'Reset') wired via on_click callbacks to SimulationController, "
        "driven by @st.fragment(run_every=1/steps_per_sec)."
    )

    doc.add_heading("How the Four Parts Fit Together", level=2)
    doc.add_picture(str(p_int), width=Inches(6.2))

    out_path = DOCS / "Team_Study_Guide.docx"
    doc.save(out_path)

    counts = list(chapter_word_counts.values())
    spread = (max(counts) - min(counts)) / min(counts) * 100.0
    print("Chapter word counts:", chapter_word_counts)
    print(f"Word count spread: {spread:.2f}% (target <= 10%)")
    return out_path


if __name__ == "__main__":
    build_docx()
