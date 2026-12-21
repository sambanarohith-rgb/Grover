# Grover's Search Algorithm

A small, reproducible Qiskit implementation of Grover search for one marked
computational-basis state. The project separates circuit construction,
analytical ideal probabilities, and sampled simulator results.

> **Scope:** This is an educational, small-qubit implementation. It is not a
> claim of quantum advantage or production-scale search performance.

## Requirements

- Python 3.10+
- Qiskit 1.x or newer
- Qiskit Aer
- NumPy, Matplotlib

Install and test:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

## Run a simulator experiment

```bash
python -m src.run_grover --n 3 --target 5 --shots 4096
```

The runner uses Qiskit Aer, transpiles the circuit for the simulator, and writes
sampled counts to `results/grover_counts.csv`. If `--iterations` is omitted,
the usual first-peak iteration estimate is used.

## Generate theoretical ideal probabilities

```bash
python -m src.generate_results --n 3 --target 5
```

This writes a CSV and PNG under `results/`. These files are analytical
probability distributions from the ideal Grover amplitude-amplification
formula; they are **not** simulator measurements. Use the simulator runner
when shot-sampled results are required.

## Code layout

- `src/grover.py`: phase oracle, diffusion operator, and measured circuit.
- `src/run_grover.py`: Qiskit Aer execution and CSV export.
- `src/generate_results.py`: ideal theoretical probability calculations.
- `tests/`: mathematical operator and input-validation tests.
- `notebooks/`: walkthrough notebook.
- `docs/technical_summary.md`: algorithm and validation notes.

## Algorithm

For one marked state among (N=2^n) states, define
(	heta=arcsin(1/sqrt{N})). After (r) Grover iterations, the ideal
success probability is

```
P(success) = sin²((2r + 1) θ)
```

The oracle applies a phase of -1 only to the marked basis state. The diffusion
operator is (D=2|s\rangle\langle s|-I), where (|s\rangle) is the uniform
superposition. The common first-peak iteration estimate is approximately
(pi\sqrt{N}/4), rounded to an integer.

## Limitations

- The current public API handles a single marked basis state.
- The implementation targets small circuits and simulator-based learning.
- Hardware noise, device connectivity, and resource scaling require separate
  experiments; no hardware performance claims are made here.
