"""Streamlit interactive application for Random Particle Generator.

Run with:
    streamlit run app/main.py
"""

from __future__ import annotations

import csv
import io
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.coloring_euler import (
    greedy_coloring,
    has_euler_circuit,
    is_bipartite,
)
from src.connectivity import (
    connected_components,
    count_triangles,
    global_clustering_coefficient,
)
from src.experiments import (
    run_er_connectivity_sweep,
    run_rgg_connectivity_and_percolation,
)
from src.graph_core import Graph
from src.random_graph_models import (
    binomial_degree_pmf,
    poisson_degree_pmf,
)
from src.simulation import SimulationController
from src.trees_and_paths import (
    kruskal_mst,
    largest_component_diameter,
    shortest_path_dijkstra,
    shortest_path_unweighted,
)

PALETTE = [
    "#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed",
    "#0891b2", "#db2777", "#65a30d", "#ea580c", "#4f46e5",
    "#0d9488", "#b91c1c", "#1d4ed8", "#15803d", "#a21caf",
]


def _get_controller(
    n: int,
    radius: float,
    p_er: float,
    speed: float,
    seed: int,
    distribution: str,
    mode: str,
    resample_er: bool,
) -> SimulationController:
    """Initialize or update SimulationController without resetting on speed/mode changes."""
    struct_params = (n, seed, distribution)
    if "controller" not in st.session_state:
        st.session_state.controller = SimulationController(
            n=n,
            radius=radius,
            p_er=p_er,
            speed=speed,
            seed=seed,
            distribution=distribution,  # type: ignore[arg-type]
            mode=mode,  # type: ignore[arg-type]
            resample_er=resample_er,
        )
        st.session_state.struct_params = struct_params
    else:
        ctrl: SimulationController = st.session_state.controller
        if st.session_state.get("struct_params") != struct_params:
            ctrl.set_speed(speed)
            ctrl.reset(n=n, seed=seed, distribution=distribution)  # type: ignore[arg-type]
            st.session_state.struct_params = struct_params
        ctrl.set_speed(speed)
        ctrl.set_radius(radius)
        ctrl.set_p_er(p_er)
        ctrl.set_mode(mode, resample_er=resample_er)  # type: ignore[arg-type]
    return st.session_state.controller


def _cb_play() -> None:
    st.session_state.controller.play()


def _cb_pause() -> None:
    st.session_state.controller.pause()


def _cb_step() -> None:
    st.session_state.controller.step()


def _cb_reset() -> None:
    st.session_state.controller.reset()


