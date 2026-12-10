"""Build script for docs/Work_Distribution_4_Members.docx.

Generates a clean 4-member equal-difficulty work-distribution Word document
with formal discrete math definitions, actual file locations, and real
extracted code blocks labeled with their {path}.

Run:
    python docs/build_work_distribution.py
"""

from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

import sys

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import (
    coloring_euler,
    connectivity,
    graph_core,
    particles,
    random_graph_models,
    simulation,
    trees_and_paths,
)


def _add_page_number_footer(doc: Document) -> None:
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run("Random Particle Generator — 4-Member Work Distribution   |   Page ")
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


def _add_code_block(doc: Document, path_label: str, code: str) -> None:
    p_lbl = doc.add_paragraph()
    p_lbl.paragraph_format.space_before = Pt(4)
    p_lbl.paragraph_format.space_after = Pt(2)
    r_lbl = p_lbl.add_run(f"File: {path_label}")
    r_lbl.bold = True
    r_lbl.font.size = Pt(9.5)
    r_lbl.font.color.rgb = RGBColor(30, 58, 138)

    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(code.rstrip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.0)


def _src_of(obj: Any) -> str:
    return inspect.getsource(obj)


SECTIONS: list[dict[str, Any]] = [
    {
        "member": "Member 1",
        "concept": "Counting and Probability on Graphs",
        "difficulty": "Equal (1 core theory area, 6+ functions, 1 theorem, 13 unit tests)",
        "summary": (
            "Member 1 owns combinatorial counting on graphs and random graph probability models. "
            "In this project, Member 1 implements degree sequences, Handshaking Lemma summaries, "
            "expected edge counts E[|E|] = C(n, 2)p for Erdos-Renyi G(n, p), infinite-plane expected "
            "degree (n - 1) * pi * r^2 / Area for Random Geometric Graphs, sharp connectivity thresholds "
            "p* = ln(n)/n and r*, exact Binomial/Poisson degree PMFs, and the seeded 2D particle "
            "simulation (uniform/clustered generation, x += v * speed * dt motion, and reflecting walls)."
        ),
        "definitions": (
            "1. Degree & Degree Sequence: For G = (V, E), deg(v) = |{u in V : {u, v} in E}|. "
            "Sorting all degrees descending gives the degree sequence d(G).\n"
            "2. Handshaking Lemma: sum_{v in V} deg(v) = 2|E|, and the number of odd-degree vertices is even.\n"
            "3. Erdos-Renyi G(n, p): Each of the C(n, 2) pairs is included independently with probability p, "
            "giving E[|E|] = C(n, 2)p, degree distribution Binomial(n - 1, p) ~ Poisson((n - 1)p), and "
            "connectivity threshold p* = ln(n)/n.\n"
            "4. Random Geometric Graph RGG(N, r): N points in [0, W] x [0, H] with {u, v} in E iff "
            "||p_u - p_v||_2 <= r, yielding infinite-plane expected degree (N - 1) * pi * r^2 / (W * H) "
            "(lowered near boundaries by wall clipping)."
        ),
        "files": [
            ["src/random_graph_models.py", "degree_sequence, handshaking_summary, expected_er_edges, expected_rgg_degree, er_connectivity_threshold, rgg_radius_threshold, binomial_degree_pmf, poisson_degree_pmf"],
            ["src/particles.py", "ParticleSystem, generate_particles, step_particles, bounce_particles"],
            ["src/experiments.py", "run_er_connectivity_sweep, run_rgg_connectivity_and_percolation"],
            ["tests/test_member1_random_models.py", "8 unit tests for counting, thresholds, and PMFs"],
            ["tests/test_particles.py", "5 unit tests for particle generation, motion, and wall bounce"],
        ],
        "code_blocks": [
            ("src/random_graph_models.py", _src_of(random_graph_models.handshaking_summary)),
            ("src/random_graph_models.py", _src_of(random_graph_models.binomial_degree_pmf)),
            ("src/particles.py", _src_of(particles.step_particles)),
        ],
    },
    {
        "member": "Member 2",
        "concept": "Relations, Equivalence and Connectivity",
        "difficulty": "Equal (1 core theory area, 6+ functions, 1 theorem, 12 unit tests)",
        "summary": (
            "Member 2 owns binary relations, equivalence classes, and graph connectivity algorithms. "
            "In this project, Member 2 implements Breadth-First Search (BFS), Depth-First Search (DFS), "
            "connected components as equivalence classes of reachability, Warshall's reflexive-transitive "
            "closure R*, k-step walk counting via matrix powers A^k, triangle counting via tr(A^3)/6, "
            "local/global clustering coefficients, and the dual adjacency-list + adjacency-matrix Graph "
            "data structure with vectorized Euclidean distance-matrix construction."
        ),
        "definitions": (
            "1. Equivalence Relation: A binary relation ~ on V is an equivalence relation iff it is "
            "reflexive (v ~ v), symmetric (u ~ v => v ~ u), and transitive (u ~ v and v ~ w => u ~ w).\n"
            "2. Connected Components: Reachability ('there exists a walk from u to v') is an equivalence "
            "relation on undirected graphs whose equivalence classes partition V into connected components.\n"
            "3. Matrix Walks & Triangles: For binary adjacency matrix A, (A^k)_{uv} counts walks of length k "
            "from u to v, and tr(A^3)/6 counts triangles (3-cycles).\n"
            "4. Clustering Coefficient: C(v) = 2*e_v / (deg(v)*(deg(v) - 1)) measures neighbor triangle density."
        ),
        "files": [
            ["src/connectivity.py", "bfs, dfs, connected_components, warshall_transitive_closure, count_walks, count_triangles, local_clustering_coefficient, global_clustering_coefficient"],
            ["src/graph_core.py", "Graph (adj list + adj/weight matrix), pairwise_distance_matrix, build_proximity_graph, build_erdos_renyi_graph"],
            ["tests/test_member2_connectivity.py", "8 unit tests for BFS, DFS, Warshall, A^k, triangles, and clustering"],
            ["tests/test_graph_core.py", "4 unit tests for Graph invariants and random graph builders"],
        ],
        "code_blocks": [
            ("src/connectivity.py", _src_of(connectivity.connected_components)),
            ("src/connectivity.py", _src_of(connectivity.warshall_transitive_closure)),
            ("src/connectivity.py", _src_of(connectivity.count_triangles)),
        ],
    },
    {
        "member": "Member 3",
        "concept": "Trees and Weighted Graph Algorithms",
        "difficulty": "Equal (1 core theory area, 5+ classes/functions, 1 theorem, 14 unit tests)",
        "summary": (
            "Member 3 owns trees, minimum spanning trees, and weighted shortest-path algorithms, along "
            "with the simulation controller and UI playback architecture. In this project, Member 3 "
            "implements Disjoint-Set Union (Union-Find with path compression and union by rank), "
            "Kruskal's MST algorithm, Prim's MST algorithm, unweighted BFS shortest paths, weighted "
            "Dijkstra shortest paths, largest-component diameter, and the pure-Python SimulationController "
            "powering Play/Pause/Step/Reset and MST/shortest-path overlays in Streamlit."
        ),
        "definitions": (
            "1. Tree & Forest: A tree is a connected acyclic undirected graph on n vertices with exactly "
            "n - 1 edges. A forest with c components has n - c edges.\n"
            "2. Minimum Spanning Tree (MST) & Cut Property: For any cut (S, V \\ S), a minimum-weight edge "
            "crossing the cut belongs to some MST, guaranteeing Kruskal's and Prim's correctness.\n"
            "3. Shortest Paths & Diameter: Dijkstra's algorithm finds minimum-weight paths for w(u, v) >= 0 "
            "in O((|V| + |E|) log |V|) time; component diameter is max_{u, v in C_max} d(u, v)."
        ),
        "files": [
            ["src/trees_and_paths.py", "UnionFind, kruskal_mst, prim_mst, shortest_path_unweighted, shortest_path_dijkstra, largest_component_diameter"],
            ["src/simulation.py", "SimulationController (play, pause, step, tick, reset, set_speed, set_mode)"],
            ["app/main.py", "2x2 sidebar controls, on_click callbacks, playback loop, MST & shortest-path overlays"],
            ["tests/test_member3_trees_paths.py", "8 unit tests for Union-Find, Kruskal, Prim, Dijkstra, and diameter"],
            ["tests/test_simulation.py", "6 unit tests for SimulationController and linear speed scaling"],
        ],
        "code_blocks": [
            ("src/trees_and_paths.py", _src_of(trees_and_paths.kruskal_mst)),
            ("src/trees_and_paths.py", _src_of(trees_and_paths.shortest_path_dijkstra)),
            ("src/simulation.py", _src_of(simulation.SimulationController.step)),
        ],
    },
    {
        "member": "Member 4",
        "concept": "Graph Coloring and Special Walks",
        "difficulty": "Equal (1 core theory area, 5 functions, 1 theorem, 11+ tests & 220-graph oracle)",
        "summary": (
            "Member 4 owns vertex coloring, bipartiteness, cycle detection, and Eulerian walks, plus "
            "verification infrastructure and exports. In this project, Member 4 implements greedy vertex "
            "coloring (largest-first and natural ordering), BFS 2-coloring bipartiteness testing, DFS cycle "
            "detection with parent tracking, Euler circuit and Euler path existence tests, CSV/PNG frame "
            "exports in the UI, and the pytest cross-validation suite against networkx on 220 random graphs."
        ),
        "definitions": (
            "1. Proper Coloring & Delta + 1 Bound: A proper k-coloring c: V -> {0, ..., k - 1} satisfies "
            "c(u) != c(v) for all {u, v} in E. Greedy coloring uses at most Delta(G) + 1 colors.\n"
            "2. Bipartite Graph: G is bipartite iff V = A U B with all edges between A and B, which holds "
            "iff G is 2-colorable (contains no odd-length cycle).\n"
            "3. Euler Circuit & Path: A connected graph has an Euler circuit (closed walk using every edge "
            "once) iff every vertex has even degree, and an Euler path iff 0 or 2 vertices have odd degree."
        ),
        "files": [
            ["src/coloring_euler.py", "greedy_coloring, is_bipartite, has_cycle, has_euler_circuit, has_euler_path"],
            ["app/main.py", "_render_csv_bytes, _render_png_bytes, coloring overlay"],
            ["tests/test_member4_coloring_euler.py", "8 unit tests for coloring bound, bipartiteness, cycles, and Euler walks"],
            ["tests/test_cross_validation.py", "220-random-graph cross-validation against networkx"],
            ["tests/test_reproducibility.py", "3 seeded determinism tests"],
        ],
        "code_blocks": [
            ("src/coloring_euler.py", _src_of(coloring_euler.greedy_coloring)),
            ("src/coloring_euler.py", _src_of(coloring_euler.is_bipartite)),
            ("src/coloring_euler.py", _src_of(coloring_euler.has_euler_circuit)),
        ],
    },
]


