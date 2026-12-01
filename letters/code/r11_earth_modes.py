"""Round five, leap 13 on the Earth model. Spheroidal modes of degree l of isotropic PREM (elastic, self-gravitating,
hydrostatic prestress, fluid core, no rotation), by finite elements from the energy principle, and their tidal
strengths Q_n = Integral rho xi_n . grad(r^l Y_lm) dV. Tests of the machine: the period of 0S2 (observed 3233 s; PREM's
moduli are quoted at 1 s, which makes modes about 1 % fast) and the Love number k_2 (0.298 to 0.302).
Then the prediction of r10_planets.py: the share of 0S2 in the strength should lie between 67 and 74 %.
Run: .venv/bin/python letters/code/r11_earth_modes.py
"""
import math
import sys

import numpy as np
from scipy.linalg import eigh

G, RE = 6.6743e-11, 6371.0e3
# r_bottom, r_top (km); density (g/cm^3), vp, vs (km/s) as polynomials in x = r/6371
P = [(0.0, 1221.5, (13.0885, 0, -8.8381, 0), (11.2622, 0, -6.3640, 0), (3.6678, 0, -4.4475, 0)),
     (1221.5, 3480.0, (12.5815, -1.2638, -3.6426, -5.5281), (11.0487, -4.0362, 4.8023, -13.5732), (0, 0, 0, 0)),
     (3480.0, 3630.0, (7.9565, -6.4761, 5.5283, -3.0807), (15.3891, -5.3181, 5.5242, -2.5514), (6.9254, 1.4672, -2.0834, 0.9783)),
     (3630.0, 5600.0, (7.9565, -6.4761, 5.5283, -3.0807), (24.9520, -40.4673, 51.4832, -26.6419), (11.1671, -13.7818, 17.4575, -9.2777)),
     (5600.0, 5701.0, (7.9565, -6.4761, 5.5283, -3.0807), (29.2766, -23.6027, 5.5242, -2.5514), (22.3459, -17.2473, -2.0834, 0.9783)),
     (5701.0, 5771.0, (5.3197, -1.4836, 0, 0), (19.0957, -9.8672, 0, 0), (9.9839, -4.9324, 0, 0)),
     (5771.0, 5971.0, (11.2494, -8.0298, 0, 0), (39.7027, -32.6166, 0, 0), (22.3512, -18.5856, 0, 0)),
     (5971.0, 6151.0, (7.1089, -3.8045, 0, 0), (20.3926, -12.2569, 0, 0), (8.9496, -4.4597, 0, 0)),
     (6151.0, 6346.6, (2.6910, 0.6924, 0, 0), (4.1875, 3.9382, 0, 0), (2.1519, 2.3481, 0, 0)),
     (6346.6, 6356.0, (2.9, 0, 0, 0), (6.8, 0, 0, 0), (3.9, 0, 0, 0)),
     (6356.0, 6368.0, (2.6, 0, 0, 0), (5.8, 0, 0, 0), (3.2, 0, 0, 0)),
     (6368.0, 6371.0, (1.02, 0, 0, 0), (1.45, 0, 0, 0), (0, 0, 0, 0))]
XG, WG = np.polynomial.legendre.leggauss(3)


def poly(c, x):
    return c[0] + c[1] * x + c[2] * x**2 + c[3] * x**3


def mass_inside(r):
    tot = 0.0
    for a, b, cr, _, _ in P:
        a, b = a * 1e3, min(b * 1e3, r)
        if b <= a:
            break
        xg, wg = np.polynomial.legendre.leggauss(8)
        s = 0.5 * (b - a) * xg + 0.5 * (b + a)
        tot += np.sum(0.5 * (b - a) * wg * 4 * math.pi * 1e3 * poly(cr, s / RE) * s * s)
    return tot


