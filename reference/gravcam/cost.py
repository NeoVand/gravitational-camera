"""What a reading of the exterior field costs the body it is made of: the energy left by a snapshot.

The law. A body of particles with forces that do not depend on velocity is met for an instant by a quantum camera
outside it, which acts on it only through its exterior moments Q_i = sum_a m_a h_i(x_a), h_i harmonic in the body.
Whatever the camera is, its state afterwards is |c(Q)>, a function of the moments. With

    A_i  = hbar Im <c| d_i c>,                                     the mean impulse,
    F_ij = 4 Re( <d_i c| d_j c> - <d_i c|c><c| d_j c> ),           the information the camera holds about the moments,

d_i the derivative with respect to Q_i and F the quantum Fisher information, the body's mean energy changes by

    Delta E = sum_i <A_i dQ_i/dt>_sym + (1/2) sum_ij < (A_i A_j + hbar^2 F_ij / 4) sum_a m_a grad h_i . grad h_j >,

exactly, in every state of the body: each Kraus operator <alpha|c(Q(x))> is a function of position, commutes with the
forces, and changes the kinetic energy of particle a by hbar^2 |grad_a|^2 / 2 m_a of itself. With no mean impulse and
one moment read with an error delta (F >= 1 / delta^2, Cramer and Rao),

    Delta E delta^2 >= (hbar^2 / 8) int rho |grad h|^2 dV:

the energy-weighted sum rule of response.py, which is the part of the density that Q_h does not hold.

One look at the potential at the distance y from the centre has h = G / |x - y|, and the integral is G^2 int rho /
|x - y|^4 dV: M / y^4 for a point, M / (y^2 - a^2)^2 for a thin shell of radius a.

A flat array with white noise, at the distance z from a point mass m, holds F with tr F_xx = (15 pi / 2) (G m)^2 /
(N_0 z^6), and with the signal-to-noise ratio of resolution.py, SNR = 2 G m / (z^2 sqrt(N_0)),

    Delta E = (15 pi / 64) hbar^2 SNR^2 / (m z^2).

A null front of profile H reads int H N d^2x, N the energy that crosses it less c times the forward momentum, and leaves
(hbar^2 c^2 / 8 delta^2) int |grad H|^2 N d^2x at least; a ray of light timed to the length dl past a body of energy E
at the distance b leaves the share 2 (l_P^2 / b dl)^2 of E, which in terms of the signal-to-noise ratio of the delay
4 G E / c^4 has no G in it: SNR = sqrt(8) (E b / hbar c) sqrt(Delta E / E).

The surface of a body of mass M and radius a, each harmonic of the displacement of its thin skin (of unit mean square)
read to s, costs hbar^2 / (8 M s^2) times (2l+1)/l for each of the 2l+1 of degree l. For L^2 cells each found in depth
to its own size a / L, s = a / L^2, the total is Mc^2 at L^3 = 2 M c a / hbar as L grows.

A potential that has a definite value outside the radius R, with noise kappa hbar G / |y - y'| delta(t - t'), is read all
the time, and heats a body inside at the rate (hbar G / 8 kappa R^3) int rho (3 + u^2) / (1 - u^2)^3 dV, u = r / R.

Tested in tests/test_cost.py.
"""
from __future__ import annotations

import math

import numpy as np

from .constants import G
from .constants import c as C
from .constants import hbar as HBAR

# --- the law, on a grid ---------------------------------------------------------------------------------------------


def random_hermitian(rng, d: int, size: float) -> np.ndarray:
    m = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    return size * (m + m.conj().T) / 2


def _apply(v: np.ndarray, eig, q: np.ndarray) -> np.ndarray:
    """exp(-i q G) on each row of v, G given by its eigenvalues and eigenvectors, q one number per row."""
    w, u = eig
    return ((v @ u.conj()) * np.exp(-1j * np.outer(q, w))) @ u.T


def camera_states(q0: np.ndarray, q1: np.ndarray, g0: np.ndarray, g1: np.ndarray, start: np.ndarray):
    """|c> = exp(-i Q0 G0) exp(-i Q1 G1) |start> and its derivatives with respect to Q0 and Q1; G0 and G1 need not
    commute."""
    e0, e1 = np.linalg.eigh(g0), np.linalg.eigh(g1)
    v = _apply(np.tile(start, (q0.size, 1)), e1, q1)
    c = _apply(v, e0, q0)
    return c, (-1j * c @ g0.T, _apply(-1j * v @ g1.T, e0, q0))


