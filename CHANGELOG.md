# Changelog

## [0.2.0] — Bug Fixes, 4-Member Split & Team Study Guide

### Bug Fixes (Part A)
- **A1 (Particle Speed Slider):** Decoupled `speed` from `SimulationController` reset parameters so changing `Particle Speed` updates velocity scaling (`x += v * speed * dt`) on the next step without resetting to Step 0. Kept Erdős–Rényi edges fixed while particles move (with a new `"Resample graph each step"` toggle) and added a live `"Mean displacement / step"` readout.
- **A2 (Control Buttons & Playback):** Created pure-Python `SimulationController` in `src/simulation.py` (`play`, `pause`, `step`, `reset`) with `step()` ignored while running. Replaced the narrow 4-column sidebar buttons with a 2×2 `use_container_width=True` grid (`"Play"`, `"Pause"`, `"Step"`, `"Reset"`) wired via `on_click` callbacks and `@st.fragment(run_every=...)` controlled by a `"Steps per second"` slider.
- **A3 (UI Cleanup):** Removed the `"Live Theorem Checks"` PASS/FAIL panel from `app/main.py` and `README.md`; kept `src/theorems.py` strictly for `pytest` verification.

### Restructuring & Documentation (Parts B–D)
- **4-Member Split:** Organized algorithms into `src/random_graph_models.py` (Member 1), `src/connectivity.py` (Member 2), `src/trees_and_paths.py` (Member 3), and `src/coloring_euler.py` (Member 4), each with `Owner: Member N` docstrings, definitions, and complexities.
- **Concept Tabs:** Added 4 dedicated Concept tabs in `app/main.py` alongside `Live Simulation` and `Discrete Math Experiments`.
- **Tests:** Added `tests/test_simulation.py` and 4 per-member test suites (`>= 8` tests each); 64/64 tests pass.
- **Study Guide:** Added `docs/build_team_guide.py` and generated `docs/Team_Study_Guide.docx` (with 8.79% chapter word-count spread and PDF/PNG layout inspection).

## [0.1.0] — Initial Release
- Initial Random Geometric Graph and Erdős–Rényi simulation, from-scratch graph algorithms, experiments, and Streamlit UI.
