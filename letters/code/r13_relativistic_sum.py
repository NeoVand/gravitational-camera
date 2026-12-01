"""Round seven. The sums of the notes' (N9), taken for a body one can solve, as its speed of sound rises to c.

(N9) turns the fraction Gamma_l(w) of a gravitational wave of degree l that a body absorbs into a would-be moment,
    M R_l^(2l-2) = (c^(2l+1)/G) kappa_l Integral Gamma_l w^(-2l) dw,   kappa_l = [(2l+1)!!]^2 (l-1) / (2 pi (2l+1)(l+1)(l+2)),
which for slow matter is Integral rho r^(2l-2) dV. For a hole the moments so found belong to no positive mass.
Here: a uniform elastic sphere in flat space, linearised gravity, no approximation in (size / wavelength).
  * Each mode n of degree l is a narrow resonance, so Integral Gamma_l f dw = 2 pi Sum_n gamma_n f(w_n), with gamma_n
    the rate at which the mode radiates gravitational waves.
  * gamma_n = (G / 2 pi c^5) |tau_n|^2, tau_n = Integral sigma_ij[xi_n] H_ij dV, where H_ij(x) = Integral dOmega_k E_ij(k) e^{ik.x}
    is the standing transverse-traceless wave of degree l at k = w_n / c (Weinberg's formula for the power, by
    multipole). For a uniform sphere tau_n = 2 mu R^2 [U_n(R) A_l(kR) + l(l+1) V_n(R) B_l(kR)]: the wave grips the
    body at its surface only (Dyson).
Checks: (a) as c -> infinity the sums return 3 M R^(2l-2)/(2l+1), for two materials: this tests (N9) itself;
        (b) then c is lowered until the speed of longitudinal sound equals it.
Run: .venv/bin/python letters/code/r13_relativistic_sum.py
"""
import math

import numpy as np
from scipy.special import eval_legendre

import r11_earth_modes as E

RKM, RHO = 1000.0, 5.0                                      # km, g/cm^3
R = RKM * 1e3
MASS = 4 * math.pi / 3 * RHO * 1e3 * R**3


def modes(l, vs, vp, h_km=5.0):
    """Frequencies and surface displacements (U, V) of the elastic modes of degree l; no gravity."""
    E.G, E.RE = 0.0, R
    E.P = [(0.0, RKM, (RHO, 0, 0, 0), (vp, 0, 0, 0), (vs, 0, 0, 0))]
    cap, orig = {}, E.eigh

    def spy(K, M):
        w2, C = orig(K, M)
        cap["C"] = C
        return w2, C
    E.eigh = spy
    try:
        w2, _, _ = E.run(l, h_km)
    finally:
        E.eigh = orig
    C = cap["C"]
    nu = 1 + math.ceil(RKM / h_km)
    keep = (w2 > 0) & (np.sqrt(np.abs(w2)) < 2 * math.pi * vs * 1e3 / (10 * h_km * 1e3))   # ten elements per wavelength
    return np.sqrt(w2[keep]), C[nu - 2, keep], C[-1, keep]


def legendre_d2(l, x):
    """Second derivative of P_l."""
    c = np.zeros(l + 1)
    c[l] = 1.0
    return np.polynomial.legendre.legval(x, np.polynomial.legendre.legder(c, 2))


def grip(l, z, nk=None):
    """A_l(z), B_l(z): the radial and tangential parts of H.n on the sphere, z = k R."""
    nk = nk or int(2 * z + 2 * l + 24)
    xk, wk = np.polynomial.legendre.leggauss(nk)
    ph = (np.arange(2 * nk) + 0.5) * math.pi / nk
    CT, PH = np.meshgrid(xk, ph, indexing="ij")
    ST = np.sqrt(1 - CT**2)
    wgt = (wk[:, None] * (math.pi / nk) * np.ones_like(PH))
    norm = math.sqrt((2 * l + 1) / (4 * math.pi))
    Wl = norm * ST**2 * legendre_d2(l, CT)
    cl = 1 / math.sqrt(0.5 * np.sum(wgt * Wl**2))
    khat = np.stack([ST * np.cos(PH), ST * np.sin(PH), CT])
    th = np.stack([CT * np.cos(PH), CT * np.sin(PH), -ST])
    phh = np.stack([-np.sin(PH), np.cos(PH), np.zeros_like(PH)])
    xa, wa = np.polynomial.legendre.leggauss(l + 8)
    A = B = 0.0
    for ca, w in zip(xa, wa):
        sa = math.sqrt(1 - ca * ca)
        n = np.array([sa, 0.0, ca])
        al = np.array([ca, 0.0, -sa])
        tn, pn = np.tensordot(n, th, 1), np.tensordot(n, phh, 1)
        phase = np.exp(1j * z * np.tensordot(n, khat, 1)) * wgt * cl * 0.5 * Wl
        v_r = np.sum(phase * (tn * tn - pn * pn))
        v_a = np.sum(phase * (np.tensordot(al, th, 1) * tn - np.tensordot(al, phh, 1) * pn))
        Y = norm * eval_legendre(l, ca)
        dY = -sa * norm * np.polynomial.legendre.legval(ca, np.polynomial.legendre.legder(np.eye(l + 1)[l]))
        A += 2 * math.pi * w * v_r * Y
        B += 2 * math.pi * w * v_a * dY / (l * (l + 1))
    return A, B


def would_be_moment(l, w, U, V, mu, c):
    kappa = math.prod(range(2 * l + 1, 0, -2)) ** 2 * (l - 1) / (2 * math.pi * (2 * l + 1) * (l + 1) * (l + 2))
    tot = 0.0
    for wn, un, vn in zip(w, U, V):
        A, B = grip(l, wn * R / c)
        tau = 2 * mu * R * R * (un * A + l * (l + 1) * vn * B)
        tot += abs(tau) ** 2 / wn ** (2 * l)
    return c ** (2 * l - 4) * kappa * tot / (MASS * R ** (2 * l - 2))        # in units of M R^(2l-2)


if __name__ == "__main__":
    LS = (2, 3, 4, 5, 6)
    for name, vs, ratio in (("Poisson solid, vp = sqrt(3) vs", 4.0, math.sqrt(3.0)), ("stiff in shear, vp = 1.5 vs", 4.0, 1.5)):
        vp = ratio * vs
        mu = RHO * 1e3 * (vs * 1e3) ** 2
        data = {l: modes(l, vs, vp) for l in LS}
        print(f"{name}: modes kept per degree {[len(data[l][0]) for l in LS]}")
        print("   vp/c    " + "  ".join(f"m_{l - 1:<8d}" for l in LS) + "   ratios m_k^2/(m_k-1 m_k+1), k = 1..4 (a positive mass needs all <= 1)")
        for bp in (1e-3, 0.2, 0.4, 0.6, 0.8, 1.0):
            c = vp * 1e3 / bp
            m = [1.0] + [would_be_moment(l, *data[l], mu, c) for l in LS]
            ratios = [m[k] ** 2 / (m[k - 1] * m[k + 1]) for k in range(1, 5)]
            print(f"   {bp:5.3f}  " + "  ".join(f"{x:.6f}" for x in m[1:]) + "   " + "  ".join(f"{x:.4f}" for x in ratios))
        print("   exact for slow matter: " + "  ".join(f"{3 / (2 * l + 1):.6f}" for l in LS))
