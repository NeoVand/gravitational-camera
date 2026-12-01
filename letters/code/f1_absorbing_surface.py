"""Check 1: a surface that absorbs, at r = R outside the horizon, under null fronts.

The question for the second letter. A Schwarzschild hole breaks the inequality N_k^2 <= N_(k-1) N_(k+1) that every
weakly gravitating body obeys (at k = 2, 3, 4). Is that the horizon, the light ring, or absorption alone? Here the
hole is replaced by a surface at r = R > r_s that absorbs, with the Schwarzschild field outside it, and R is moved
from the horizon to flat space.

Model (G = c = M = 1, r_s = 2). Outside R the two master equations, psi'' + (w^2 - V) psi = 0 in r*, with Regge and
Wheeler's V for odd parity and Zerilli's for even. On the surface, for each parity's own master function,

    d psi / d r* = - i w psi        at r = R,

the condition a horizon imposes, carried out to R: every wave that reaches the surface with V << w^2 is absorbed
whole. It is passive at every frequency (the flux into it is w |psi|^2 >= 0). The even parity is computed through
Chandrasekhar's map to the odd equation, Z+ = alpha Z- + 12 Z-', alpha = mu^2 (mu^2 + 2) + 72 f / [r (mu^2 r + 6)],
mu^2 = (l - 1)(l + 2), which turns the condition on Z+ into one on Z- and keeps |A_out / A_in|. Two limits are exact:
R -> r_s is the hole (both parities equal), and M -> 0 is a sphere in flat space, where both parities obey the same
equation and Gamma_l = 4 / |u' + i u|^2, u = z h_l^(1)(z), z = w R.

Numbers. Gamma is the flux into the surface over the flux sent in (no cancellation at low frequency). The equation
is carried from R to r_1 in t = ln(r - 2), where d r* / dt = r, by the sixth-order Magnus method of
gravcam.kerrmodes, and matched to r21's asymptotic series. Then, as in r22,

    N_k / (M r_s^2k) = k^2 / (2 pi 4^k) Sum_l' w(k, l') Int Gamma_l'(x) x^(-2k-2) dx,

summed directly to l' = LBIG; the rest from a fit to the terms, whose leading coefficient is known:
    w J -> 2 b^(2k+1) g_k / L^2,  g_k = Int_0^1 Gamma_e(u) u^2k du,  Gamma_e = 4 q / (1 + q)^2,  q = sqrt(1 - xi u^2),
with b = max(sqrt 27, R / sqrt(1 - 2/R)) the critical impact parameter and xi = b^2 (1 - 2/R) / R^2 (the surface's
mismatch above the barrier). N_0 = M.

Run: .venv/bin/python letters/code/f1_absorbing_surface.py
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import quad, simpson
from scipy.optimize import brentq
from scipy.special import spherical_jn, spherical_yn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
from gravcam.kerrmodes import _GAUSS, _comm, _expm2  # noqa: E402
from r21_transmission_refined import _far, _rstar, transmission2  # noqa: E402
from r22_hole_refined import poly_weight, ratios  # noqa: E402

BETA = 3.0 * math.sqrt(3.0)
LBIG = 40
KMAX = 4
CACHE = HERE / "f1_grids.npz"
HOLE = [1.0, 2.8430777, 20.021541, 131.44437, 851.8714]


# --- the two potentials and the start --------------------------------------------------------------------------------


def v_odd(l, r):
    return (1.0 - 2.0 / r) * (l * (l + 1) / r**2 - 6.0 / r**3)


def v_even(l, r):
    n = (l - 1) * (l + 2) / 2.0
    return (1.0 - 2.0 / r) * (2 * n * n * (n + 1) * r**3 + 6 * n * n * r**2 + 18 * n * r + 18) / (r**3 * (n * r + 3) ** 2)


def _alpha(l, r):
    """Chandrasekhar's alpha and d alpha / d r*."""
    mu2 = (l - 1) * (l + 2)
    den = mu2 * r**3 + 6.0 * r**2
    alpha = mu2 * (mu2 + 2) + 72.0 * (r - 2.0) / den
    dalpha = (1.0 - 2.0 / r) * 72.0 * (den - (r - 2.0) * (3 * mu2 * r**2 + 12.0 * r)) / den**2
    return alpha, dalpha


