# Technical Summary — Grover Project

## Algorithmic steps
1. Prepare uniform superposition on n qubits: apply H^⊗n.
2. Apply oracle O that flips the phase of the target state |t⟩: O|x⟩ = -|x⟩ if x==t else |x⟩.
3. Apply diffusion (inversion-about-average) operator D = 2|s⟩⟨s| - I.
4. Repeat steps 2–3 ~π/4 * sqrt(2^n) times, then measure.

## Oracle design choices
- **Classical truth-table oracle**: for small n (n ≤ 6), construct using X gates and multi-controlled Toffoli (mct).
- **Arithmetic oracles**: encode functions (e.g., f(x)==0) using reversible arithmetic — out of scope here.
- **Approximate / fallback oracle**: if mct unavailable, use Z on one qubit as a placeholder for demonstration (documented in code).

## Gate-level considerations
- Using Qiskit's `mct` requires ancilla qubits for n>3 in some backends; this repo uses mct where available and documents ancilla counts.
- The diffusion operator can be implemented with H, X, an (n-1)-controlled Z, then X, H (standard).
- For very small n, explicit gate-counts are written in notebook and comments.

## Reproducibility
- `src/generate_results.py` produces deterministic sample probability distributions (seeded) to mimic idealized Grover output for documentation and CI.
- If Qiskit is installed, `src/run_grover.py` will run the constructed circuit on Aer and produce counts CSV for inspection.

## References
- Grover L. K., "A fast quantum mechanical algorithm for database search", 1996.
- Nielsen & Chuang, _Quantum Computation and Quantum Information_ (chapter on amplitude amplification).
