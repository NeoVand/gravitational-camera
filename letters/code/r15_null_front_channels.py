"""Round eight, part A. A null front, wave by wave, tested on a body one can solve.

An impulsive front H = Re (x + iy)^l delta(u) is, at each frequency, the wave (x + iy)^(l-2) m m e^{ikz}: helicity
two with l - 2 units of orbital angular momentum. Its content in spherical waves of degree l' >= l (m' = l) follows
from the spin-weighted harmonics at the pole,
    w(l, l') = (2l' + 1) (l' - 2)! (l' + l)! / [ (l' - l)! (l' + 2)! ],
shared equally by the two parities, with the same power of frequency in every channel. So what a round body takes
from the front is
    W_l  proportional to  Sum_{l' >= l} w(l, l') [ S_E(l', l) + S_B(l', l) ],   S_P(l', l) = c^(2l-4) Sum_n |tau_n|^2 / w_n^(2l),
with tau_n the coupling of mode n of degree l' to the standing wave of its own frequency (r13).
The paper's Eq. (shock-even) says W_l = (l^2/8) Integral s^(2l-2) N d^2s with N the null energy along each ray. For
an unstressed solid N is rho c^2 per length, whatever the speed of sound. So the sum over channels should not
depend on the speed of sound, although every term of it does. That is the test.
Run: .venv/bin/python letters/code/r15_null_front_channels.py
"""
import math

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_legendre

import r13_relativistic_sum as S

R, RHO = S.R, S.RHO * 1e3


def weight(l, lp):
    f = math.factorial
    return (2 * lp + 1) * f(lp - 2) * f(lp + l) / (f(lp - l) * f(lp + 2))


def toroidal_modes(l, vs, h_km=5.0):
    """Frequencies and surface amplitude W(R) of the toroidal modes xi = W(r) n x grad Y, uniform sphere."""
    ne = math.ceil(S.RKM / h_km)
    nodes = np.linspace(0.0, R, ne + 1)
    mu = RHO * (vs * 1e3) ** 2
    xg, wg = np.polynomial.legendre.leggauss(3)
    K = np.zeros((ne + 1, ne + 1))
    M = np.zeros((ne + 1, ne + 1))
    for e in range(ne):
        a, b = nodes[e], nodes[e + 1]
        h = b - a
        for x, w in zip(xg, wg):
            r = 0.5 * h * x + 0.5 * (a + b)
            N = np.array([(b - r) / h, (r - a) / h])
            dN = np.array([-1 / h, 1 / h])
            wt = 0.5 * h * w * r * r * l * (l + 1)
            g = dN - N / r
            K[e:e + 2, e:e + 2] += wt * mu * (np.outer(g, g) + (l - 1) * (l + 2) * np.outer(N, N) / r**2)
            M[e:e + 2, e:e + 2] += wt * RHO * np.outer(N, N)
    w2, C = eigh(K[1:, 1:], M[1:, 1:])
    keep = (w2 > 1e-12 * w2.max()) & (np.sqrt(np.abs(w2)) < 2 * math.pi * vs * 1e3 / (10 * h_km * 1e3))
    return np.sqrt(w2[keep]), C[-1, keep]


def grip_mag(l, z):
    """C_l(z): the toroidal part of H.n on the sphere for the magnetic-parity standing wave."""
    nk = int(2 * z + 2 * l + 24)
    xk, wk = np.polynomial.legendre.leggauss(nk)
    ph = (np.arange(2 * nk) + 0.5) * math.pi / nk
    CT, PH = np.meshgrid(xk, ph, indexing="ij")
    ST = np.sqrt(1 - CT**2)
    wgt = wk[:, None] * (math.pi / nk) * np.ones_like(PH)
    norm = math.sqrt((2 * l + 1) / (4 * math.pi))
    Wl = norm * ST**2 * S.legendre_d2(l, CT)
    cl = 1 / math.sqrt(0.5 * np.sum(wgt * Wl**2))
    khat = np.stack([ST * np.cos(PH), ST * np.sin(PH), CT])
    th = np.stack([CT * np.cos(PH), CT * np.sin(PH), -ST])
    phh = np.stack([-np.sin(PH), np.cos(PH), np.zeros_like(PH)])
    xa, wa = np.polynomial.legendre.leggauss(l + 8)
    Cc = 0.0
    for ca, w in zip(xa, wa):
        sa = math.sqrt(1 - ca * ca)
        n = np.array([sa, 0.0, ca])
        phase = np.exp(1j * z * np.tensordot(n, khat, 1)) * wgt * cl * 0.5 * Wl
        v_y = np.sum(phase * (th[1] * np.tensordot(n, phh, 1) + phh[1] * np.tensordot(n, th, 1)))
        dY = -sa * norm * np.polynomial.legendre.legval(ca, np.polynomial.legendre.legder(np.eye(l + 1)[l]))
        Cc += 2 * math.pi * w * v_y * dY / (l * (l + 1))
    return Cc


def channel(lp, power, c, sph, tor, mu, nmax=24):
    """S_E and S_B for degree lp, with the frequency power of the front's degree."""
    w, U, V = sph
    sE = 0.0
    for wn, un, vn in list(zip(w, U, V))[:nmax]:
        A, B = S.grip(lp, wn * R / c)
        sE += abs(2 * mu * R * R * (un * A + lp * (lp + 1) * vn * B)) ** 2 / wn**power
    wt, Wt = tor
    sB = 0.0
    for wn, wn_s in list(zip(wt, Wt))[:nmax]:
        sB += abs(2 * mu * R * R * lp * (lp + 1) * wn_s * grip_mag(lp, wn * R / c)) ** 2 / wn**power
    return c ** (power - 4) * sE, c ** (power - 4) * sB


if __name__ == "__main__":
    vs = 4.0
    vp = vs * math.sqrt(3.0)
    mu = RHO * (vs * 1e3) ** 2
    LMAX = 13
    sph = {lp: S.modes(lp, vs, vp) for lp in range(2, LMAX + 1)}
    tor = {lp: toroidal_modes(lp, vs) for lp in range(2, LMAX + 1)}
    print("lowest toroidal modes, w R / vs, degree 2:", np.round(tor[2][0][:3] * R / (vs * 1e3), 4), "(textbook 2.501, 7.136, 10.515)")
    for l in (2, 3):
        slow = weight(l, l) * channel(l, 2 * l, vp * 1e3 / 1e-4, sph[l], tor[l], mu)[0]
        print(f"front of degree {l}: the sum over channels, in units of its value for slow sound")
        for bp in (0.3, 0.6, 0.8, 1.0):
            c = vp * 1e3 / bp
            parts = []
            for lp in range(l, LMAX + 1):
                sE, sB = channel(lp, 2 * l, c, sph[lp], tor[lp], mu)
                parts.append(weight(l, lp) * (sE + sB) / slow)
            cum = np.cumsum(parts)
            print(f"   vp/c = {bp}: first channel alone {parts[0]:.5f}; through degree {l + 2}: {cum[2]:.5f}; "
                  f"{l + 5}: {cum[5]:.5f}; {LMAX}: {cum[-1]:.5f}; last term {parts[-1]:.1e}")