def start_ratio(l, w, R, parity):
    """(d psi / d r*) / psi at R for the odd master function that stands for the mode."""
    if parity == "odd":
        return -1j * w
    alpha, dalpha = _alpha(l, R)
    return -(dalpha + 12.0 * (v_odd(l, R) - w * w) + 1j * w * alpha) / (alpha + 12j * w)


# --- the integration -------------------------------------------------------------------------------------------------


def _mats(l, w, t):
    r = 2.0 + np.exp(t)
    V = (np.exp(t) / r) * (l * (l + 1) / r**2 - 6.0 / r**3)
    M = np.zeros((t.size, 2, 2), dtype=complex)
    M[:, 0, 1] = r
    M[:, 1, 0] = r * (V - w * w)
    return M


def _propagator(l, w, t0, t1, per_radian):
    tc = np.linspace(t0, t1, 3001)
    r = 2.0 + np.exp(tc)
    V = (np.exp(tc) / r) * (l * (l + 1) / r**2 - 6.0 / r**3)
    rate = r * np.sqrt(np.abs(w * w - V)) + 0.3 * r * np.sqrt(np.abs(V)) + 1.0
    s = np.concatenate([[0.0], np.cumsum(0.5 * (rate[1:] + rate[:-1]) * np.diff(tc))])
    n = max(int(s[-1] * per_radian), 200)
    t = np.interp(np.linspace(0.0, s[-1], n + 1), s, tc)
    hs = np.diff(t)
    nodes = t[:-1, None] + hs[:, None] * _GAUSS[None, :]
    Ms = _mats(l, w, nodes.ravel()).reshape(len(hs), 3, 2, 2)
    A1, A2, A3 = Ms[:, 0], Ms[:, 1], Ms[:, 2]
    h = hs[:, None, None]
    a1 = h * A2
    a2 = (math.sqrt(15.0) / 3.0) * h * (A3 - A1)
    a3 = (10.0 / 3.0) * h * (A3 - 2.0 * A2 + A1)
    C1 = _comm(a1, a2)
    C2 = -(1.0 / 60.0) * _comm(a1, 2.0 * a3 + C1)
    W = a1 + a3 / 12.0 + (1.0 / 240.0) * _comm(-20.0 * a1 - a3 + C1, a2 + C2)
    P = _expm2(W)
    while len(P) > 1:
        if len(P) % 2:
            P = np.concatenate([P, np.eye(2, dtype=complex)[None]])
        P = P[1::2] @ P[0::2]
    return P[0]


def gamma_surface(l, w, R, parity="odd", per_radian=10.0):
    """Gamma_l(w) of the absorbing surface at R, and the flux check (in minus out, over absorbed, minus one)."""
    ratio = start_ratio(l, w, R, parity)
    lam = l * (l + 1)
    r1 = max(40.0 / w, lam / (3.0 * w), 2.0 * R, 30.0)
    y = _propagator(l, w, math.log(R - 2.0), math.log(r1 - 2.0), per_radian) @ np.array([1.0 + 0j, ratio])
    psi, dpsi = y[0], y[1]
    f1 = 1.0 - 2.0 / r1
    chi, dchi, _ = _far(l, w, r1)
    ph = np.exp(1j * w * _rstar(r1))
    U, dU = ph * chi, ph * (1j * w * chi + f1 * dchi)  # outgoing, and its derivative in r*
    Ub, dUb = np.conj(U), np.conj(dU)
    wr = U * dUb - dU * Ub
    a_in = (U * dpsi - dU * psi) / wr
    a_out = (psi * dUb - dpsi * Ub) / wr
    flux = -ratio.imag
    return flux / (w * abs(a_in) ** 2), (abs(a_in) ** 2 - abs(a_out) ** 2) * w / flux - 1.0