def _build_plotly_canvas(
    positions: np.ndarray,
    graph: Graph,
    components: list[list[int]],
    coloring: dict[int, int] | None,
    mst_edges: list[tuple[int, int, float]] | None,
    path_nodes: list[int] | None,
    show_coloring: bool,
    show_mst: bool,
    show_path: bool,
) -> go.Figure:
    fig = go.Figure()

    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    for u, v, _ in graph.edge_list():
        edge_x.extend([float(positions[u, 0]), float(positions[v, 0]), None])
        edge_y.extend([float(positions[u, 1]), float(positions[v, 1]), None])

    if edge_x:
        fig.add_trace(
            go.Scatter(
                x=edge_x,
                y=edge_y,
                mode="lines",
                line={"width": 1.0, "color": "rgba(100, 116, 139, 0.45)"},
                hoverinfo="none",
                name="Edges",
            )
        )

    if show_mst and mst_edges:
        mst_x: list[float | None] = []
        mst_y: list[float | None] = []
        for u, v, _ in mst_edges:
            mst_x.extend([float(positions[u, 0]), float(positions[v, 0]), None])
            mst_y.extend([float(positions[u, 1]), float(positions[v, 1]), None])
        fig.add_trace(
            go.Scatter(
                x=mst_x,
                y=mst_y,
                mode="lines",
                line={"width": 2.8, "color": "#f59e0b"},
                hoverinfo="none",
                name="MST",
            )
        )

    if show_path and path_nodes and len(path_nodes) >= 2:
        px: list[float] = [float(positions[v, 0]) for v in path_nodes]
        py: list[float] = [float(positions[v, 1]) for v in path_nodes]
        fig.add_trace(
            go.Scatter(
                x=px,
                y=py,
                mode="lines+markers",
                line={"width": 4.0, "color": "#ef4444"},
                marker={"size": 10, "color": "#ef4444"},
                name="Shortest Path",
            )
        )

    n = graph.num_vertices
    comp_map = {v: cid for cid, comp in enumerate(components) for v in comp}
    node_colors: list[str] = []
    hover_text: list[str] = []
    for v in range(n):
        cid = comp_map.get(v, 0)
        if show_coloring and coloring is not None:
            c_idx = coloring[v]
            node_colors.append(PALETTE[c_idx % len(PALETTE)])
            hover_text.append(
                f"v={v} | deg={graph.degree(v)} | comp={cid} | color={c_idx}"
            )
        else:
            node_colors.append(PALETTE[cid % len(PALETTE)])
            hover_text.append(f"v={v} | deg={graph.degree(v)} | comp={cid}")

    fig.add_trace(
        go.Scatter(
            x=positions[:, 0],
            y=positions[:, 1],
            mode="markers",
            marker={
                "size": 9 if n <= 150 else 6,
                "color": node_colors,
                "line": {"width": 1, "color": "#ffffff"},
            },
            text=hover_text,
            hoverinfo="text",
            name="Particles",
        )
    )

    fig.update_layout(
        height=540,
        margin={"l": 10, "r": 10, "t": 10, "b": 10},
        xaxis={"range": [-2, 102], "title": "x", "constrain": "domain"},
        yaxis={"range": [-2, 102], "title": "y", "scaleanchor": "x", "scaleratio": 1},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.01, "x": 0},
        plot_bgcolor="#f8fafc",
    )
    return fig


def _render_png_bytes(
    positions: np.ndarray,
    graph: Graph,
    components: list[list[int]],
    coloring: dict[int, int] | None,
    mst_edges: list[tuple[int, int, float]] | None,
    path_nodes: list[int] | None,
    show_coloring: bool,
    show_mst: bool,
    show_path: bool,
    title: str,
) -> bytes:
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    for u, v, _ in graph.edge_list():
        ax.plot(
            [positions[u, 0], positions[v, 0]],
            [positions[u, 1], positions[v, 1]],
            color="#94a3b8",
            alpha=0.45,
            linewidth=0.8,
            zorder=1,
        )
    if show_mst and mst_edges:
        for u, v, _ in mst_edges:
            ax.plot(
                [positions[u, 0], positions[v, 0]],
                [positions[u, 1], positions[v, 1]],
                color="#f59e0b",
                linewidth=2.2,
                zorder=2,
            )
    if show_path and path_nodes and len(path_nodes) >= 2:
        ax.plot(
            positions[path_nodes, 0],
            positions[path_nodes, 1],
            color="#ef4444",
            linewidth=3.0,
            zorder=3,
        )

    comp_map = {v: cid for cid, comp in enumerate(components) for v in comp}
    colors = [
        PALETTE[(coloring[v] if show_coloring and coloring else comp_map[v]) % len(PALETTE)]
        for v in range(graph.num_vertices)
    ]
    ax.scatter(
        positions[:, 0],
        positions[:, 1],
        c=colors,
        s=36,
        edgecolors="white",
        linewidths=0.6,
        zorder=4,
    )
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.set_facecolor("#f8fafc")
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return buf.getvalue()


