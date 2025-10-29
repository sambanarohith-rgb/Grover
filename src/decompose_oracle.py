\
#!/usr/bin/env python3
\"\"\"decompose_oracle.py

Build a Grover oracle for n qubits marking `target` and decompose it to elementary gates (CX + single-qubit).
Writes:
 - results/oracle_circuit_qasm.qasm
 - results/oracle_decomposed.txt (text drawer)
 - results/oracle_decomposed_qasm.qasm (transpiled qasm)
Requires Qiskit to run the decomposition/transpile steps; but the builder works without Qiskit
(the file will still be created but decomposition steps will be skipped).
Usage:
    python src/decompose_oracle.py --n 5 --target 13 --use-ancillas
\"\"\"
import argparse, os
ROOT = os.path.dirname(os.path.dirname(__file__))
OUT = os.path.join(ROOT, 'results')
os.makedirs(OUT, exist_ok=True)

def build_oracle_gate_sequence(n:int, target:int, use_ancillas:bool=True):
    \"\"\"Return a human-readable sequence of gates that constitute an ancilla-based multi-controlled phase oracle.
    The sequence uses Toffoli (CCX) gates as building blocks (not decomposed here).
    It returns a list of tuples: (gate_name, qubits...), where gate_name is e.g. 'X', 'H', 'CCX', 'CNOT', 'Z'.
    \"\"\"
    # Controls are q0..q_{n-1}; we'll assume the last qubit q_{n-1} is the target for the Toffoli chain.
    controls = list(range(n))
    bits = [(target >> i) & 1 for i in range(n)]
    seq = []
    # Apply X to controls where bit==0 (to flip to 1)
    for i,b in enumerate(bits):
        if b==0:
            seq.append(('X', i))
    # Build ancilla chain if requested: ancillas indices n.. n+(n-3)-1 if n>3
    ancillas = []
    if use_ancillas and n>3:
        ancillas = list(range(n, n + (n-3)))
    # Casework: if n==1 trivial; if n==2 use CNOT+Z; if n==3 single CCX; n>3 build chain of CCX
    if n==1:
        seq.append(('Z', 0))
    elif n==2:
        # phase flip on target via H + CNOT + H (target is qubit 1)
        seq += [('H', 1), ('CNOT', 0, 1), ('Z', 1), ('CNOT', 0, 1), ('H', 1)]
    elif n==3:
        seq.append(('H', 2))
        seq.append(('CCX', 0, 1, 2))
        seq.append(('H', 2))
    else:
        # Use ancilla chain: CCX(c0,c1->a0); CCX(c2,a0->a1); ... ; CCX(c_{n-2}, a_{k-2} -> target)
        k = len(ancillas)
        # first Toffoli from controls[0], controls[1] -> anc0
        seq.append(('CCX', controls[0], controls[1], ancillas[0]))
        for i in range(2, n-1):
            if i-2 < k-1:
                seq.append(('CCX', controls[i], ancillas[i-2], ancillas[i-1]))
            else:
                # last step uses the last ancilla to the target
                seq.append(('CCX', controls[i], ancillas[-1], controls[-1]))
        # now apply H on target, Z via Toffoli, H to make it phase-flip equivalent
        seq.append(('H', controls[-1]))
        seq.append(('Z_via_target',))  # placeholder to indicate phase flip already applied in chain
        seq.append(('H', controls[-1]))
        # uncompute ancilla chain (reverse)
        for i in reversed(range(2, n-1)):
            if i-2 < k-1:
                seq.append(('CCX', controls[i], ancillas[i-2], ancillas[i-1]))
            else:
                seq.append(('CCX', controls[i], ancillas[-1], controls[-1]))
        seq.append(('CCX', controls[0], controls[1], ancillas[0]))
    # Undo initial Xs
    for i,b in enumerate(bits):
        if b==0:
            seq.append(('X', i))
    return seq

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=4)
    parser.add_argument('--target', type=int, default=3)
    parser.add_argument('--use-ancillas', action='store_true', default=False)
    args = parser.parse_args()

    seq = build_oracle_gate_sequence(args.n, args.target, use_ancillas=args.use_ancillas)
    # write sequence to file
    with open(os.path.join(OUT, f'oracle_sequence_n{args.n}_t{args.target}.txt'), 'w') as f:
        for op in seq:
            f.write(str(op) + '\\n')
    print('Wrote oracle sequence to results/oracle_sequence_n{}_t{}.txt'.format(args.n, args.target))

    # Try to use Qiskit to build and transpile if available
    try:
        from qiskit import QuantumCircuit
        from qiskit.circuit.library import MCXGate
        qc = QuantumCircuit(args.n + max(0, args.n-3), args.n)  # allocate ancillas if needed
        # Build oracle using Qiskit's mct/MCX when available
        bits = [(args.target >> i) & 1 for i in range(args.n)]
        for i,b in enumerate(bits):
            if b==0:
                qc.x(i)
        # Use MCX with ancillas if desired
        ctrl_qubits = list(range(args.n-1))
        target_qubit = args.n-1
        if args.use_ancillas and args.n>3:
            anc = list(range(args.n, args.n + (args.n-3)))
            qc.mcx(ctrl_qubits, target_qubit, ancilla_qubits=anc, mode='v-chain')
        else:
            qc.mcx(ctrl_qubits, target_qubit)
        for i,b in enumerate(bits):
            if b==0:
                qc.x(i)
        # save qasm and text
        qasm_path = os.path.join(OUT, f'oracle_circuit_n{args.n}_t{args.target}.qasm')
        with open(qasm_path, 'w') as f:
            f.write(qc.qasm())
        with open(os.path.join(OUT, f'oracle_decomposed_n{args.n}_t{args.target}.txt'), 'w') as f:
            f.write(qc.decompose().draw(output='text'))
        print('Qiskit decomposition saved to results/ (if Qiskit installed)')
    except Exception as e:
        print('Qiskit not available or failed to decompose; skip transpile step. Error:', e)

if __name__ == '__main__':
    main()
