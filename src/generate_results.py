"""generate_results.py - produce deterministic, idealized Grover output images and CSVs for documentation.
"""
import numpy as np, matplotlib.pyplot as plt, csv, os
ROOT = os.path.dirname(__file__)
results = os.path.join(os.path.dirname(ROOT), 'results')
os.makedirs(results, exist_ok=True)

def generate_example(n=3, target=5, peak=0.9):
    states = 2**n
    # Idealized: target has probability 'peak', others uniform for remaining mass
    probs = np.ones(states) * ((1.0 - peak) / (states - 1))
    probs[target] = peak
    # Save CSV
    csv_path = os.path.join(results, f'grover_probs_n{n}_target{target}.csv')
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f); writer.writerow(['state','probability'])
        for i,p in enumerate(probs): writer.writerow([i, f'{p:.6f}'])
    # Plot
    png_path = os.path.join(results, f'grover_example_n{n}_target{target}.png')
    plt.figure(figsize=(6,3)); plt.bar(range(states), probs); plt.title(f'Grover example (n={n}, target={target})'); plt.tight_layout(); plt.savefig(png_path, dpi=150); plt.close()
    print('Generated', png_path, csv_path)

if __name__ == '__main__':
    # generate examples for n=2..4
    for n in [2,3,4]:
        generate_example(n=n, target=(2**(n-1)+1) if n>1 else 1)
