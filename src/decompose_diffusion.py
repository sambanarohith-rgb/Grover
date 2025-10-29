\
#!/usr/bin/env python3
\"\"\"decompose_diffusion.py

Build the Grover diffusion operator for n qubits and output a gate sequence that uses CCX/CX/single-qubit gates.
Also attempts to use Qiskit to decompose into CX+u3 basis when available.

Usage:
    python src/decompose_diffusion.py --n 5 --use-ancillas
\"\"\"
import argparse, os
ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, 'results')
os.makedirs(OUT, exist_ok=True)

def build_diffusion_sequence(n:int, use_ancillas:bool=True):
    seq = []
    # H^n
    for i in range(n): seq.append(('H', i))
    # X^n
    for i in range(n): seq.append(('X', i))
    # multi-controlled Z via CCX chain similar to oracle pattern
    if n==1:
        seq.append(('Z', 0))
    elif n==2:
        seq += [('H',1), ('CNOT',0,1), ('Z',1), ('CNOT',0,1), ('H',1)]
    elif n==3:
        seq += [('H',2), ('CCX',0,1,2), ('H',2)]
    else:
        # indicate a chain; actual CCX chain will be applied when using Qiskit
        seq.append(('MCT_CHAIN_START',))
        seq.append(('MCT_CHAIN_END',))
    # undo X^n and H^n
    for i in range(n): seq.append(('X', i))
    for i in range(n): seq.append(('H', i))
    return seq

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=4)
    parser.add_argument('--use-ancillas', action='store_true', default=False)
    args = parser.parse_args()

    seq = build_diffusion_sequence(args.n, use_ancillas=args.use_ancillas)
    with open(os.path.join(OUT, f'diffusion_sequence_n{args.n}.txt'), 'w') as f:
        for op in seq:
            f.write(str(op) + '\\n')
    print('Wrote diffusion sequence to results/diffusion_sequence_n{}.txt'.format(args.n))

    try:
        from qiskit import QuantumCircuit
        qc = QuantumCircuit(args.n, args.n)
        for i in range(args.n): qc.h(i)
        for i in range(args.n): qc.x(i)
        if args.use_ancillas and args.n>3:
            anc = list(range(args.n, args.n + (args.n-3)))
            qc.mcx(list(range(args.n-1)), args.n-1, ancilla_qubits=anc, mode='v-chain')
        else:
            qc.mcx(list(range(args.n-1)), args.n-1)
        for i in range(args.n): qc.x(i)
        for i in range(args.n): qc.h(i)
        with open(os.path.join(OUT, f'diffusion_circuit_n{args.n}.qasm'), 'w') as f:
            f.write(qc.qasm())
        with open(os.path.join(OUT, f'diffusion_decomposed_n{args.n}.txt'), 'w') as f:
            f.write(qc.decompose().draw(output='text'))
        print('Qiskit decomposition saved to results/ (if Qiskit installed)')
    except Exception as e:
        print('Qiskit not available or failed to decompose; skip transpile step. Error:', e)

if __name__ == '__main__':
    main()
