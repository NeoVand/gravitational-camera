"""The two periods of a reading: the pixel's four invariants as two complex times.

The principal null directions are the zeros on the sky of the quartic m(z)^T W m(z), m(z) = (1 - z^2, i(1 + z^2), -2z).
A sphere branched at four points is a torus, the curve y^2 = -m(z)^T W m(z), and the integrals of dz / y around it have
the dimension of a time, W being an inverse square time. An observer's change of velocity or orientation acts on z as a
Moebius map, under which dz / y does not change, so the lattice of these integrals is the same for every observer at
the event. It is the lattice of the cubic y^2 = 4 (x - w_1)(x - w_2)(x - w_3), w_a the eigenvalues of W: two complex
numbers in place of the two of I = tr W^2 and J = tr W^3.

One round mass, w = GM / r^3 twice and -2w once: the quartic is -12 w z^2, one period is 2 pi / sqrt(12 w) = T / (2
sqrt 3) in modulus, T = 2 pi sqrt(r^3 / GM) the period of a circular orbit there, and the other is infinite. In
Schwarzschild's field both statements hold at every areal radius r, for a pixel at rest or falling along the radius,
and one that fell from rest far away meets the singularity after (sqrt 2 / 3) sqrt(r^3 / GM). A plane wave, W^2 = 0, has
no finite period. When the two like eigenvalues are parted to w (1 + e) and w (1 - e) the long period closes at
ln(24 / e) / pi times the short one.

Kasner's field, t^2 E_a = p_a (1 - p_a) in the orthonormal frame at rest, has with p = (-u, 1 + u, u (1 + u)) / s, s = 1
+ u + u^2, the eigenvalues u (1 + u) / s^2 times (-(1 + u), u, 1) (the ratio is Bini, Cherubini and Jantzen's): the
periods are in proportion to the time t left, and their ratio depends on u alone.

Tested in tests/test_periods.py.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.special import elliprf

from .constants import G


def sky_quartic(W: np.ndarray) -> np.ndarray:
    """The coefficients of m(z)^T W m(z), highest power first."""
    m = (np.array([-1, 0, 1], complex), np.array([1j, 0, 1j]), np.array([0, -2, 0], complex))
    return sum(W[i, j] * np.convolve(m[i], m[j]) for i in range(3) for j in range(3))


def boosted(W: np.ndarray, axis, rapidity: float, turn=(0.0, 0.0, 0.0)) -> np.ndarray:
    """The reading of a pixel turned by the rotation vector `turn` and then moving with this rapidity along `axis`."""
    from scipy.linalg import expm
    L = np.zeros((3, 3, 3))
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        L[i, j, k], L[i, k, j] = -1.0, 1.0
    M = expm(-1j * rapidity * np.einsum("i,ijk", np.asarray(axis, float), L)) @ expm(
        np.einsum("i,ijk", np.asarray(turn, float), L))
    return M @ W @ M.T


def period_between(W: np.ndarray, i: int, j: int, n: int = 20001) -> complex:
    """Twice the integral of dz / sqrt(-m^T W m) between the principal null directions i and j, the branch of the root
    followed along the straight path between them."""
    q = -sky_quartic(W)
    r = np.roots(q)
    a, b = r[i], r[j]
    c, d = (r[k] for k in range(4) if k not in (i, j))
    t = (np.arange(n) + 0.5) * np.pi / n
    z = (a + b) / 2 - (b - a) / 2 * np.cos(t)
    g = -q[0] * (z - c) * (z - d)
    return complex(2 * np.pi / n * np.sum(np.exp(-0.5j * np.unwrap(np.angle(g))) / np.sqrt(abs(g))))


def periods(W: np.ndarray) -> tuple[complex, complex]:
    """Two periods that generate the lattice, from the eigenvalues of W alone (Carlson's integral)."""
    w = np.linalg.eigvals(W)
    return 2 * complex(elliprf(0, w[0] - w[1], w[0] - w[2])), 2 * complex(elliprf(0, w[1] - w[0], w[1] - w[2]))


def in_lattice(p: complex, basis: tuple[complex, complex]) -> np.ndarray:
    """The two real coefficients of p in this basis; integers when p is a period."""
    a, b = basis
    return np.linalg.solve(np.array([[a.real, b.real], [a.imag, b.imag]]), [p.real, p.imag])


def short_period(M: float, r: float) -> float:
    """2 pi / sqrt(12 GM / r^3), the finite period beside one round mass, in seconds."""
    return 2 * math.pi / math.sqrt(12 * G * M / r**3)


def kepler_period(M: float, r: float) -> float:
    return 2 * math.pi * math.sqrt(r**3 / (G * M))


def time_left(M: float, r: float) -> float:
    """The proper time to the singularity of a pixel that fell from rest far away: int_0^r dr / sqrt(2GM / r)."""
    return math.sqrt(2) / 3 * math.sqrt(r**3 / (G * M))


def tube_length(e: float) -> float:
    """The long period over the short one for eigenvalues w (1 + e), w (1 - e), -2w, by the arithmetic-geometric mean."""
    def agm(a, b):
        for _ in range(12):                      # quadratic convergence: twelve steps are more than doubles can use
            a, b = (a + b) / 2, math.sqrt(a * b)
        return a
    return agm(math.sqrt(3 + e), math.sqrt(3 - e)) / agm(math.sqrt(3 + e), math.sqrt(2 * e))


def kasner_tides(u: float) -> np.ndarray:
    """t^2 times the eigenvalues of the tidal tensor, from the exponents p_a: p_a (1 - p_a)."""
    s = 1 + u + u * u
    p = np.array([-u, 1 + u, u * (1 + u)]) / s
    return p * (1 - p)
