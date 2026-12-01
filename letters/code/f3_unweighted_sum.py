"""Check 3: the unweighted integral of the cross-section of an elastic sphere.

Letter B states Int sigma dw = (8 pi^2 G / c^3) Int mu dV for an elastic body. With sigma = (pi c^2 / w^2) Sum (2l'+1)
Gamma_l' and each mode a narrow resonance, this reads Sum_l' (2l'+1) Sum_n |tau_n|^2 / w_n^2 = 16 pi mu V (both
parities; r13 and r15's couplings). Printed: the sum over that value, for slow sound and up to v_p = c.
Run from this directory: ../../../../.venv/bin/python f3_unweighted_sum.py
"""
import math

import numpy as np

import r13_relativistic_sum as S
import r15_null_front_channels as C

if __name__ == "__main__":
    vs = 4.0
    vp = vs * math.sqrt(3.0)
    mu = C.RHO * (vs * 1e3) ** 2
    LMAX = 13
    sph = {lp: S.modes(lp, vs, vp) for lp in range(2, LMAX + 1)}
    tor = {lp: C.toroidal_modes(lp, vs) for lp in range(2, LMAX + 1)}
    target = 16 * math.pi * mu * 4 * math.pi / 3 * C.R**3
    print("Int sigma dw over (8 pi^2 G / c^3) mu V, uniform elastic sphere, v_p = sqrt(3) v_s, all modes kept, channels l' <= l'_max")
    for bp in (1e-3, 0.3, 0.6, 1.0):
        c = vp * 1e3 / bp
        parts = []
        for lp in range(2, LMAX + 1):
            sE, sB = C.channel(lp, 2, c, sph[lp], tor[lp], mu, nmax=10**6)
            parts.append((2 * lp + 1) * (sE + sB) * c**2 / target)
        cum = np.cumsum(parts)
        print(f"   v_p/c = {bp}: l' = 2 alone {parts[0]:.4f}; through 4: {cum[2]:.4f}; 7: {cum[5]:.4f}; 10: {cum[8]:.4f}; 13: {cum[-1]:.4f}; last term {parts[-1]:.1e}")