def _render_csv_bytes(graph: Graph, positions: np.ndarray) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["u", "v", "weight", "ux", "uy", "vx", "vy"])
    for u, v, w in graph.edge_list():
        writer.writerow([
            u, v, f"{w:.6f}",
            f"{positions[u, 0]:.4f}", f"{positions[u, 1]:.4f}",
            f"{positions[v, 0]:.4f}", f"{positions[v, 1]:.4f}",
        ])
    return buf.getvalue().encode("utf-8")


def _render_aceternity_loader(text: str = "GENERATING GRAPH", height: int = 220) -> None:
    """Render an HTML5 Canvas port of Aceternity UI's image-generation-loader."""
    safe_text = text.upper().replace('"', "")
    html = f"""
    <div style="position:relative;width:100%;height:{height}px;border-radius:12px;overflow:hidden;
                background:#0b1120;border:1px solid #1e293b;display:flex;align-items:center;justify-content:center;">
      <canvas id="aceternity-loader" style="width:100%;height:100%;display:block;"></canvas>
    </div>
    <script>
      (function() {{
        const canvas = document.getElementById("aceternity-loader");
        const ctx = canvas.getContext("2d");
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.getBoundingClientRect();
        const W = Math.max(320, rect.width || 640);
        const H = {height};
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        ctx.scale(dpr, dpr);

        const cellSize = 5, gap = 2, step = cellSize + gap;
        const bandHeight = 48, duration = 2600;
        const cols = Math.floor(W / step);
        const rows = Math.floor(H / step);

        // Offscreen text mask
        const maskCanvas = document.createElement("canvas");
        maskCanvas.width = W;
        maskCanvas.height = H;
        const mctx = maskCanvas.getContext("2d");
        mctx.fillStyle = "#ffffff";
        mctx.font = "bold 24px ui-monospace, SFMono-Regular, Menlo, monospace";
        mctx.textAlign = "center";
        mctx.textBaseline = "middle";
        mctx.fillText("{safe_text}", W / 2, H / 2);
        const maskData = mctx.getImageData(0, 0, W, H).data;

        function easeInOut(t) {{
          return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
        }}

        let start = performance.now();
        function frame(now) {{
          const elapsed = (now - start) % duration;
          const progress = easeInOut(elapsed / duration);
          const scanY = progress * (H + bandHeight) - bandHeight / 2;

          ctx.clearRect(0, 0, W, H);
          ctx.fillStyle = "#0b1120";
          ctx.fillRect(0, 0, W, H);

          for (let r = 0; r < rows; r++) {{
            const cy = r * step + cellSize / 2;
            const dist = Math.abs(cy - scanY);
            const inBand = dist <= bandHeight;
            for (let c = 0; c < cols; c++) {{
              const cx = c * step + cellSize / 2;
              const px = Math.min(W - 1, Math.floor(cx));
              const py = Math.min(H - 1, Math.floor(cy));
              const isText = maskData[(py * W + px) * 4 + 3] > 80;

              let alpha = 0.08;
              let scale = 1.0;
              if (cy < scanY) {{
                alpha = isText ? 0.85 : 0.22;
              }}
              if (inBand) {{
                const bandFactor = 1.0 - dist / bandHeight;
                const shimmer = 0.5 + 0.5 * Math.sin(now * 0.012 + c * 0.35 + r * 0.25);
                alpha = Math.min(1.0, (isText ? 0.95 : 0.35) + bandFactor * 0.65 * shimmer);
                scale = 1.0 + 0.35 * bandFactor * shimmer;
              }} else if (isText) {{
                alpha = Math.max(alpha, 0.45);
              }}

              const s = cellSize * scale;
              const ox = cx - s / 2;
              const oy = cy - s / 2;
              ctx.fillStyle = isText
                ? `rgba(147, 197, 253, ${{alpha.toFixed(3)}})`
                : `rgba(59, 130, 246, ${{alpha.toFixed(3)}})`;
              ctx.fillRect(ox, oy, s, s);
            }}
          }}
          requestAnimationFrame(frame);
        }}
        requestAnimationFrame(frame);
      }})();
    </script>
    """
    components.html(html, height=height + 4)


