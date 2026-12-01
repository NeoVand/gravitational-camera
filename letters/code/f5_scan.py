"""Check 5, the scan: the coefficient C(gamma) of M / b in the absorbed energy, from f5_flyby_direct at several b.

    Delta E = (law at order G^7) [1 + C (M/b) + (M/b)^2 (c2 + c2L ln(M/b)) + ...]     (probe limit, l = 2)

For each gamma the direct result is computed at four values of M / b and fitted; beside it stands what the
letter's estimate gives at that gamma, 2 pi <|w| b> for the flat-space tide (f5_flyby_direct.tail_only).
Run: .venv/bin/python letters/code/f5_scan.py [gammas...]
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f5_flyby_direct as F  # noqa: E402

XCS = (2.5e-4, 5e-4, 1e-3, 2e-3)        # gamma M / b


def _one(job):
    gamma, b, y = job[:3]
    l = job[3] if len(job) > 3 else 2
    orb = F.Orbit(gamma, b)
    w = gamma * y / b
    g = F.gamma_l(l, w)
    se = sum(abs(F.orbit_integral(orb, w, m, l=l)) ** 2 for m in range(-l, l + 1) if (l + m) % 2 == 0)
    so = sum(abs(F.orbit_integral(orb, w, m, l=l)) ** 2 for m in range(-l, l + 1) if (l + m) % 2 == 1)
    return g * se, g * so


def nodes(gamma, ny=48):
    v = math.sqrt(1 - 1 / gamma**2)
    xs, ws = [], []
    for lo, hi, n in ((0.0, 6.0 * v, ny), (6.0 * v, 20.0 * v, ny // 2)):
        xg, wg = np.polynomial.legendre.leggauss(n)
        xs.append(lo + 0.5 * (hi - lo) * (xg + 1))
        ws.append(0.5 * (hi - lo) * wg)
    return np.concatenate(xs), np.concatenate(ws)


def absorbed(pool, gamma, b, l=2):
    ys, wy = nodes(gamma)
    res = np.array(pool.map(_one, [(gamma, b, float(y), l) for y in ys], chunksize=2))
    pref = F.flux_prefactor(l) * gamma / b * b**7
    return pref * float(wy @ res[:, 0]), pref * float(wy @ res[:, 1])


def fit(eps, d):
    """d = C + eps (c2 + c2L ln eps): least squares on the given points; returns C from all four and from the three smallest."""
    out = []
    for sl in (slice(None), slice(0, 3)):
        e, y = eps[sl], d[sl]
        A = np.stack([np.ones_like(e), e, e * np.log(e)], axis=1)
        out.append(np.linalg.lstsq(A, y, rcond=None)[0][0])
    # and with no logarithm, on the two smallest: a straight line
    lin = d[0] - (d[1] - d[0]) / (eps[1] - eps[0]) * eps[0]
    return out[0], out[1], lin


if __name__ == "__main__":
    gammas = [float(a) for a in sys.argv[1:]] or [1.5, 2.0, 3.0, 5.0, 10.0, 20.0]
    print("gamma |  M/b: (even/electric - 1) b/M, (odd/magnetic - 1) b/M ...  |  C fitted (4 points; 3 points; line)  |  the estimate")
    with Pool(9) as pool:
        for gamma in gammas:
            le, lo = F.law(gamma)
            eps = np.array([xc / gamma for xc in XCS])
            de, do, dt = [], [], []
            for e in eps:
                ev, od = absorbed(pool, gamma, 1.0 / e)
                de.append((ev / le - 1) / e)
                do.append((od / lo - 1) / e)
                dt.append(((ev + od) / (le + lo) - 1) / e)
            de, do, dt = np.array(de), np.array(do), np.array(dt)
            ce, cm, _, _ = F.tail_only(gamma)
            fe, fo = fit(eps, de), fit(eps, do)
            print(f"gamma = {gamma}:")
            print("   electric: " + "  ".join(f"{v:.5f}" for v in de) + f"  |  C = {fe[0]:.4f}; {fe[1]:.4f}; {fe[2]:.4f}  |  {ce:.4f}   (C/gamma = {fe[0] / gamma:.4f} against {ce / gamma:.4f})", flush=True)
            print("   magnetic: " + "  ".join(f"{v:.5f}" for v in do) + f"  |  C = {fo[0]:.4f}; {fo[1]:.4f}; {fo[2]:.4f}  |  {cm:.4f}   (C/gamma = {fo[0] / gamma:.4f} against {cm / gamma:.4f})", flush=True)
            ft = fit(eps, dt)
            g2 = gamma * gamma
            poly = (g2 - 1) * (32768 / 105 * g2 * g2 - 32768 / 175 * g2 + 2048 / 175) / (le + lo)
            print("   total:    " + "  ".join(f"{v:.5f}" for v in dt) + f"  |  C = {ft[0]:.4f}; {ft[1]:.4f}; {ft[2]:.4f}  |  tail, closed form {poly:.4f}; leading in gamma {524288 / (11025 * math.pi) * gamma:.4f}", flush=True)
