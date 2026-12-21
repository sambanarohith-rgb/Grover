import numpy as np
import pytest

from src.generate_results import grover_probabilities


def test_two_qubit_one_iteration_probability_matches_theory():
    # For N=4 and one marked state, one Grover iteration finds it exactly.
    probabilities = grover_probabilities(2, 1, iterations=1)
    np.testing.assert_allclose(probabilities, [0.0, 1.0, 0.0, 0.0], atol=1e-10)


def test_probability_generator_rejects_out_of_range_target():
    with pytest.raises(ValueError):
        grover_probabilities(2, 4)