def gamma_flat(l, z):
    """The same surface in flat space, z = w R: Gamma = 4 / |u' + i u|^2, u = z h_l^(1)(z)."""
    j, y = spherical_jn(l, z), spherical_yn(l, z)
    dj, dy = spherical_jn(l, z, derivative=True), spherical_yn(l, z, derivative=True)
    h, dh = j + 1j * y, dj + 1j * dy
    return 4.0 / np.abs(h + z * dh + 1j * z * h) ** 2


# --- grids, integrals, sums ------------------------------------------------------------------------------------------


def b_crit(R):
    return BETA if R <= 3.0 else R / math.sqrt(1.0 - 2.0 / R)


def _odd(n):
    n = int(n)
    return n + 1 - n % 2


def pieces(lp, xc):
    """The frequency grid of one l', in pieces for Simpson's rule, in units where the rise sits near xc."""
    L = lp + 0.5
    if lp <= 6:
        return [np.geomspace(xc / 400.0, 6.0 * xc, 801)]
    # below the rise Gamma falls no faster than exp(-2 L [acosh u - sqrt(1 - u^-2)]), u = xc / x (flat space)
    u_lo = brentq(lambda u: 2 * L * (math.acosh(u) - math.sqrt(1 - u**-2)) - 32.0, 1.0001, 1e4)
    a, b = xc * (1 - 4.5 / L), xc * (1 + 4.5 / L)
    lo = np.geomspace(xc / u_lo, a, _odd(max(41, 5 * L * math.log(a * u_lo / xc))))
    return [lo, np.linspace(a, b, 121), np.geomspace(b, 6.0 * xc, 61)]


def gamma_e(u, xi):
    q = np.sqrt(np.maximum(1.0 - xi * u * u, 0.0))
    return 4.0 * q / (1.0 + q) ** 2


def J_of(lp, xs_pieces, g_pieces, power, xc, xi):
    """Int_0^inf Gamma x^-power dx for one l': Simpson on the pieces, a power law below (l' <= 6), the eikonal form
    above the last point."""
    total = 0.0
    for xs, g in zip(xs_pieces, g_pieces):
        total += simpson(g * xs ** (1 - power), x=np.log(xs))
    x0, g0 = xs_pieces[0][0], g_pieces[0][0]
    if lp <= 6:
        total += g0 * x0 ** (1 - power) / (2 * lp + 3 - power)
    L = lp + 0.5
    x1 = xs_pieces[-1][-1]
    # above: Gamma_e at u = L / (b x); Int_x1^inf Gamma_e x^-p dx = (xc)^(1-p) Int_0^(xc/x1) Gamma_e(u) u^(p-2) du
    total += xc ** (1 - power) * quad(lambda u: gamma_e(u, xi) * u ** (power - 2), 0.0, xc / x1)[0]
    return total


def g_lead(k, xi):
    return quad(lambda u: gamma_e(u, xi) * u ** (2 * k), 0.0, 1.0, limit=200)[0]


def moments(J, b, xi, kmax=KMAX, lbig=LBIG, fit0=22, basis=(2 / 3, 4 / 3, 2.0)):
    """N_1..N_kmax in units M r_s^2k (flat: b = 1 and the 4^k left out by the caller), with the share of the fitted
    rest. J[k][l'] holds the integrals."""
    out, share = [1.0], [0.0]
    for k in range(1, kmax + 1):
        ls = np.arange(k + 1, lbig + 1)
        T = poly_weight(k, ls) * np.array([J[k][lp] for lp in ls])
        c0 = 2.0 * b ** (2 * k + 1) * g_lead(k, xi)
        L = ls + 0.5
        sel = ls >= fit0
        A = np.stack([L[sel] ** -p for p in basis], axis=1)
        coef = np.linalg.lstsq(A, T[sel] * L[sel] ** 2 / c0 - 1.0, rcond=None)[0]
        lt = np.arange(lbig + 1, 200001) + 0.5
        tail = c0 * lt**-2.0 * (1.0 + sum(c * lt**-p for c, p in zip(coef, basis)))
        rest = float(np.sum(tail)) + c0 / (lt[-1] + 0.5)
        total = float(np.sum(T)) + rest
        out.append(k * k / (2 * math.pi) * total)
        share.append(rest / total)
    return out, share


def _job(job):
    R, parity, lp, x = job
    return gamma_surface(lp, float(x), R, parity)[0]


