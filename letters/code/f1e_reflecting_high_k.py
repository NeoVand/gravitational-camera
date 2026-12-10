"""Check 1e: the reflecting surfaces of f1b at higher degree.

f1b gives R_1..R_3 for a surface at R = 1.05 r_s that reflects with amplitude r0 (odd parity). The surface with
r0 = +0.80 has all three below one although it absorbs 36 per cent at every frequency. Does it break the ordering
at higher k, as the absorber of ray optics does up to k = 8? Here the same sums are carried to N_7 (R_1..R_6),
directly to l' = 60, with the rest fitted as in f1.

Control: r0 = 0 must return f1b's R_1..R_3 (0.39702, 1.07835, 1.01765).

Run: .venv/bin/python letters/code/f1e_reflecting_high_k.py [r0 ...]
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f1_absorbing_surface as f1  # noqa: E402
import f1b_reflecting_surface as f1b  # noqa: E402
from r22_hole_refined import ratios  # noqa: E402

R = f1b.R
KMAX, LBIG = 7, 60


if __name__ == "__main__":
    b = f1.b_crit(R)
    xi = b * b * (1.0 - 2.0 / R) / R**2
    print(f"A surface at R = {R / 2} r_s that reflects with amplitude r0 (odd parity). N_k in M r_s^2k; sums to l' = {LBIG}.")
    print("    r0 |  N_1 .. N_7  |  R_1 .. R_6  |  spread of R_1 .. R_6 over the fits  |  fitted share of N_1, N_7")
    with Pool(9) as pool:
        for r0 in ([float(s) for s in sys.argv[1:]] or (0.0, 0.8, 0.6, -0.55)):
            Z = (1 - r0) / (1 + r0)
            f1.gamma_e = lambda u, xi_, Z=Z: 4 * np.sqrt(np.maximum(1 - xi_ * u * u, 0.0)) * Z / (np.sqrt(np.maximum(1 - xi_ * u * u, 0.0)) + Z) ** 2
            J = {k: {} for k in range(1, KMAX + 1)}
            for lp in range(2, LBIG + 1):
                xs = f1.pieces(lp, (lp + 0.5) / b)
                flat = [(lp, float(x), Z) for piece in xs for x in piece]
                g = np.array(pool.map(f1b._job, flat, chunksize=32))
                gs, i = [], 0
                for piece in xs:
                    gs.append(g[i : i + len(piece)])
                    i += len(piece)
                for k in range(1, KMAX + 1):
                    if lp >= k + 1:
                        J[k][lp] = f1.J_of(lp, xs, gs, 2 * k + 2, (lp + 0.5) / b, xi)
            out, shares = [], None
            for kw in (dict(fit0=30), dict(fit0=30, basis=(1.0, 2.0, 3.0)), dict(fit0=40), dict(lbig=50, fit0=30), dict(lbig=40, fit0=22)):
                N, sh = f1.moments(J, b, xi, kmax=KMAX, **{**dict(lbig=LBIG), **kw})
                out.append([n / 4.0**k for k, n in enumerate(N)])
                shares = shares or sh
            N, Rk = out[0], ratios(out[0])
            spread = [max(abs(ratios(v)[i] - Rk[i]) for v in out) for i in range(KMAX - 1)]
            print(f"  {r0:5.2f} | " + " ".join(f"{v:.5g}" for v in N[1:]) + " | " + " ".join(f"{v:.5f}" for v in Rk)
                  + " | " + " ".join(f"{v:.0e}" for v in spread) + f" | {shares[1]:.3f} {shares[-1]:.3f}", flush=True)
