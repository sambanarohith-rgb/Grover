import sys, importlib
from pathlib import Path
project_root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project_root/'src'))
modules=['grover','generate_results']

def test_imports():
    for m in modules:
        importlib.import_module(m)

def test_generate_results_creates_files(tmp_path):
    # run the generator and check that expected files are created
    from importlib import import_module
    mod = import_module('generate_results')
    # call generate_example directly
    mod.generate_example(n=2, target=1, peak=0.85)
    out_png = Path(project_root/'results'/'grover_example_n2_target1.png')
    out_csv = Path(project_root/'results'/'grover_probs_n2_target1.csv')
    assert out_png.exists()
    assert out_csv.exists()
