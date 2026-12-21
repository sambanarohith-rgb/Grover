"""Correct, small-scale implementation of Grover's search algorithm.

The oracle marks exactly one computational-basis state. The diffusion operator
reflects amplitudes about their mean. No mathematically incorrect fallback
operators are used: unsupported circuit construction fails loudly.
"""
from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit.circuit.library import MCXGate


def _validate_problem(n: int, target: int | None = None) -> None:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer")
    if target is not None:
        if not isinstance(target, int) or isinstance(target, bool):
            raise ValueError("target must be an integer")
        if not 0 <= target < (1 << n):
            raise ValueError(f"target must be in [0, {(1 << n) - 1}]")


def optimal_iterations(n: int, marked_states: int = 1) -> int:
    """Return the nearest integer to the usual first Grover peak.

    This is a useful default, not a guarantee of optimality for every
    multi-solution problem.
    """
    _validate_problem(n)
    total = 1 << n
    if not isinstance(marked_states, int) or isinstance(marked_states, bool):
        raise ValueError("marked_states must be an integer")
    if not 1 <= marked_states <= total:
        raise ValueError("marked_states must be between 1 and 2**n")
    import math
    theta = math.asin((marked_states / total) ** 0.5)
    if marked_states == total:
        return 0
    return max(0, round(math.pi / (4 * theta) - 0.5))


def _append_mcz(qc: QuantumCircuit, n: int) -> None:
    """Apply a phase flip to |11...1> using an MCX conjugated by H."""
    target = n - 1
    if n == 1:
        qc.z(target)
        return
    qc.h(target)
    qc.append(MCXGate(n - 1), list(range(n)))
    qc.h(target)


def grover_oracle(n: int, target: int) -> QuantumCircuit:
    """Build O|x> = -|x> for x == target and |x> otherwise."""
    _validate_problem(n, target)
    qc = QuantumCircuit(n, name=f"Oracle({target})")
    # Map the marked bit string to |11...1>, phase flip, then uncompute.
    zero_positions = [i for i in range(n) if ((target >> i) & 1) == 0]
    for qubit in zero_positions:
        qc.x(qubit)
    _append_mcz(qc, n)
    for qubit in reversed(zero_positions):
        qc.x(qubit)
    return qc


def diffusion_operator(n: int) -> QuantumCircuit:
    """Build D = 2|s><s| - I, up to an irrelevant global phase."""
    _validate_problem(n)
    qc = QuantumCircuit(n, name="Diffusion")
    qc.h(range(n))
    qc.x(range(n))
    _append_mcz(qc, n)
    qc.x(range(n))
    qc.h(range(n))
    return qc


def grover_circuit(n: int, target: int, iterations: int | None = None) -> QuantumCircuit:
    """Build a measured Grover circuit for one marked basis state."""
    _validate_problem(n, target)
    if iterations is None:
        iterations = optimal_iterations(n)
    if not isinstance(iterations, int) or isinstance(iterations, bool) or iterations < 0:
        raise ValueError("iterations must be a non-negative integer")

    qc = QuantumCircuit(n, n)
    qc.h(range(n))
    oracle = grover_oracle(n, target)
    diffusion = diffusion_operator(n)
    for _ in range(iterations):
        qc.compose(oracle, inplace=True)
        qc.compose(diffusion, inplace=True)
    qc.measure(range(n), range(n))
    return qc
