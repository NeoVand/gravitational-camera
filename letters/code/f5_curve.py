"""Check 5, the curve: the direct absorbed energy (probe limit) against the letter's Eq. (17) at finite x_c.

Part 1, l = 2 alone. The letter's model, restricted to l' = 2:
    Delta E / (leading law) = Int Gamma_2(x_c y) y^6 K_2(y)^2 / [(256/225)(x_c y)^6] dy / Int y^6 K_2^2 dy,
with the true Gamma_2. The direct result is divided by the law at its own gamma. If the model is exact at leading
order in 1/gamma, the two agree as gamma grows at fixed x_c.
Part 2, all multipoles to l = LMAX, about the peak of the curve, against the letter's N_1(gamma) (r23).
Run: .venv/bin/python letters/code/f5_curve.py [1|2]
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import kv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f5_flyby_direct as F  # noqa: E402
import f5_scan as S  # noqa: E402


def model_l(xc, l, n=200):
    """Sum-rule model, one l': (2l'+1) Int Gamma_l'(x_c y) K_2(y)^2 dy over the same for the low-frequency law of l' = 2."""
    xg, wg = np.polynomial.legendre.leggauss(n)
    tot = norm = 0.0
    for lo, hi in ((0.0, 6.0), (6.0, 20.0)):
        y = lo + 0.5 * (hi - lo) * (xg + 1)
        wt = 0.5 * (hi - lo) * wg
        k = kv(2, y) ** 2
        g = np.array([F.gamma_l(l, float(xc * yy)) for yy in y])
        tot += float(wt @ (k * g)) * (2 * l + 1)
        norm += float(wt @ (k * 256 / 225 * (xc * y) ** 6)) * 5
    return tot / norm


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "1"
    with Pool(9) as pool:
        if which == "1":
            print("l = 2 alone:  x_c    gamma   direct / law(gamma)   model (l' = 2)   direct / model - 1")
            for xc in (0.005, 0.02, 0.05, 0.2, 1.0):
                mod = model_l(xc, 2)
                for gamma in (10.0, 20.0, 40.0, 80.0):
                    ev, od = S.absorbed(pool, gamma, gamma / xc)
                    le, lo = F.law(gamma)
                    r = (ev + od) / (le + lo)
                    print(f"{xc:6.3f} {gamma:6.0f}   {r:.6f}   {mod:.6f}   {r / mod - 1:+.2e}", flush=True)
        else:
            LMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 6
            print(f"all multipoles to l = {LMAX}:  x_c  gamma  b/M | direct / law, by l | sum | model, by l' | sum | direct / model - 1")
            for xc, gammas in ((0.1, (40.0, 80.0)), (0.16, (40.0, 80.0)), (0.3, (80.0,))):
                mods = [model_l(xc, l) for l in range(2, LMAX + 1)]
                for gamma in gammas:
                    le, lo = F.law(gamma)
                    parts = []
                    for l in range(2, LMAX + 1):
                        ev, od = S.absorbed(pool, gamma, gamma / xc, l=l)
                        parts.append((ev + od) / (le + lo))
                    print(f"{xc:5.2f} {gamma:4.0f} {gamma / xc:7.1f} | " + " ".join(f"{v:.4f}" for v in parts) + f" | {sum(parts):.4f} | "
                          + " ".join(f"{v:.4f}" for v in mods) + f" | {sum(mods):.4f} | {sum(parts) / sum(mods) - 1:+.2e}", flush=True)
