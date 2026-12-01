"""Print the Kerr table of f2 from whatever spins are cached. Run: .venv/bin/python letters/code/f2_report.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f2_kerr_axis_front as f  # noqa: E402
from r22_hole_refined import ratios  # noqa: E402

for path in sorted(HERE.glob("f2_kerr_*.npz"), key=lambda p: float(p.stem.split("_")[-1])):
    a = float(path.stem.split("_")[-1])
    d = np.load(path)
    d = {k: d[k] for k in d.files}
    T = f.terms(a, d)
    N, alts = f.moments(T, "both"), [f.moments(T, "both", **kw) for kw in f.VARIANTS[1:]]
    Rk = ratios(N)
    spread = [max(abs(ratios(v)[i] - Rk[i]) for v in alts) for i in range(3)]
    co, cn = f.moments(T, 1), f.moments(T, -1)
    print(f"a = {a}: N = " + " ".join(f"{v:.6g}" for v in N[1:]) + " | R = " + " ".join(f"{v:.5f}" for v in Rk) + " | spread " + " ".join(f"{v:.0e}" for v in spread)
          + f" | with {co[1]:.4f} against {cn[1]:.4f} | 8 N_1 x 4 = {32 * N[1]:.2f}")
