"""run_grover.py - run Grover circuit using Qiskit Aer simulator and save counts to CSV."""
import argparse, csv
from qiskit import Aer, execute
from grover import grover_circuit

def run_and_save(n:int, target:int, iterations:int, shots:int, backend_name:str, out_csv:str):
    qc = grover_circuit(n, target, iterations=iterations)
    backend = Aer.get_backend(backend_name)
    job = execute(qc, backend=backend, shots=shots)
    result = job.result()
    counts = result.get_counts()
    # Save counts as CSV with state (int) and count
    with open(out_csv, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['state','count'])
        for k, v in counts.items():
            # counts keys are bitstrings with qubit-0 as leftmost; convert to integer assuming little-endian order used in this repo
            state_int = int(k[::-1], 2)
            writer.writerow([state_int, v])
    return counts

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=3)
    parser.add_argument('--target', type=int, default=5)
    parser.add_argument('--iterations', type=int, default=1)
    parser.add_argument('--shots', type=int, default=1024)
    parser.add_argument('--backend', type=str, default='aer_simulator')
    parser.add_argument('--out', type=str, default='results/grover_counts.csv')
    args = parser.parse_args()
    counts = run_and_save(args.n, args.target, args.iterations, args.shots, args.backend, args.out)
    print('Counts saved to', args.out)
    print(counts)
