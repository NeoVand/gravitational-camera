"""Check 5, toward x_c = 1: the quadrupole's direct absorbed energy against Eq. (17) at larger gamma, and the
convergence of the frequency quadrature. Run: .venv/bin/python letters/code/f5_strong.py
"""
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f5_flyby_direct as F  # noqa: E402
import f5_scan as S  # noqa: E402
import f5_curve as C  # noqa: E402


def absorbed(pool, gamma, b, ny):
    ys, wy = S.nodes(gamma, ny)
    res = np.array(pool.map(S._one, [(gamma, b, float(y), 2) for y in ys], chunksize=2))
    pref = F.flux_prefactor(2) * gamma / b * b**7
    return pref * float(wy @ (res[:, 0] + res[:, 1]))


if __name__ == "__main__":
    print("l = 2 alone:  x_c  gamma  ny   direct / law   model   direct / model - 1   seconds")
    with Pool(9) as pool:
        for xc, gamma, ny in ((1.0, 80.0, 72), (0.5, 40.0, 48), (0.5, 80.0, 48), (0.5, 160.0, 48), (1.0, 160.0, 48), (0.2, 160.0, 48)):
            t0 = time.time()
            mod = C.model_l(xc, 2)
            le, lo = F.law(gamma)
            r = absorbed(pool, gamma, gamma / xc, ny) / (le + lo)
            print(f"{xc:5.2f} {gamma:5.0f} {ny:3d}   {r:.6f}   {mod:.6f}   {r / mod - 1:+.2e}   {time.time() - t0:.0f}", flush=True)
