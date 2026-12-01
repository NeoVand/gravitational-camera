"""Round eight: the hole's moments under null fronts again, with the sharper Gamma of r21 and the tail of r20.

Differences from r16: Gamma from series at both ends (r21), stable to 1e-8; grids twice as fine across the rise
(step 0.01) and reaching x = (l'+1/2) / (400 sqrt 27) for l' <= 6; direct integration to l' = 50; the rest from the
fitted large-l' series of the integral, with no barrier model (r20, part C). The grids are kept in
r22_gamma_grids.npz for r23.
Run: .venv/bin/python letters/code/r22_hole_refined.py
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import simpson

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
from gravcam.holeresponse import page_coefficient  # noqa: E402
from r21_transmission_refined import transmission2  # noqa: E402

BETA = 3.0 * math.sqrt(3.0)
LBIG = 50
CACHE = HERE / "r22_gamma_grids.npz"


def gam(job):
    lp, x = job
    return transmission2(lp, float(x), rho=1e-5, reach=80.0, far=160.0)[0]


def xgrid(lp):
    L = lp + 0.5
    if lp <= 6:
        return np.geomspace(L / BETA / 400.0, 2.5 * L / BETA, 481)
    return np.arange((L - 4.5) / BETA, (L + 4.5) / BETA + 0.005, 0.01)


def J(xs, g, lp, power, thin=1):
    xs, g = xs[::thin], g[::thin]
    high = xs[-1] ** (1 - power) / (power - 1)
    if lp <= 6:
        n = 2 * lp + 3 - power  # below the grid: Page's law with the tail factor 1 + 2 pi x
        low = page_coefficient(lp) * (xs[0] ** n / n + 2 * math.pi * xs[0] ** (n + 1) / (n + 1))
        return low + simpson(g * xs ** (1 - power), x=np.log(xs)) + high
    return simpson(g * xs ** (-power), x=xs) + high


def poly_weight(k, lp):
    lp = np.asarray(lp, dtype=float)
    w = 2 * lp + 1
    for j in range(2, k + 1):
        w = w * (lp * (lp + 1) - j * (j + 1))
    return w


def moments(grids, kmax, fit0=34, degree=3, thin=1, lbig=LBIG):
    out, first = [1.0], [1.0]
    for k in range(1, kmax + 1):
        power = 2 * k + 2
        ls = np.arange(k + 1, lbig + 1)
        Jk = np.array([J(*grids[lp], lp, power, thin) for lp in ls])
        T = float(np.sum(poly_weight(k, ls) * Jk))
        lead = 27.0 ** (k + 0.5) / (2 * k + 1)
        sel = ls >= fit0
        Lf = ls[sel] + 0.5
        c = np.polyfit(1 / Lf**2, Jk[sel] * Lf ** (2 * k + 1) / lead, degree)
        lt = np.arange(lbig + 1, 400001)
        Lt = lt + 0.5
        terms = poly_weight(k, lt) * lead * Lt ** (-2.0 * k - 1) * np.polyval(c, 1 / Lt**2)
        T += float(np.sum(terms)) + float(terms[-1]) * (Lt[-1] + 0.5)
        out.append(k * k / (2 * math.pi * 4.0**k) * T)
        first.append(float(np.sum(terms)) / T)
    return out, first


def ratios(N):
    return [N[k] ** 2 / (N[k - 1] * N[k + 1]) for k in range(1, len(N) - 1)]


def load():
    data = np.load(CACHE)
    return {int(key[1:]): (data[key], data["g" + key[1:]]) for key in data.files if key.startswith("x")}


if __name__ == "__main__":
    if not CACHE.exists():
        todo = [(lp, x) for lp in range(2, LBIG + 1) for x in xgrid(lp)]
        with Pool(9) as pool:
            res = pool.map(gam, todo, chunksize=20)
        out, i = {}, 0
        for lp in range(2, LBIG + 1):
            xs = xgrid(lp)
            out[f"x{lp}"], out[f"g{lp}"] = xs, np.array(res[i: i + len(xs)])
            i += len(xs)
        np.savez(CACHE, **out)
    grids = load()
    KMAX = 9
    base, tail = moments(grids, KMAX + 1)
    print("N_k / (M c^2 r_s^2k), k = 1.." + str(KMAX + 1) + ":")
    print("   " + "  ".join(f"{v:.8g}" for v in base[1:]))
    print("   share of the sum beyond l' = 50: " + "  ".join(f"{v:.3f}" for v in tail[1:]))
    print("transverse ratios N_k^2 / (N_k-1 N_k+1), k = 1.." + str(KMAX) + ":")
    print("   " + "  ".join(f"{v:.6f}" for v in ratios(base)))
    rad = [base[k] * math.prod(range(1, 2 * k + 2, 2)) / math.prod(range(2, 2 * k + 1, 2)) for k in range(KMAX + 2)]
    print("radial ratios <r^2k>^2 / (<r^2k-2> <r^2k+2>):")
    print("   " + "  ".join(f"{v:.6f}" for v in ratios(rad)))
    print("variants (N_1..N_6 relative to the base, then the change of the ratios R_1..R_5):")
    for name, kw in (("tail fitted from l' = 40, degree 2", dict(fit0=40, degree=2)), ("tail fitted from l' = 28, degree 4", dict(fit0=28, degree=4)),
                     ("direct sum cut at l' = 40, fit from 26", dict(lbig=40, fit0=26)), ("every second grid point", dict(thin=2))):
        N, _ = moments(grids, 7, **kw)
        print(f"   {name}: " + "  ".join(f"{a / b - 1:+.1e}" for a, b in zip(N[1:7], base[1:7])) + "  |  " + "  ".join(f"{a - b:+.1e}" for a, b in zip(ratios(N)[:5], ratios(base)[:5])))