def snapshot_energy(n: int = 256, width: float = 20.0, hbar: float = 0.7, m: float = 1.3, levels: int = 6,
                    seed: int = 11) -> dict:
    """One particle in a plane, in a moving state with no symmetry, met by a random camera that reads two moments (a
    quadrupole and an octupole with parts of others). The energy left, directly from the Kraus operators, and by the
    law; and the information in one actual record, a measurement of the camera in a random basis."""
    rng = np.random.default_rng(seed)
    x = (np.arange(n) - n / 2) * width / n
    dx = x[1] - x[0]
    k = 2 * np.pi * np.fft.fftfreq(n, dx)
    X, Y = np.meshgrid(x, x, indexing="ij")
    psi = np.exp(-0.5 * ((X - 0.7) ** 2 + 1.4 * (Y + 0.3) ** 2) - 0.2 * X * Y
                 + 1j * (0.6 * X - 0.3 * Y + 0.15 * X * Y)) * (1 + 0.4 * X)
    psi /= np.sqrt((abs(psi) ** 2).sum()) * dx

    def d(f, axis):
        kk = k.reshape((n, 1) if axis == 0 else (1, n))
        return np.fft.ifft(1j * kk * np.fft.fft(f, axis=axis), axis=axis)

    def kinetic(f):
        return hbar**2 / (2 * m) * sum((abs(d(f, a)) ** 2).sum() for a in (0, 1)) * dx**2

    h = (0.1 * (X**2 - Y**2) + 0.05 * X, 0.02 * (X**3 - 3 * X * Y**2) + 0.08 * X * Y)
    grad = ((0.2 * X + 0.05, -0.2 * Y), (0.06 * (X**2 - Y**2) + 0.08 * Y, -0.12 * X * Y + 0.08 * X))
    g0, g1 = random_hermitian(rng, levels, 0.5), random_hermitian(rng, levels, 0.5)
    start = rng.normal(size=levels) + 1j * rng.normal(size=levels)
    start /= np.linalg.norm(start)
    c, dc = camera_states(m * h[0].ravel(), m * h[1].ravel(), g0, g1, start)

    direct = sum(kinetic(psi * c[:, a].reshape(n, n)) for a in range(levels)) - kinetic(psi)
    prob = abs(psi) ** 2 * dx**2
    over = [(c.conj() * v).sum(1) for v in dc]                                   # <c|d_i c>
    A = [hbar * o.imag.reshape(n, n) for o in over]
    F = [[4 * ((dc[i].conj() * dc[j]).sum(1) - over[i].conj() * over[j]).real.reshape(n, n) for j in (0, 1)]
         for i in (0, 1)]
    flow = [hbar * (psi.conj() * d(psi, a)).imag * dx**2 for a in (0, 1)]
    dot = [[grad[i][0] * grad[j][0] + grad[i][1] * grad[j][1] for j in (0, 1)] for i in (0, 1)]
    pairs = [(i, j) for i in (0, 1) for j in (0, 1)]
    linear = sum((A[i] * (flow[0] * grad[i][0] + flow[1] * grad[i][1])).sum() for i in (0, 1))
    impulse = 0.5 * m * sum((prob * A[i] * A[j] * dot[i][j]).sum() for i, j in pairs)
    reading = hbar**2 / 8 * m * sum((prob * F[i][j] * dot[i][j]).sum() for i, j in pairs)

    basis, _ = np.linalg.qr(rng.normal(size=(levels, levels)) + 1j * rng.normal(size=(levels, levels)))
    r, dr = c @ basis.conj(), dc[0] @ basis.conj()
    record = (4 * (r.conj() * dr).real ** 2 / np.maximum(abs(r) ** 2, 1e-300)).sum(1).reshape(n, n)
    return {"direct": direct, "linear": linear, "impulse": impulse, "reading": reading,
            "record_share": float((record / F[0][0]).max())}


