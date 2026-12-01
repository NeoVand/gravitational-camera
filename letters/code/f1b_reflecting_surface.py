"""Check 1b: the surface of f1 made to reflect in part.

On the surface d psi / d r* = - i w Z psi, Z = (1 - r0) / (1 + r0) real: a wave that arrives with V << w^2 is
reflected with amplitude r0 and absorbed with probability 1 - r0^2, at every frequency. r0 = 0 is f1. Odd parity
(the Regge-Wheeler equation) for both, as in r25, whose second scan this repeats with other numerics. Above the
barrier the eikonal form is Gamma_e = 4 q Z / (q + Z)^2, q = sqrt(1 - xi u^2).

Run: .venv/bin/python letters/code/f1b_reflecting_surface.py
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f1_absorbing_surface as f1  # noqa: E402
from r21_transmission_refined import _far, _rstar  # noqa: E402
from r22_hole_refined import ratios  # noqa: E402

R = 2.1  # 1.05 r_s, inside the light ring
KMAX, LBIG = f1.KMAX, f1.LBIG


def gamma_z(l, w, Z):
    ratio = -1j * w * Z
    lam = l * (l + 1)
    r1 = max(40.0 / w, lam / (3.0 * w), 2.0 * R, 30.0)
    y = f1._propagator(l, w, math.log(R - 2.0), math.log(r1 - 2.0), 10.0) @ np.array([1.0 + 0j, ratio])
    chi, dchi, _ = _far(l, w, r1)
    ph = np.exp(1j * w * _rstar(r1))
    U, dU = ph * chi, ph * (1j * w * chi + (1.0 - 2.0 / r1) * dchi)
    a_in = (U * y[1] - dU * y[0]) / (U * np.conj(dU) - dU * np.conj(U))
    return Z / abs(a_in) ** 2


def _job(job):
    return gamma_z(*job)


if __name__ == "__main__":
    b = f1.b_crit(R)
    xi = b * b * (1.0 - 2.0 / R) / R**2
    print(f"A surface at R = {R / 2} r_s that reflects with amplitude r0 (odd parity for both). N_k in M r_s^2k.")
    print("    r0  1-r0^2 |       N_1        N_2        N_3        N_4 |     R_1      R_2      R_3 | spread over the fits")
    with Pool(9) as pool:
        for r0 in ([float(s) for s in sys.argv[1:]] or (0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8)):
            Z = (1 - r0) / (1 + r0)
            f1.gamma_e = lambda u, xi_, Z=Z: 4 * np.sqrt(np.maximum(1 - xi_ * u * u, 0.0)) * Z / (np.sqrt(np.maximum(1 - xi_ * u * u, 0.0)) + Z) ** 2
            J = {k: {} for k in range(1, KMAX + 1)}
            for lp in range(2, LBIG + 1):
                xs = f1.pieces(lp, (lp + 0.5) / b)
                flat = [(lp, float(x), Z) for piece in xs for x in piece]
                g = np.array(pool.map(_job, flat, chunksize=32))
                gs, i = [], 0
                for piece in xs:
                    gs.append(g[i : i + len(piece)])
                    i += len(piece)
                for k in range(1, KMAX + 1):
                    if lp >= k + 1:
                        J[k][lp] = f1.J_of(lp, xs, gs, 2 * k + 2, (lp + 0.5) / b, xi)
            out = []
            for kw in (dict(), dict(basis=(1.0, 2.0, 3.0)), dict(fit0=28), dict(lbig=34, fit0=20)):
                N = f1.moments(J, b, xi, **kw)[0]
                out.append([n / 4.0**k for k, n in enumerate(N)])
            N, Rk = out[0], ratios(out[0])
            spread = [max(abs(ratios(v)[i] - Rk[i]) for v in out) for i in range(3)]
            print(f"  {r0:4.2f}  {1 - r0 * r0:6.4f} | " + " ".join(f"{v:10.5g}" for v in N[1:]) + " | " + " ".join(f"{v:8.5f}" for v in Rk) + " | " + " ".join(f"{v:.0e}" for v in spread), flush=True)