def run(l, h_km):
    k2 = l * (l + 1)
    nodes, el = [0.0], []                                     # el: (node a, node b, V dof a, V dof b, layer)
    vdof, nv = 0, 1
    for li, (a, b, *_rest) in enumerate(P):
        if li > 0 and (not any(P[li][4])) != (not any(P[li - 1][4])):   # slip at a fluid-solid boundary
            vdof, nv = nv, nv + 1
        ne = max(1, math.ceil((b - a) / h_km))
        for j in range(ne):
            nodes.append((a + (b - a) * (j + 1) / ne) * 1e3)
            el.append((len(nodes) - 2, len(nodes) - 1, vdof, nv, li))
            vdof, nv = nv, nv + 1
    nodes = np.array(nodes)
    nu = len(nodes)
    nq, nd = 3 * len(el), nu + nv
    U, dU, V, dV = (np.zeros((nq, nd)) for _ in range(4))
    r, w, rho, drho, kap, mu = (np.zeros(nq) for _ in range(6))
    for e, (ia, ib, va, vb, li) in enumerate(el):
        ra, rb = nodes[ia], nodes[ib]
        hh = rb - ra
        for q in range(3):
            i = 3 * e + q
            r[i], w[i] = 0.5 * hh * XG[q] + 0.5 * (ra + rb), 0.5 * hh * WG[q]
            n1, n2 = (rb - r[i]) / hh, (r[i] - ra) / hh
            U[i, ia], U[i, ib], dU[i, ia], dU[i, ib] = n1, n2, -1 / hh, 1 / hh
            V[i, nu + va], V[i, nu + vb], dV[i, nu + va], dV[i, nu + vb] = n1, n2, -1 / hh, 1 / hh
            x = r[i] / RE
            cr, cp, cs = P[li][2], P[li][3], P[li][4]
            rho[i] = 1e3 * poly(cr, x)
            drho[i] = 1e3 * (cr[1] + 2 * cr[2] * x + 3 * cr[3] * x * x) / RE
            vp, vs = 1e3 * poly(cp, x), 1e3 * poly(cs, x)
            kap[i], mu[i] = rho[i] * (vp * vp - 4 * vs * vs / 3), rho[i] * vs * vs
    g = np.array([G * mass_inside(s) / s**2 for s in r])
    W = w * r * r
    D = dU + 2 * U / r[:, None] - k2 * V / r[:, None]
    pp = -rho * g
    A = 2 * dU - (2 * U - k2 * V) / r[:, None]
    B = dV - V / r[:, None] + U / r[:, None]
    K = D.T @ (D * (kap * W)[:, None]) + U.T @ (D * (pp * W)[:, None]) + D.T @ (U * (pp * W)[:, None]) \
        + U.T @ (U * (pp * drho / rho * W)[:, None]) + A.T @ (A * (mu * W / 3)[:, None]) \
        + k2 * B.T @ (B * (mu * W)[:, None]) + k2 * (k2 - 2) * V.T @ (V * (mu * W / r**2)[:, None])
    dm = -(D * rho[:, None] + U * drho[:, None]) * W[:, None]
    shells, rs = [], []
    for li, (a, b, cr, _, _) in enumerate(P):                # density jump at the top of each layer
        above = 1e3 * poly(P[li + 1][2], b * 1e3 / RE) if li + 1 < len(P) else 0.0
        jump = above - 1e3 * poly(cr, b * 1e3 / RE)
        node = int(np.argmin(np.abs(nodes - b * 1e3)))
        rk = b * 1e3
        row = np.zeros(nd)
        row[node] = 1.0
        K += -G * mass_inside(rk) / rk**2 * jump * rk**2 * np.outer(row, row)
        shells.append(-jump * rk**2 * row)
        rs.append(rk)
    dm = np.vstack([dm, np.array(shells)])
    rr = np.concatenate([r, rs])
    lo, hi = np.minimum.outer(rr, rr), np.maximum.outer(rr, rr)
    K += -(4 * math.pi * G / (2 * l + 1)) * dm.T @ ((lo / hi) ** l / hi) @ dm
    Mm = U.T @ (U * (rho * W)[:, None]) + k2 * V.T @ (V * (rho * W)[:, None])
    bvec = U.T @ (rho * W * l * r ** (l - 1)) + k2 * V.T @ (rho * W * r ** (l - 1))
    keep = np.ones(nd, bool)
    keep[[0, nu]] = False                                     # regular at the centre
    w2, C = eigh(0.5 * (K + K.T)[np.ix_(keep, keep)], Mm[np.ix_(keep, keep)])
    return w2, C.T @ bvec[keep], l * (2 * l + 1) * np.sum(w * rho * r ** (2 * l))


if __name__ == "__main__":
    l = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    for h_km in (40.0, 20.0):
        w2, Q, m1_direct = run(l, h_km)
        seis = w2 > (2 * math.pi / 7200.0) ** 2               # periods under two hours
        m1 = np.sum(Q**2)
        mm1 = np.sum(Q[seis] ** 2 / w2[seis])
        k_l = 4 * math.pi * G / ((2 * l + 1) * RE ** (2 * l + 1)) * mm1
        order = np.argsort(-np.where(seis, Q**2, 0))[:6]
        print(f"mesh {h_km:.0f} km, l = {l}: Sum Q^2 / Integral rho |grad g|^2 = {m1 / m1_direct:.8f}; "
              f"strength at periods over 2 h or unstable: {np.sum(Q[~seis] ** 2) / m1:.2e}; k_{l} from the modes = {k_l:.4f}")
        for i in sorted(order, key=lambda j: w2[j]):
            print(f"     period {2 * math.pi / math.sqrt(w2[i]):8.1f} s: {100 * Q[i] ** 2 / m1:6.2f} % of the strength, "
                  f"{100 * Q[i] ** 2 / w2[i] / mm1:6.2f} % of k_{l}")
        print(f"     harmonic mean period {2 * math.pi * math.sqrt(mm1 / np.sum(Q[seis] ** 2)) / 60:.2f} min")