def pointer_energy(noise_width: float, shape: str = "gauss", hbar: float = 1.0) -> tuple[float, float]:
    """int k'(u)^2 du and the Fisher information of |k|^2, for a pointer whose amplitude k(u) is real: the second is four
    times the first, and is 1 / width^2 for the Gaussian and more for any other shape of the same width."""
    u = np.linspace(-14, 14, 200001) * noise_width
    k = np.exp(-u**2 / (4 * noise_width**2)) if shape == "gauss" else 1 / np.cosh(u * math.pi / (2 * noise_width)) ** 0.5
    k /= math.sqrt(np.trapezoid(k**2, u))
    var = np.trapezoid(u**2 * k**2, u)
    dk = np.gradient(k, u)
    return float(np.trapezoid(dk**2, u)), float(4 * np.trapezoid(dk**2, u) * var)


# --- one look at the potential ----------------------------------------------------------------------------------------


def look(shells, y: float) -> float:
    """int rho / |x - y|^4 dV for a round body of thin shells (mass, radius): the energy that one reading of its
    potential at the distance y leaves, in units of hbar^2 G^2 / 8 delta Phi^2."""
    return sum(m / (y * y - a * a) ** 2 for m, a in shells)


def look_by_quadrature(a: float, y: float, n: int = 200) -> float:
    """The thin shell of unit mass, by integration over the sphere."""
    t, w = np.polynomial.legendre.leggauss(n)
    return float(0.5 * np.sum(w / (y * y + a * a - 2 * a * y * t) ** 2))


# --- the ceilings -------------------------------------------------------------------------------------------------------


def array_energy(snr: float, m: float, z: float) -> float:
    """The energy that a flat array leaves in a point mass, (15 pi / 64) hbar^2 SNR^2 / (m z^2)."""
    return 15 * math.pi / 64 * HBAR**2 * snr**2 / (m * z * z)


def array_snr(energy: float, m: float, z: float) -> float:
    """The signal-to-noise ratio that this energy buys."""
    return math.sqrt(energy * m * z * z * 64 / (15 * math.pi)) / HBAR


def ray_share(b: float, dl: float) -> float:
    """The share of a body's energy that timing one ray of light at the distance b, to the length dl, leaves in it."""
    return 2 * (G * HBAR / C**3 / (b * dl)) ** 2


def bekenstein(energy: float, radius: float) -> float:
    """2 pi E R / hbar c."""
    return 2 * math.pi * energy * radius / (HBAR * C)


def skin_energy(L: int, s: float) -> float:
    """The energy left in a thin skin when each harmonic of its displacement up to degree L is read to s, in units of
    hbar^2 / 8 M: sum (2l+1)^2 / l / s^2."""
    ell = np.arange(1, L + 1, dtype=float)
    return float(np.sum((2 * ell + 1) ** 2 / ell) / s**2)


def finest_cells(mca: float) -> float:
    """The L at which L^2 cells of the skin, each found in depth to its own size, cost the rest energy; mca = M c a /
    hbar. Tends to (2 mca)^(1/3)."""
    from scipy.optimize import brentq
    return brentq(lambda L: skin_energy(int(L), 1.0) * L**4 / 8 - mca**2, 2, 1e5)


# --- a potential that has a value ----------------------------------------------------------------------------------------


def exterior_information_gradient(u: float, terms: int = 0) -> float:
    """(3 + u^2) / (1 - u^2)^3, or its series (1/2) sum 2l (2l+1) u^(2l-2): the gradient of the information that a
    potential known outside the unit sphere holds about a mass at the radius u inside it."""
    if terms:
        ell = np.arange(1, terms + 1)
        return float(np.sum(ell * (2 * ell + 1) * u ** (2 * ell - 2)))
    return (3 + u * u) / (1 - u * u) ** 3


def classical_heating(a: float, shell: bool = False) -> float:
    """int rho (3 + u^2) / (1 - u^2)^3 dV for unit mass and R = 1: a thin shell, or a uniform ball, of radius a < 1. For
    the ball it is 3 / (1 - a^2)^2, since u^2 (3 + u^2) / (1 - u^2)^3 is the derivative of u^3 / (1 - u^2)^2."""
    return exterior_information_gradient(a) if shell else 3 / (1 - a * a) ** 2