def main() -> None:
    st.set_page_config(
        page_title="Random Particle Generator — Discrete Math",
        layout="wide",
    )
    st.title("Random Particle Generator — Dynamic Graph Theory Lab")

    with st.sidebar:
        st.header("Simulation Controls")
        mode = st.radio("Graph Mode", ["Geometric", "Erdos-Renyi"], horizontal=True)
        n = st.slider("Particles N", min_value=5, max_value=500, value=60, step=5)
        radius = st.slider("Interaction Radius r", min_value=2.0, max_value=50.0, value=18.0, step=0.5)
        p_er = st.slider("Erdos-Renyi p", min_value=0.0, max_value=1.0, value=0.08, step=0.01)
        resample_er = st.checkbox("Resample graph each step", value=False)
        speed = st.slider("Particle Speed", min_value=0.0, max_value=10.0, value=2.5, step=0.5)
        steps_per_sec = st.slider("Steps per second", min_value=1, max_value=20, value=6, step=1)
        seed = int(st.number_input("Random Seed", min_value=0, max_value=999999, value=42, step=1))
        distribution = st.selectbox("Initial Distribution", ["uniform", "clustered"])

        ctrl = _get_controller(
            n=n,
            radius=radius,
            p_er=p_er,
            speed=speed,
            seed=seed,
            distribution=distribution,
            mode=mode,
            resample_er=resample_er,
        )

        # 2x2 button grid with full labels and on_click callbacks.
        row1_c1, row1_c2 = st.columns(2)
        row1_c1.button("Play", on_click=_cb_play, use_container_width=True, disabled=ctrl.running)
        row1_c2.button("Pause", on_click=_cb_pause, use_container_width=True, disabled=not ctrl.running)

        row2_c1, row2_c2 = st.columns(2)
        row2_c1.button("Step", on_click=_cb_step, use_container_width=True, disabled=ctrl.running)
        row2_c2.button("Reset", on_click=_cb_reset, use_container_width=True)

        st.divider()
        st.header("Graph Overlays")
        show_mst = st.checkbox("Overlay MST (Kruskal)", value=False)
        show_coloring = st.checkbox("Overlay Greedy Coloring", value=False)
        show_path = st.checkbox("Overlay Shortest Path", value=False)
        src_v = int(st.number_input("Source vertex u", min_value=0, max_value=n - 1, value=0, step=1))
        dst_v = int(st.number_input("Target vertex v", min_value=0, max_value=n - 1, value=min(1, n - 1), step=1))
        path_metric = st.radio("Path Metric", ["Weighted (Dijkstra)", "Unweighted (BFS)"], horizontal=True)

    # Simulation rendering follows below; playback ticks at the end of main()
    # so each frame flushes cleanly to the browser before the next step.

    positions = ctrl.positions
    graph = ctrl.graph
    components = connected_components(graph)
    mst_weight, mst_edges = kruskal_mst(graph)
    coloring = greedy_coloring(graph)

    path_nodes: list[int] | None = None
    path_cost_str = "N/A"
    if show_path:
        if path_metric.startswith("Weighted"):
            res = shortest_path_dijkstra(graph, src_v, dst_v)
            if res is not None:
                path_cost_str = f"{res[0]:.2f} (weighted)"
                path_nodes = res[1]
            else:
                path_cost_str = "Unreachable"
        else:
            res_u = shortest_path_unweighted(graph, src_v, dst_v)
            if res_u is not None:
                path_cost_str = f"{len(res_u) - 1} hops"
                path_nodes = res_u
            else:
                path_cost_str = "Unreachable"

    degs = graph.degrees()
    avg_deg = float(np.mean(degs)) if n > 0 else 0.0
    clustering = global_clustering_coefficient(graph)
    triangles = count_triangles(graph)
    bipartite, _ = is_bipartite(graph)
    eulerian = has_euler_circuit(graph)
    diameter = largest_component_diameter(graph, weighted=False) if n <= 200 else float("nan")

    tabs = st.tabs([
        "Live Simulation",
        "Discrete Math Experiments",
    ])

    # ------------------------------------------------------------------
    # Tab 0: Live Simulation
    # ------------------------------------------------------------------
    with tabs[0]:
        left_col, right_col = st.columns([1.65, 1.0])

        with left_col:
            status_tag = "Playing" if ctrl.running else "Paused"
            st.subheader(f"Step {ctrl.step_count} — {mode} Graph ({status_tag})")
            fig_canvas = _build_plotly_canvas(
                positions=positions,
                graph=graph,
                components=components,
                coloring=coloring,
                mst_edges=mst_edges,
                path_nodes=path_nodes,
                show_coloring=show_coloring,
                show_mst=show_mst,
                show_path=show_path,
            )
            st.plotly_chart(fig_canvas, width="stretch")

            exp_c1, exp_c2, exp_c3 = st.columns(3)
            exp_c1.download_button(
                "Export Edge List (CSV)",
                data=_render_csv_bytes(graph, positions),
                file_name=f"graph_step_{ctrl.step_count}.csv",
                mime="text/csv",
            )
            exp_c2.download_button(
                "Export Canvas (PNG)",
                data=_render_png_bytes(
                    positions, graph, components, coloring, mst_edges, path_nodes,
                    show_coloring, show_mst, show_path,
                    f"{mode} Graph (N={n}, step={ctrl.step_count})",
                ),
                file_name=f"graph_step_{ctrl.step_count}.png",
                mime="image/png",
            )
            if exp_c3.button("Preview Scan Loader", use_container_width=True):
                loader_ph = st.empty()
                with loader_ph.container():
                    _render_aceternity_loader("GENERATING GRAPH", height=200)
                time.sleep(2.6)
                loader_ph.empty()

        with right_col:
            st.subheader("Graph Statistics")
            m1, m2, m3 = st.columns(3)
            m1.metric("|V|", n)
            m2.metric("|E|", graph.num_edges)
            m3.metric("Components", len(components))

            m4, m5, m6 = st.columns(3)
            m4.metric("Avg Degree", f"{avg_deg:.2f}")
            m5.metric("Diameter (hops)", f"{diameter:.0f}" if not np.isnan(diameter) else ">200N")
            m6.metric("Clustering", f"{clustering:.3f}")

            m7, m8 = st.columns(2)
            m7.metric("Mean displacement / step", f"{ctrl.mean_displacement:.3f}")
            m8.metric("MST weight", f"{mst_weight:.2f}")

            st.caption(
                f"Triangles: **{triangles}** | Colors used: **{len(set(coloring.values()))}** | "
                f"Bipartite: **{bipartite}** | Euler circuit: **{eulerian}**"
            )
            if show_path:
                st.info(f"Shortest path ({src_v} -> {dst_v}): {path_cost_str}")

            st.subheader("Degree Histogram vs Binomial / Poisson")
            max_d = int(np.max(degs)) if n > 0 else 0
            k_vals = np.arange(0, max_d + 2)
            p_eff = avg_deg / max(1, n - 1)
            fig_h, ax_h = plt.subplots(figsize=(5.0, 2.8))
            ax_h.hist(
                degs,
                bins=np.arange(0, max_d + 2) - 0.5,
                density=True,
                alpha=0.65,
                color="#3b82f6",
                label="Empirical",
            )
            ax_h.plot(k_vals, binomial_degree_pmf(k_vals, n, p_eff), "o-", color="#dc2626", label="Binomial")
            ax_h.plot(k_vals, poisson_degree_pmf(k_vals, avg_deg), "s--", color="#059669", label="Poisson")
            ax_h.set_xlabel("Degree k")
            ax_h.set_ylabel("Density")
            ax_h.legend()
            fig_h.tight_layout()
            st.pyplot(fig_h)
            plt.close(fig_h)

            st.subheader("Adjacency Matrix Heatmap")
            fig_a, ax_a = plt.subplots(figsize=(5.0, 2.8))
            ax_a.imshow(graph.adj_matrix, cmap="Blues", interpolation="nearest")
            ax_a.set_xlabel("Vertex v")
            ax_a.set_ylabel("Vertex u")
            fig_a.tight_layout()
            st.pyplot(fig_a)
            plt.close(fig_a)

    # ------------------------------------------------------------------
    # Tab 1: Discrete Math Experiments
    # ------------------------------------------------------------------
    with tabs[1]:
        st.subheader("Monte Carlo Graph Theory Experiments")
        exp_n = st.slider("Experiment N", 30, 150, 80, 10)
        exp_trials = st.slider("Trials per point", 10, 50, 25, 5)
        if st.button("Run Connectivity & Percolation Experiments"):
            loader_slot = st.empty()
            with loader_slot.container():
                _render_aceternity_loader("RUNNING MONTE CARLO SWEEP", height=220)
            er_res = run_er_connectivity_sweep(n=exp_n, trials=exp_trials, seed=seed)
            rgg_res = run_rgg_connectivity_and_percolation(n=exp_n, trials=exp_trials, seed=seed)
            loader_slot.empty()

            ec1, ec2 = st.columns(2)
            with ec1:
                fig_er, ax_er = plt.subplots(figsize=(5.5, 3.6))
                ax_er.plot(er_res.params, er_res.connected_prob, "o-", label="Empirical P(connected)")
                ax_er.axvline(
                    er_res.theoretical_threshold,
                    color="#dc2626",
                    linestyle="--",
                    label=f"p* = ln(n)/n = {er_res.theoretical_threshold:.4f}",
                )
                ax_er.set_title(f"G(n, p) Connectivity Threshold (n={exp_n})")
                ax_er.set_xlabel("p")
                ax_er.set_ylabel("P(connected)")
                ax_er.legend()
                ax_er.grid(alpha=0.3)
                fig_er.tight_layout()
                st.pyplot(fig_er)
                plt.close(fig_er)

            with ec2:
                fig_rgg, ax_rgg = plt.subplots(figsize=(5.5, 3.6))
                ax_rgg.plot(rgg_res["radii"], rgg_res["giant_component_fraction"], "s-", color="#059669", label="|C_max|/n")
                ax_rgg.plot(rgg_res["radii"], rgg_res["connected_prob"], "o--", color="#2563eb", label="P(connected)")
                ax_rgg.set_title(f"RGG Percolation & Connectivity (N={exp_n})")
                ax_rgg.set_xlabel("Radius r")
                ax_rgg.set_ylabel("Fraction")
                ax_rgg.legend()
                ax_rgg.grid(alpha=0.3)
                fig_rgg.tight_layout()
                st.pyplot(fig_rgg)
                plt.close(fig_rgg)

            fig_deg, ax_deg = plt.subplots(figsize=(7.5, 3.3))
            ax_deg.plot(rgg_res["radii"], rgg_res["theoretical_mean_degree"], "--", color="#dc2626", label="(N-1)*pi*r^2/Area")
            ax_deg.plot(rgg_res["radii"], rgg_res["measured_mean_degree"], "o-", color="#7c3aed", label="Measured mean degree (boundary effect)")
            ax_deg.set_title("Expected Degree vs Measured Mean Degree")
            ax_deg.set_xlabel("Radius r")
            ax_deg.set_ylabel("Mean Degree")
            ax_deg.legend()
            ax_deg.grid(alpha=0.3)
            fig_deg.tight_layout()
            st.pyplot(fig_deg)
            plt.close(fig_deg)

    if ctrl.running:
        time.sleep(1.0 / steps_per_sec)
        ctrl.tick()
        st.rerun()


if __name__ == "__main__":
    main()
