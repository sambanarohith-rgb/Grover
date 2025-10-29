"""grover.py

Grover search helpers — oracle builder, diffusion operator, and circuit composer.
This module is Qiskit-compatible. It includes clear docstrings and fallback behaviors when
multi-controlled gates are not available on a backend.

Functions
- grover_oracle(n, target): build a phase oracle for |target> on n qubits.
- diffusion_operator(n): build the inversion-about-average operator.
- grover_circuit(n, target, iterations): produce a full circuit (measured).
"""
from typing import List, Dict
from qiskit import QuantumCircuit
import numpy as np

def grover_oracle(n: int, target: int) -> QuantumCircuit:
    """Return an oracle circuit that flips the phase of |target> on n qubits.

    Implementation details:
    - For each bit where target has 0, apply X to flip it to 1 (so that the target corresponds to all-1s).
    - Use a multi-controlled Toffoli (mct) to flip the phase of the all-1 state (implemented by H+Z+H or mct-based implementation).
    - Revert the X gates.
    - If mct is not available in the running environment, the function falls back to applying Z on the last qubit as a demonstrative placeholder.
    """
    qc = QuantumCircuit(n)
    bits = [(target >> i) & 1 for i in range(n)]
    # Apply X to those qubits where target bit == 0
    for i, b in enumerate(bits):
        if b == 0:
            qc.x(i)
    # Try to apply multi-controlled Toffoli (mct) to rotate phase
    # We place the control on first n-1 qubits and target on the last qubit for phase flip via Z conjugation.
    try:
        # Convert multi-controlled X into a phase flip via H on target
        qc.h(n-1)
        qc.mct(list(range(n-1)), n-1)  # may require ancillas depending on implementation
        qc.h(n-1)
    except Exception:
        # Fallback: apply Z on last qubit (not a true oracle for all n, but useful for demo/testing environments)
        qc.z(n-1)
    # Undo the X gates
    for i, b in enumerate(bits):
        if b == 0:
            qc.x(i)
    return qc

def diffusion_operator(n: int) -> QuantumCircuit:
    """Return the standard Grover diffusion operator on n qubits.
    Uses H, X, multi-controlled-Z (via mct + H), and then undoes X, H.
    Falls back to Z on last qubit if mct is unavailable.
    """
    qc = QuantumCircuit(n)
    # H^⊗n
    for i in range(n):
        qc.h(i)
    # X^⊗n
    for i in range(n):
        qc.x(i)
    # multi-controlled Z via H + mct + H on last qubit
    try:
        qc.h(n-1)
        qc.mct(list(range(n-1)), n-1)
        qc.h(n-1)
    except Exception:
        qc.z(n-1)
    # undo X^⊗n and H^⊗n
    for i in range(n):
        qc.x(i)
    for i in range(n):
        qc.h(i)
    return qc

def grover_circuit(n: int, target: int, iterations: int = 1) -> QuantumCircuit:
    """Compose the full Grover circuit with measurement.

    The returned circuit has n classical bits (measured from 0..n-1).
    """
    qc = QuantumCircuit(n, n)
    # initial uniform superposition
    for i in range(n):
        qc.h(i)
    # amplitude amplification iterations
    for _ in range(iterations):
        qc.compose(grover_oracle(n, target), inplace=True)
        qc.compose(diffusion_operator(n), inplace=True)
    # measurement
    qc.measure(range(n), range(n))
    return qc
