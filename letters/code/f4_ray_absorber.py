"""Check 4: the absorber of ray optics, in closed form.

A body that absorbs the fraction alpha of every spherical wave with l' + 1/2 < w b / c and nothing else
(Gamma_l' = alpha Theta(w b / c - l' - 1/2)) has, by the letter's Eq. (11),

    N_k = alpha (c^4 b^(2k+1) / G) nu_k,
    nu_k = k^2 / (pi (2k+1)) Sum_{L = k+3/2, k+5/2, ...} L^-2 Prod_{j=2..k} [1 - (j+1/2)^2 / L^2],

a finite combination of Hurwitz zeta values zeta(2m, k + 3/2); nu_1 = (pi^2/2 - 40/9) / (3 pi). The ratios
R_k = nu_k^2 / (nu_k-1 nu_k+1), k >= 2, do not contain alpha.
Run: .venv/bin/python letters/code/f4_ray_absorber.py
"""
import math

import numpy as np
from numpy.polynomial import polynomial as P
from scipy.special import zeta


def nu(k):
    # Prod_{j=2..k} (1 - c_j t), t = 1/L^2, as a polynomial in t; then Sum L^-2 t^m = zeta(2m+2, k+3/2)
    poly = np.array([1.0])
    for j in range(2, k + 1):
        poly = P.polymul(poly, np.array([1.0, -(j + 0.5) ** 2]))
    s = sum(c * zeta(2 * m + 2, k + 1.5) for m, c in enumerate(poly))
    return k * k / (math.pi * (2 * k + 1)) * s


def nu_direct(k, lmax=2_000_000):
    L = np.arange(k + 1, lmax + 1) + 0.5
    term = L**-2.0
    for j in range(2, k + 1):
        term = term * (1 - (j + 0.5) ** 2 / L**2)
    return k * k / (math.pi * (2 * k + 1)) * (float(np.sum(term)) + 1.0 / (lmax + 1.0))


if __name__ == "__main__":
    n = [None] + [nu(k) for k in range(1, 14)]
    print("nu_1 = (pi^2/2 - 40/9) / (3 pi) =", (math.pi**2 / 2 - 40 / 9) / (3 * math.pi))
    print("nu_k, k = 1..8:      " + "  ".join(f"{v:.6f}" for v in n[1:9]))
    print("the same, summed:    " + "  ".join(f"{nu_direct(k):.6f}" for k in range(1, 9)))
    R = {k: n[k] ** 2 / (n[k - 1] * n[k + 1]) for k in range(2, 13)}
    print("R_k, k = 2..12:      " + "  ".join(f"{R[k]:.5f}" for k in range(2, 13)))
    print("a thin shell's:      " + "  ".join(f"{2 * k * (2 * k + 3) / ((2 * k + 1) * (2 * k + 2)):.5f}" for k in range(2, 13)))
