"""Generate theoretical ideal Grover probability distributions for documentation.

These are analytical probabilities, not simulator measurements. Use
src/run_grover.py for sampled Qiskit Aer counts.
"""
from __future__ import annotations

import argparse
import csv
import math
import os

import matplotlib.pyplot as plt
import numpy as np

try:
    from .grover import optimal_iterations
except ImportError:  # pragma: no cover
    from grover import optimal_iterations


ROOT = os.path.dirname(os.path.dirname(__file__))
RESULTS = os.path.join(ROOT, "results")


def grover_probabilities(n: int, target: int, iterations: int | None = None) -> np.ndarray:
    """Return exact ideal probabilities for one marked state after r iterations."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer")
    if not isinstance(target, int) or isinstance(target, bool) or not 0 <= target < 2**n:
        raise ValueError("target must be an integer in [0, 2**n - 1]")
    if iterations is None:
        iterations = optimal_iterations(n)
    if not isinstance(iterations, int) or isinstance(iterations, bool) or iterations < 0:
        raise ValueError("iterations must be a non-negative integer")

    theta = math.asin(1 / math.sqrt(2**n))
    marked_probability = math.sin((2 * iterations + 1) * theta) ** 2
    probabilities = np.full(2**n, (1.0 - marked_probability) / (2**n - 1))
    probabilities[target] = marked_probability
    return probabilities


def generate_example(n: int = 3, target: int = 5, iterations: int | None = None) -> tuple[str, str]:
    """Write an analytical probability CSV and bar chart; return their paths."""
    probabilities = grover_probabilities(n, target, iterations)
    os.makedirs(RESULTS, exist_ok=True)
    csv_path = os.path.join(RESULTS, f"grover_probs_n{n}_target{target}.csv")
    png_path = os.path.join(RESULTS, f"grover_example_n{n}_target{target}.png")
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["state", "probability"])
        for state, probability in enumerate(probabilities):
            writer.writerow([state, f"{probability:.10f}"])
    plt.figure(figsize=(7, 3.5))
    plt.bar(range(2**n), probabilities)
    plt.xlabel("Computational basis state")
    plt.ylabel("Ideal probability")
    plt.title(f"Grover search (n={n}, target={target})")
    plt.tight_layout()
    plt.savefig(png_path, dpi=160)
    plt.close()
    print(f"Generated {png_path} and {csv_path}")
    return png_path, csv_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=3)
    parser.add_argument("--target", type=int, default=5)
    parser.add_argument("--iterations", type=int, default=None)
    args = parser.parse_args()
    generate_example(args.n, args.target, args.iterations)
