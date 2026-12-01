"""Round eight, the stress test continued: a sharper Gamma_l(x) than the repository's `transmission`.

Looking at Gamma_2 at low frequency showed two small errors in `transmission` (reference/gravcam/bhmodes.py):
  * it starts at r - 2M = 1e-5 M with psi = e^{-i w r*} and no correction; the neglected first term of the series
    at the horizon admits the other solution with amplitude about 4e-6 / x, which at low x is a constant relative
    error of 3.5e-4 in Gamma;
  * far away it matches to a flat-space Hankel wave with the logarithmic phase, which is not an exact solution: the
    flux check misses one by about l(l+1) / (w^2 r^3), 1.5e-5 for r16's settings.
Here both ends are series of the equation itself (G = c = M = 1):
    horizon:  psi = e^{-i w r*} Sum b_n (r - 2)^n,
              (n+1)(4n + 4 - 16 i w) b_{n+1} = -[4n(n-1) + 2n - 24 i w n - 2 lam + 6] b_n
                                               - [(n-1)(n-2) - 12 i w (n-1) - lam] b_{n-1} + 2 i w (n-2) b_{n-2},
    far:      psi = e^{+i w r*} Sum a_n r^-n,   2 i w (n+1) a_{n+1} = [n(n+1) - lam] a_n - 2 (n^2 - 4) a_{n-1},
with lam = l(l+1). Between them the equation is integrated as before.
Run: .venv/bin/python letters/code/r21_transmission_refined.py
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reference"))


def _rstar(r):
    return r + 2.0 * math.log(r / 2.0 - 1.0)


def _horizon(l, w, rho, nmax=12):
    """phi and d phi / dr at r = 2 + rho, psi = e^{-i w r*} phi."""
    lam = l * (l + 1)
    b = [1.0 + 0j]
    for n in range(nmax):
        bn1 = b[n - 1] if n >= 1 else 0.0
        bn2 = b[n - 2] if n >= 2 else 0.0
        num = -(4 * n * (n - 1) + 2 * n - 24j * w * n - 2 * lam + 6) * b[n] - ((n - 1) * (n - 2) - 12j * w * (n - 1) - lam) * bn1 + 2j * w * (n - 2) * bn2
        b.append(num / ((n + 1) * (4 * n + 4 - 16j * w)))
    phi = sum(c * rho**n for n, c in enumerate(b))
    dphi = sum(n * c * rho ** (n - 1) for n, c in enumerate(b) if n >= 1)
    return phi, dphi, abs(b[-1]) * rho**nmax


def _far(l, w, r, nmax=400):
    """chi and d chi / dr at r, psi = e^{+i w r*} chi; the asymptotic series is cut at its smallest term. (A single
    term can vanish, a_3 for l = 2, so the cut waits for two small terms in a row.)"""
    lam = l * (l + 1)
    a_prev, a = 0.0 + 0j, 1.0 + 0j
    chi, dchi = a, 0.0 + 0j
    last, before = 1.0, 1.0
    n0 = math.sqrt(lam) + 3
    for n in range(nmax):
        a_next = ((n * (n + 1) - lam) * a - 2 * (n * n - 4) * a_prev) / (2j * w * (n + 1))
        term = a_next * r ** (-(n + 1))
        size = abs(term)
        if n > n0 and size > last > before:
            break
        chi += term
        dchi += -(n + 1) * term / r
        a_prev, a = a, a_next
        if n > n0 and max(size, last) < 1e-18:
            break
        before, last = last, size
    return chi, dchi, max(last, before)


def transmission2(l, w, rho=1e-5, reach=30.0, far=60.0, rtol=1e-11):
    """Gamma_l(w), the flux check |A_in|^2 - |A_out|^2 - 1, and the sizes of the two series' last terms. The
    equation is integrated in rho = r - 2, so that f = rho / (rho + 2) loses no figures near the horizon."""
    r0, r1 = 2.0 + rho, max(reach / w, far)
    f0 = rho / r0
    phi, dphi, e_h = _horizon(l, w, rho)
    ph0 = np.exp(-1j * w * _rstar(r0))
    psi0, dpsi0 = ph0 * phi, ph0 * (-1j * w * phi / f0 + dphi)
    lam = l * (l + 1)

    def rhs(q, y):
        r = q + 2.0
        f = q / r
        V = f * (lam / r**2 - 6.0 / r**3)
        psi, dpsi = y[0] + 1j * y[1], y[2] + 1j * y[3]
        d2 = -(2.0 / r**2) * dpsi / f - (w * w - V) * psi / f**2
        return [dpsi.real, dpsi.imag, d2.real, d2.imag]

    sol = solve_ivp(rhs, (rho, r1 - 2.0), [psi0.real, psi0.imag, dpsi0.real, dpsi0.imag], method="DOP853", rtol=rtol, atol=1e-30)
    if not sol.success:
        raise RuntimeError(f"integration failed at l = {l}, w = {w}: {sol.message}")
    psi, dpsi = sol.y[0, -1] + 1j * sol.y[1, -1], sol.y[2, -1] + 1j * sol.y[3, -1]
    f1 = 1.0 - 2.0 / r1
    chi, dchi, e_f = _far(l, w, r1)
    ph1 = np.exp(1j * w * _rstar(r1))
    U, dU = ph1 * chi, ph1 * (1j * w * chi / f1 + dchi)  # outgoing; its conjugate is ingoing
    Ub, dUb = np.conj(U), np.conj(dU)
    wr = U * dUb - dU * Ub
    a_in = (U * dpsi - dU * psi) / wr
    a_out = (psi * dUb - dpsi * Ub) / wr
    return 1.0 / abs(a_in) ** 2, abs(a_in) ** 2 - abs(a_out) ** 2 - 1.0, max(e_h, e_f)


if __name__ == "__main__":
    from gravcam.bhmodes import transmission

    print("Gamma_l(x): refined;  under two other choices of both ends;  the repository's (reach 60, far 120) over refined - 1;  flux check;  last series term")
    for l, x in ((2, 0.1), (2, 0.3), (2, 0.5), (3, 0.5), (5, 1.0), (10, 2.0), (20, 3.9), (30, 5.9), (50, 9.7)):
        g, fl, e = transmission2(l, x)
        g2 = transmission2(l, x, rho=1e-6, reach=80.0, far=160.0)[0]
        g3 = transmission2(l, x, rho=1e-4, reach=50.0, far=100.0)[0]
        old = transmission(l, x, reach=60.0, far=120.0)[0]
        print(f"   l = {l:2d}, x = {x}: {g:.10e}   {g2 / g - 1:+.1e} {g3 / g - 1:+.1e}   {old / g - 1:+.1e}   {fl:+.1e}  {e:.0e}")

    print("Gamma_2 at low frequency against Page's law (256/225) x^6:")
    xs = np.array([0.001, 0.0015, 0.002, 0.003, 0.004, 0.006, 0.008, 0.012, 0.016, 0.024])
    y = np.array([transmission2(2, float(x))[0] / (256 / 225 * x**6) - 1 for x in xs])
    for x, v in zip(xs, y):
        print(f"   x = {x}: ratio - 1 = {v:.6e};  (ratio - 1 - 2 pi x) / x^2 = {(v - 2 * math.pi * x) / x**2:.3f}")
    A = np.stack((xs, xs**2, xs**2 * np.log(xs), xs**3), axis=1)
    c = np.linalg.lstsq(A / y[:, None], np.ones(len(xs)), rcond=None)[0]
    print(f"   fit c1 x + x^2 (a + b ln x) + d x^3: c1 = {c[0]:.5f} = {c[0] / (2 * math.pi):.5f} x 2 pi;  a = {c[1]:.2f}, b = {c[2]:.2f}")
    # the logarithm's coefficient is known: -428/105 (the renormalised angular momentum, nu = 2 - (214/105) x^2)
    rest = y - 2 * math.pi * xs + 428 / 105 * xs**2 * np.log(xs)
    c = np.linalg.lstsq(np.stack((xs**2, xs**3, xs**3 * np.log(xs)), axis=1) / y[:, None], rest / y, rcond=None)[0]
    print(f"   with c1 = 2 pi and b = -428/105 fixed: a = {c[0]:.2f}")
