"""Check 5, points for Fig. 2: the direct absorbed energy at gamma = 80, all multipoles to LMAX(x_c), against Eq. (17).
Run: .venv/bin/python letters/code/f5_points.py
"""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f5_flyby_direct as F  # noqa: E402
import f5_scan as S  # noqa: E402
import f5_curve as C  # noqa: E402

if __name__ == "__main__":
    gamma = 80.0
    print("gamma = 80:  x_c  lmax | direct / law, by l | sum | model, by l' | sum | direct / model - 1")
    with Pool(9) as pool:
        for xc, lmax in ((0.02, 4), (0.05, 4), (0.5, 8)):
            le, lo = F.law(gamma)
            parts, mods = [], []
            for l in range(2, lmax + 1):
                ev, od = S.absorbed(pool, gamma, gamma / xc, l=l)
                parts.append((ev + od) / (le + lo))
                mods.append(C.model_l(xc, l))
            print(f"{xc:5.2f} {lmax:2d} | " + " ".join(f"{v:.5f}" for v in parts) + f" | {sum(parts):.5f} | "
                  + " ".join(f"{v:.5f}" for v in mods) + f" | {sum(mods):.5f} | {sum(parts) / sum(mods) - 1:+.2e}", flush=True)