RADII = (1.000005, 1.01, 1.1, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0)  # R / r_s


def compute():
    if CACHE.exists():
        data = np.load(CACHE)
        return {key: data[key] for key in data.files}
    jobs, index = [], []
    for q in RADII:
        R = 2.0 * q
        b = b_crit(R)
        for parity in ("odd", "even"):
            for lp in range(2, LBIG + 1):
                for i, xs in enumerate(pieces(lp, (lp + 0.5) / b)):
                    index.append((f"{q}_{parity}_{lp}_{i}", len(xs)))
                    jobs += [(R, parity, lp, x) for x in xs]
    print(f"{len(jobs)} values of Gamma to compute", flush=True)
    with Pool(9) as pool:
        res = pool.map(_job, jobs, chunksize=64)
    out, i = {}, 0
    for key, n in index:
        out[key] = np.array(res[i : i + n])
        i += n
    np.savez(CACHE, **out)
    return out


def table_for(q, data, parities):
    R = 2.0 * q
    b = b_crit(R)
    xi = b * b * (1.0 - 2.0 / R) / R**2
    J = {k: {} for k in range(1, KMAX + 1)}
    for lp in range(2, LBIG + 1):
        xs = pieces(lp, (lp + 0.5) / b)
        gs = [sum(data[f"{q}_{p}_{lp}_{i}"] for p in parities) / len(parities) for i in range(len(xs))]
        for k in range(1, KMAX + 1):
            if lp >= k + 1:
                J[k][lp] = J_of(lp, xs, gs, 2 * k + 2, (lp + 0.5) / b, xi)
    variants = []
    for kw in (dict(), dict(basis=(1.0, 2.0, 3.0)), dict(fit0=28), dict(lbig=34, fit0=20)):
        N, share = moments(J, b, xi, **kw)
        N = [n / 4.0**k for k, n in enumerate(N)]
        variants.append((N, share))
    return variants


