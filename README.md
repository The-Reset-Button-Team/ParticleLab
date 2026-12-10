# Random Particle Generator

A Discrete Mathematics & Graph Theory simulation project modeling $N$ particles moving in a 2D box $[0, W] \times [0, H]$ as a dynamic **Random Geometric Graph** $G_t = (V, E_t)$, paired with an **Erdős–Rényi** $G(n, p)$ comparison mode.

All graph data structures and algorithms are implemented **from scratch** in Python and NumPy. `networkx` is used strictly inside `tests/` for cross-validation.

---

## 4-Member Equal Split

| Member | Discrete Math Concept | Primary Module(s) | Supporting Tech |
|---|---|---|---|
| **Member 1** | Counting & Probability on Graphs | `src/random_graph_models.py`, `src/particles.py` | NumPy, seeded RNG, particle motion & reflecting walls |
| **Member 2** | Relations, Equivalence & Connectivity | `src/connectivity.py`, `src/graph_core.py` | Dual adj list + matrix, distance-matrix builder, Plotly canvas |
| **Member 3** | Trees & Weighted Graph Algorithms | `src/trees_and_paths.py`, `src/simulation.py` | Streamlit UI, `session_state`, 2×2 callbacks, `st.fragment` playback, overlays |
| **Member 4** | Graph Coloring & Special Walks | `src/coloring_euler.py`, `tests/` | `pytest`, `networkx` (tests only), CSV/PNG exports, `README.md` |

---

## Setup & Installation

Requires **Python 3.11+**.

```bash
pip install -r requirements.txt
```

---

## Run the Application

```bash
streamlit run app/main.py
```

The UI provides:
- **Live Simulation**: 2×2 `Play` / `Pause` / `Step` / `Reset` controls, `Steps per second` and `Particle Speed` sliders, `Mean displacement / step` readout, Geometric vs fixed/resampled Erdős–Rényi modes, MST/coloring/shortest-path overlays, and CSV/PNG export.
- **Concept Tabs**: Dedicated tabs for **Counting & Probability**, **Relations & Connectivity**, **Trees & Weighted Paths**, and **Coloring & Euler Walks**, plus **Discrete Math Experiments**.

---

## Run Tests

```bash
python -m pytest -v
```

Includes unit tests for every member module, `SimulationController` tests, property tests (`src/theorems.py`), seeded reproducibility tests, and cross-validation against `networkx` on 220 random graphs (`tests/test_cross_validation.py`).

To rebuild the Word study guide (`docs/Team_Study_Guide.docx`):

```bash
python docs/build_team_guide.py
```
