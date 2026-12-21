import math

import numpy as np
import pytest
from qiskit.quantum_info import Operator

from src.grover import (
    diffusion_operator,
    grover_circuit,
    grover_oracle,
    optimal_iterations,
)
from src.generate_results import grover_probabilities


@pytest.mark.parametrize("n", [1, 2, 3, 4])
@pytest.mark.parametrize("target_mode", ["zero", "middle", "max"])
def test_oracle_marks_exactly_one_state(n, target_mode):
    target = {"zero": 0, "middle": 2 ** (n - 1), "max": 2**n - 1}[target_mode]
    matrix = Operator(grover_oracle(n, target)).data
    expected = np.eye(2**n, dtype=complex)
    expected[target, target] = -1
    np.testing.assert_allclose(matrix, expected, atol=1e-10)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_diffusion_is_reflection_about_uniform_state(n):
    dimension = 2**n
    uniform = np.ones(dimension) / math.sqrt(dimension)
    expected = 2 * np.outer(uniform, uniform) - np.eye(dimension)
    actual = Operator(diffusion_operator(n)).data
    # The circuit convention can differ by a global phase; compare both.
    if np.allclose(actual, -expected, atol=1e-10):
        actual = -actual
    np.testing.assert_allclose(actual, expected, atol=1e-10)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_theoretical_probabilities_are_normalized_and_marked_state_is_peak(n):
    target = min(2**n - 1, 3)
    probabilities = grover_probabilities(n, target)
    assert probabilities.sum() == pytest.approx(1.0)
    assert probabilities[target] == pytest.approx(probabilities.max())


def test_optimal_iteration_defaults_and_circuit_measurement():
    assert optimal_iterations(3) == 2
    circuit = grover_circuit(3, 5)
    assert circuit.num_qubits == 3
    assert circuit.num_clbits == 3
    assert circuit.count_ops().get("measure", 0) == 3


@pytest.mark.parametrize(
    "n,target",
    [(0, 0), (2, 4), (3, -1)],
)
def test_invalid_problem_inputs_raise(n, target):
    with pytest.raises(ValueError):
        grover_oracle(n, target)


def test_negative_iteration_count_raises():
    with pytest.raises(ValueError):
        grover_circuit(3, 1, -1)
