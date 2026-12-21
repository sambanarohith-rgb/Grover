"""Run Grover search on a Qiskit Aer simulator and save counts as CSV."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from qiskit import transpile
from qiskit_aer import AerSimulator

try:  # Support both package and direct-script execution.
    from .grover import grover_circuit, optimal_iterations
except ImportError:  # pragma: no cover - exercised by direct CLI invocation
    from grover import grover_circuit, optimal_iterations


def run_and_save(
    n: int,
    target: int,
    iterations: int | None = None,
    shots: int = 1024,
    backend_name: str = "aer_simulator",
    out_csv: str = "results/grover_counts.csv",
) -> dict[str, int]:
    """Execute the circuit and write integer basis states plus shot counts."""
    if not isinstance(shots, int) or isinstance(shots, bool) or shots <= 0:
        raise ValueError("shots must be a positive integer")
    if iterations is None:
        iterations = optimal_iterations(n)

    circuit = grover_circuit(n, target, iterations)
    if backend_name != "aer_simulator":
        raise ValueError("Only the Aer 'aer_simulator' backend is supported by this runner")
    backend = AerSimulator()
    compiled = transpile(circuit, backend)
    result = backend.run(compiled, shots=shots).result()
    counts = result.get_counts()

    output = Path(out_csv)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["state", "bitstring", "count"])
        for bitstring, count in sorted(counts.items()):
            normalized = bitstring.replace(" ", "")
            # Qiskit displays classical bit c[n-1] on the left and c[0] on
            # the right. Since qubit i was measured into c[i], this is the
            # ordinary binary representation of the integer basis state.
            writer.writerow([int(normalized, 2), normalized, count])
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=3)
    parser.add_argument("--target", type=int, default=5)
    parser.add_argument("--iterations", type=int, default=None)
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--backend", default="aer_simulator")
    parser.add_argument("--out", default="results/grover_counts.csv")
    args = parser.parse_args()
    counts = run_and_save(args.n, args.target, args.iterations, args.shots, args.backend, args.out)
    print(f"Counts saved to {args.out}")
    print(counts)
