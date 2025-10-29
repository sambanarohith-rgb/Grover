# Grover-Project-Complete

Stand-alone, production-quality GitHub repository for educational experiments with **Grover's search algorithm**.

This repository contains:
- `src/` — production-ready Python modules (Qiskit compatible) with detailed docstrings and type hints.
- `notebooks/` — interactive Jupyter notebooks explaining the algorithm, oracle design, and sample results.
- `results/` — pre-generated sample outputs (PNG + CSV) for quick inspection (n=2..4 examples).
- `report/` — uploaded Grover algorithm.docx (if provided) and a concise technical summary `docs/technical_summary.md`.
- `tests/` — unit-style import tests and small behavior tests (mocks Qiskit when necessary).
- `.github/workflows/ci.yml` — CI to run linting and tests on push/PR.
- `git_push_repo.sh` — helper script to create & push repository to `sambanarohith-rgb/Grover-Project-Complete`.

## Goals and scope

This repo is intended for:
- Demonstrating Grover's algorithm at small scale (n ≤ 6) — oracle + diffusion operators.
- Showing how to convert logical oracles into gate-level Qiskit circuits (with fallbacks).
- Offering reproducible sample data without Qiskit (pure-Python generator) and optional Qiskit-driven simulations.

## Quick start (no Qiskit required)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/generate_results.py     # produces plots in results/
jupyter notebook notebooks/Grover_Walkthrough.ipynb
```

## Quick start (with Qiskit)
```bash
pip install -r requirements.txt
pip install qiskit qiskit-aer
python -m src.run_grover --n 3 --target 5 --iterations 1 --shots 1024 --backend aer_simulator
```

## Technical summary (short)
Grover's algorithm performs amplitude amplification to increase the probability of a marked state in an unstructured database. For a single marked item among N=2^n, it needs ~π/4 * sqrt(N) iterations. This implementation focuses on clarity, small-n gate-level circuits, and options for oracle construction (classical-table oracle, function-based oracle, and modular multi-controlled oracles using Qiskit mct).

See `docs/technical_summary.md` and the notebook for full exposition and references.


## Decomposition tools
- `src/decompose_oracle.py` — builds an ancilla-based oracle sequence and (if Qiskit installed) transpiles it to elementary gates.
- `src/decompose_diffusion.py` — builds diffusion sequence and (if Qiskit installed) transpiles it.
