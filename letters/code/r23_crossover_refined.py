"""Round eight, part C again: what a hole absorbs from a fast passer, with the sharper Gamma (r21, r22).

r17 took Page's law (256/225) x^6 below x = 0.024, which is not good enough there: at low frequency
    Gamma_2 = (256/225) x^6 [1 + 2 pi x + x^2 (45.4 - 4.5 ln x) + ...]            (r21),
the factor 1 + 2 pi G M w / c^3 being that of a wave falling through the M/r potential (the tail). So the first
correction to the published law, at large g and xc = g G M / (b c^2) << 1, is linear in xc:
    Delta E = (105 pi / 16) g^5 G^7 m^2 M^6 / (c^12 b^7) [1 + c1 xc + ...],
    c1 = 2 pi Integral y^7 K_2^2 / Integral y^6 K_2^2 = 2 pi (192/7) / (4725 pi^2 / 4096) = 524288 / (11025 pi) = 15.137,
that is, a term (32768/105) g^6 G^8 m^2 M^7 / (c^14 b^8).
Needs r22's grids (r22_gamma_grids.npz).
Run: .venv/bin/python letters/code/r23_crossover_refined.py
"""
import math

import numpy as np
from scipy.integrate import quad, simpson
from scipy.special import kv

import r22_hole_refined as R
from gravcam.holeresponse import page_coefficient

BETA = R.BETA


def F2(y):
    y = np.maximum(np.asarray(y, dtype=float), 1e-12)
    return (0.5 * y * y * kv(2, y)) ** 2


def channel(grids, lp, xc):
    xs, g = grids[lp]
    f = lambda x: x**-4.0 * float(F2(x / xc))
    high = quad(f, xs[-1], xs[-1] + 60 * xc, limit=200)[0]
    if lp <= 6:
        C = page_coefficient(lp)
        lo = quad(lambda x: C * x ** (2 * lp - 2) * (1 + 2 * math.pi * x) * float(F2(x / xc)), 0, xs[0])[0]
        return lo + simpson(g * xs**-3.0 * F2(xs / xc), x=np.log(xs)) + high
    return simpson(g * xs**-4.0 * F2(xs / xc), x=xs) + high


def barrier_channel(lp, xc):
    L = math.sqrt(lp * (lp + 1) - 2.0)
    f = lambda x: x**-4.0 * float(F2(x / xc)) / (1.0 + math.exp(min(2 * math.pi * (L - BETA * x), 700.0)))
    return quad(f, max((L - 6.0) / BETA, 1e-6), (L + 6.0) / BETA + 60 * xc, limit=300)[0] * (1 + 0.392 / (lp + 0.5) ** 2)


if __name__ == "__main__":
    grids = R.load()
    i6 = quad(lambda y: y**6 * kv(2, y) ** 2, 0, 80)[0]
    i7 = quad(lambda y: y**7 * kv(2, y) ** 2, 0, 80)[0]
    c1 = 2 * math.pi * i7 / i6
    print(f"Integral y^6 K_2^2 = {i6:.8f} (4725 pi^2 / 4096 = {4725 * math.pi**2 / 4096:.8f}); Integral y^7 K_2^2 = {i7:.8f} (192/7 = {192 / 7:.8f})")
    print(f"c1 = {c1:.5f} (524288 / 11025 pi = {524288 / (11025 * math.pi):.5f}); the G^8 coefficient (105 pi / 16) c1 = {105 * math.pi / 16 * c1:.4f} (32768/105 = {32768 / 105:.4f})")
    n1_inf = R.moments(grids, 2)[0][1]
    print(f"N_1 (no rest mass) = {n1_inf:.6f} M c^2 r_s^2; the b^-4 coefficient 32 N_1 = {32 * n1_inf:.3f}")
    print("xc;  N_1(g) / N_1(inf);  over the adiabatic law;  over the adiabatic law with the tail term")
    for xc in (0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0):
        lmax = int(min(400, 60 + 60 * xc))
        tot = sum((2 * lp + 1) * channel(grids, lp, xc) for lp in range(2, R.LBIG + 1))
        tot += sum((2 * lp + 1) * barrier_channel(lp, xc) for lp in range(R.LBIG + 1, lmax + 1))
        n1 = tot / (2 * math.pi * 4)
        adiabatic = 256 / 45 * xc**3 * i6 / 4 / (2 * math.pi * 4)
        print(f"   {xc:6.3f}   {n1 / n1_inf:.4e}   {n1 / adiabatic:.4f}   {n1 / (adiabatic * (1 + c1 * xc)):.4f}")
