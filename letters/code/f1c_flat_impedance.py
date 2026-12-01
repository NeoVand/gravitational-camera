"""Check 1c: a sphere of fixed impedance Z in flat space, d psi / dr = -i w Z psi on r = R.
Gamma_l(z) = 4 Z / |u' + i Z u|^2, u = z h_l^(1)(z), z = w R; Z = 1 is the black sphere of f1. Sums as in f1, to
l' = 120. Repeats the flat-space scan of r27 with f1's sums.
Run: .venv/bin/python letters/code/f1c_flat_impedance.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.special import spherical_jn, spherical_yn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f1_absorbing_surface as f1  # noqa: E402


def gamma_z(l, z, Z):
    j, y = spherical_jn(l, z), spherical_yn(l, z)
    dj, dy = spherical_jn(l, z, derivative=True), spherical_yn(l, z, derivative=True)
    h, dh = j + 1j * y, dj + 1j * dy
    return 4.0 * Z / np.abs(h + z * dh + 1j * Z * z * h) ** 2


if __name__ == "__main__":
    print("     Z  absorbed at normal incidence |    R_2     R_3     R_4 | other fits differ by | n_1")
    for Z in (0.01, 0.1, 0.25, 1.0, 4.0, 10.0, 100.0):
        f1.gamma_e = lambda u, xi, Z=Z: 4 * np.sqrt(np.maximum(1 - xi * u * u, 0)) * Z / (np.sqrt(np.maximum(1 - xi * u * u, 0)) + Z) ** 2
        J = {k: {} for k in range(1, 6)}
        for lp in range(2, 121):
            xs = f1.pieces(lp, lp + 0.5)
            gs = [gamma_z(lp, x, Z) for x in xs]
            for k in range(1, 6):
                if lp >= k + 1:
                    J[k][lp] = f1.J_of(lp, xs, gs, 2 * k + 2, lp + 0.5, 1.0)
        fits = [f1.moments(J, 1.0, 1.0, kmax=5, **kw)[0] for kw in (dict(lbig=120, fit0=60), dict(lbig=120, fit0=60, basis=(1.0, 2.0, 3.0)), dict(lbig=80, fit0=40))]
        r = lambda n, k: n[k] ** 2 / (n[k - 1] * n[k + 1])
        n = fits[0]
        print(f"{Z:6g}  {4 * Z / (1 + Z) ** 2:6.3f}                       | " + " ".join(f"{r(n, k):.5f}" for k in (2, 3, 4))
              + " | " + " ".join(f"{max(abs(r(f, k) - r(n, k)) for f in fits):.0e}" for k in (2, 3, 4)) + f" | {n[1]:.5f}")