if __name__ == "__main__":
    # the potentials: Chandrasekhar's pair V(+-) = +-6 f' + 36 f^2 + kappa f against Regge-Wheeler's and Zerilli's
    for l in (2, 3, 7):
        for r in (2.3, 4.0, 11.0):
            mu2 = (l - 1) * (l + 2)
            fc = lambda q: (q * q - 2 * q) / (q**3 * (mu2 * q + 6))
            dfc = (1 - 2 / r) * (fc(r * (1 + 1e-6)) - fc(r * (1 - 1e-6))) / (2e-6 * r)
            vm, vp = -6 * dfc + 36 * fc(r) ** 2 + mu2 * (mu2 + 2) * fc(r), 6 * dfc + 36 * fc(r) ** 2 + mu2 * (mu2 + 2) * fc(r)
            assert abs(vm / v_odd(l, r) - 1) < 1e-8 and abs(vp / v_even(l, r) - 1) < 1e-8
            al, dal = _alpha(l, r)
            assert abs(dal / (72 * dfc) - 1) < 1e-7 and abs(al - mu2 * (mu2 + 2) - 72 * fc(r)) < 1e-12
    print("Chandrasekhar's pair of potentials and alpha: agree with Regge-Wheeler's and Zerilli's")

    print("Gamma of a surface at R - 2 = 1e-5 against the hole (r21), odd and even; flux checks:")
    for l, x in ((2, 0.02), (2, 0.3), (3, 0.5), (10, 2.0), (30, 5.9), (40, 7.6)):
        ref = transmission2(l, x, reach=80.0, far=160.0)[0]
        go, fo = gamma_surface(l, x, 2.00001, "odd")
        ge, fe = gamma_surface(l, x, 2.00001, "even")
        g2 = gamma_surface(l, x, 2.00001, "odd", per_radian=20.0)[0]
        print(f"   l = {l:2d}, x = {x}: hole {ref:.9e};  odd/hole - 1 = {go / ref - 1:+.1e}, even/hole - 1 = {ge / ref - 1:+.1e};  steps doubled {g2 / go - 1:+.1e};  flux {fo:+.1e} {fe:+.1e}")
    print("Gamma of a surface at R = 400 M against the flat sphere at z = w R (both parities):")
    for l, z in ((2, 0.5), (2, 2.0), (3, 4.0), (8, 9.0)):
        R = 400.0
        go, ge = gamma_surface(l, z / R, R, "odd")[0], gamma_surface(l, z / R, R, "even")[0]
        print(f"   l = {l}, z = {z}: flat {gamma_flat(l, z):.6e};  odd {go:.6e}, even {ge:.6e}")

    data = compute()
    print()
    print("An absorbing surface at R, both parities averaged. N_k in M r_s^2k; R_k = N_k^2 / (N_k-1 N_k+1); N_0 = M.")
    print("  R/r_s    b/M  |       N_1        N_2        N_3        N_4 |     R_1      R_2      R_3 | spread of R_1..R_3 over the fits | rest: share of N_1, N_4")
    rows = {}
    for q in RADII:
        variants = table_for(q, data, ("odd", "even"))
        N, share = variants[0]
        Rk = ratios(N)
        spread = [max(abs(ratios(v[0])[i] - Rk[i]) for v in variants) for i in range(3)]
        rows[q] = (N, Rk)
        print(f"  {q:<8g} {b_crit(2 * q):6.3f} | " + " ".join(f"{v:10.5g}" for v in N[1:]) + " | " + " ".join(f"{v:8.5f}" for v in Rk)
              + " | " + " ".join(f"{v:.0e}" for v in spread) + f" | {share[1]:.3f} {share[4]:.3f}")
    print("  the hole (r22):        | " + " ".join(f"{v:10.5g}" for v in HOLE[1:]) + " | " + " ".join(f"{v:8.5f}" for v in ratios(HOLE)))
    print("odd parity alone (the Regge-Wheeler equation for both), and even alone:")
    for q in RADII[1:]:
        o, e = ratios(table_for(q, data, ("odd",))[0][0]), ratios(table_for(q, data, ("even",))[0][0])
        print(f"  {q:<8g} odd: " + " ".join(f"{v:8.5f}" for v in o) + "   even: " + " ".join(f"{v:8.5f}" for v in e))

    # flat space: exact Gamma, the same grids and sums; N_k = n_k c^4 R^(2k+1) / G
    J = {k: {} for k in range(1, KMAX + 3)}
    LF = 120
    for lp in range(2, LF + 1):
        xs = pieces(lp, lp + 0.5)
        gs = [gamma_flat(lp, x) for x in xs]
        for k in range(1, KMAX + 3):
            if lp >= k + 1:
                J[k][lp] = J_of(lp, xs, gs, 2 * k + 2, lp + 0.5, 1.0)
    print()
    print("The same surface in flat space (M -> 0), exact Gamma, summed to l' = 120: n_k = N_k G / (c^4 R^(2k+1))")
    flat = [moments(J, 1.0, 1.0, kmax=KMAX + 2, **{**dict(lbig=LF, fit0=60), **kw})[0] for kw in (dict(), dict(basis=(1.0, 2.0, 3.0)), dict(lbig=80, fit0=40))]
    n = flat[0]
    print("   n_1..n_6: " + "  ".join(f"{v:.6f}" for v in n[1:]))
    rk = [n[k] ** 2 / (n[k - 1] * n[k + 1]) for k in range(2, KMAX + 2)]
    print("   R_2..R_5: " + "  ".join(f"{v:.5f}" for v in rk) + "   (other fits differ by "
          + "  ".join(f"{max(abs(f[k] ** 2 / (f[k - 1] * f[k + 1]) - n[k] ** 2 / (n[k - 1] * n[k + 1])) for f in flat):.0e}" for k in range(2, KMAX + 2)) + ")")
    print(f"   R_1 = n_1^2 / n_2 x (c^2 R / G M) = {n[1] ** 2 / n[2]:.5f} c^2 R / (G M): above one for R > {n[2] / n[1] ** 2 / 2:.3f} r_s in this limit")
    print("   against the table at R = 10 r_s: n_k (R/M)^(2k+1) / 4^k = " + "  ".join(f"{n[k] * 20.0 ** (2 * k + 1) / 4.0**k:.5g}" for k in range(1, 5)))