def build_work_distribution() -> Path:
    DOCS.mkdir(parents=True, exist_ok=True)
    doc = Document()
    _add_page_number_footer(doc)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    # Title & Overview
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_title.add_run("Random Particle Generator\n4-Member Equal-Difficulty Work Distribution")
    r_t.bold = True
    r_t.font.size = Pt(20)
    r_t.font.color.rgb = RGBColor(30, 58, 138)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s = p_sub.add_run(
        "Discrete Mathematics Project — Unique Concept Assignment, File Locations & Code Blocks\n"
        "Repository: w:\\RandomParticleGenerator"
    )
    r_s.font.size = Pt(11)
    r_s.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_heading("Equal-Difficulty Distribution Summary", level=1)
    _add_table(
        doc,
        ["Member", "Unique Discrete Math Concept", "Primary Source Files", "Test Files"],
        [
            ["Member 1", "Counting & Probability on Graphs", "src/random_graph_models.py\nsrc/particles.py", "test_member1_random_models.py\ntest_particles.py"],
            ["Member 2", "Relations, Equivalence & Connectivity", "src/connectivity.py\nsrc/graph_core.py", "test_member2_connectivity.py\ntest_graph_core.py"],
            ["Member 3", "Trees & Weighted Graph Algorithms", "src/trees_and_paths.py\nsrc/simulation.py", "test_member3_trees_paths.py\ntest_simulation.py"],
            ["Member 4", "Graph Coloring & Special Walks", "src/coloring_euler.py\napp/main.py (exports)", "test_member4_coloring_euler.py\ntest_cross_validation.py"],
        ],
    )

    # 4 Member Sections (each on a new page)
    for idx, sec in enumerate(SECTIONS, start=1):
        doc.add_page_break()
        doc.add_heading(f"Section {idx}: {sec['member']} — {sec['concept']}", level=1)
        doc.add_paragraph(f"Workload Balance: {sec['difficulty']}")

        doc.add_heading("1. What Was Implemented in the Project", level=2)
        doc.add_paragraph(sec["summary"])

        doc.add_heading("2. Assigned Discrete Mathematics Concept & Definitions", level=2)
        doc.add_paragraph(sec["definitions"])

        doc.add_heading("3. Actual File Locations", level=2)
        _add_table(doc, ["File Path", "Implemented Symbols / Role"], sec["files"])

        doc.add_heading("4. Relevant Code Blocks", level=2)
        for path_label, code in sec["code_blocks"]:
            _add_code_block(doc, path_label, code)

    out_path = DOCS / "Work_Distribution_4_Members.docx"
    doc.save(out_path)
    print(f"Saved: {out_path}")
    return out_path


if __name__ == "__main__":
    build_work_distribution()
