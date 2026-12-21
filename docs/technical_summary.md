# Technical Summary — Grover Search

## Mathematical definition

For a search space of size (N=2^n) containing one marked state (t), the
phase oracle is

[
O|x\rangle = (-1)^{[x=t]}|x\rangle.
]

The diffusion operator reflects amplitudes about their mean:

[
D = 2|s\rangle\langle s| - I,qquad
|s\rangle = \frac{1}{\sqrt{N}}\sum_{x=0}^{N-1}|x\rangle.
]

One Grover iteration is (G=DO). With
(	heta=\arcsin(1/\sqrt{N})), after (r) iterations the ideal success
probability is

[
P(t)=\sin^2((2r+1)\theta).
]

The implementation's default iteration count rounds the first-peak estimate
(pi/(4\theta)-1/2). For small search spaces, integer rounding can cause
overshooting; callers can provide an explicit iteration count.

## Circuit construction

- The oracle maps zero bits of the marked bit string to one with X gates,
  applies a multi-controlled phase flip, and uncomputes the X gates.
- The multi-controlled phase flip is constructed by conjugating a
  multi-controlled X with Hadamard gates.
- The diffusion operator applies Hadamards and X gates around the same
  all-ones phase flip. Its matrix is checked against
  (2|s\rangle\langle s|-I), allowing a global phase.
- Circuit construction fails visibly if Qiskit cannot construct a requested
  operation. It does not silently substitute a different operator.

## Reproducibility and validation

Run `python -m pytest -q` to test:
- Exact oracle matrices for several qubit counts and marked states.
- Diffusion matrices against the mathematical reflection.
- Probability normalization and the one-qubit exact-success case.
- Circuit measurement wiring and invalid inputs.

Use `python -m src.run_grover` for shot-sampled Aer results. The
`generate_results.py` script writes analytical probabilities only; those
artifacts must not be described as simulator output.

## Current limitations

- The public implementation supports one marked state.
- The project is intended for small-qubit educational experiments.
- No noisy-device or hardware benchmark is claimed by this code.
- Gate counts and transpiled resource metrics should be collected separately
  for a specified backend and basis gate set.

## References

- L. K. Grover, “A fast quantum mechanical algorithm for database search,”
  *Proceedings of the 28th Annual ACM Symposium on Theory of Computing* (1996).
- M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*,
  Cambridge University Press (2010).
