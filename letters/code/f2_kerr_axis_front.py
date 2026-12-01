"""Check 2: a spinning hole under an impulsive front that travels along its spin axis.

The front H = Re (x + i y)^l delta(u), u = t - z, is real, so it carries the two helicities in equal parts. Near
the pole it comes in from, psi_0 ~ rho^(l-2) e^(i l phi) delta(u): azimuthal number m = +l at both signs of the
frequency. The part at w > 0 turns with the hole (it can be amplified, 0 < w < l Omega_H); the part at w < 0 is the
mode (l', -l, |w|), turning against it. The angular functions at frequency w are the spheroidal ones at c = a w, and
the share of the mode l' is the square of its limit at the pole,

    W(l, l'; c) = 4 pi 4^(l-2) (l-2)!^2 [ lim_(theta -> 0) -2S^c_(l' l)(theta) / theta^(l-2) ]^2
                = [ Sum_j b_j sqrt(w(l, j)) ]^2,

b_j the mode's coefficients in the spin-weighted spherical harmonics, whose limits at the pole all have one sign
and squares w(l, j) / (4 pi 4^(l-2) (l-2)!^2), w(l, j) = (2j+1) prod_(i=2..l-1) [j(j+1) - i(i+1)]. At c = 0 it is
w(l, l'), the weight of the Schwarzschild sum. So, with k = l - 1 and x = M w,

    N_k / (M r_s^2k) = k^2 / (2 pi 4^k) (1/2) Sum_(+-) Sum_l' Int W(l, l'; +- a x) Gamma_(l', +-l)(x) x^(-2k-2) dx.

Only this average can be read with an impulsive front, and only it is bound by the inequality for matter: a body
that turns has no reason to obey it helicity by helicity. The two parts are printed for interest.

Gamma from gravcam.kerrmodes (Sasaki-Nakamura, flux checked both ways). The sum is direct to l' = LBIG and the rest
from a fit to the terms in powers of 1 / (l' + 1/2). At a = 0 the whole is checked against r22.

Run: .venv/bin/python letters/code/f2_kerr_axis_front.py [spins...]
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import simpson, solve_ivp
from scipy.linalg import eig_banded
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
from gravcam.kerrmodes import _cos_matrix, greybody, greybody_both, horizon_frequency, spheroidal_eigenvalue  # noqa: E402
from r22_hole_refined import poly_weight, ratios  # noqa: E402

LBIG = 40
KMAX = 4
HOLE = [1.0, 2.8430777, 20.021541, 131.44437, 851.8714]


# --- the weight at the pole ------------------------------------------------------------------------------------------


def pole_weight(l, lp, c, pad=None):
    """W(l, l'; c) for m = +l and s = -2, and the eigenvalue A. The matrix of kerrmodes, five diagonals."""
    s, m = -2, l
    pad = pad if pad is not None else int(4 * abs(c)) + 60
    n = lp - l + 1 + pad
    x = _cos_matrix(m, s, l, n + 2)
    d, e = np.diag(x).copy(), np.diag(x, 1).copy()
    ls = np.arange(l, l + n)
    band = np.zeros((3, n))
    band[2] = (ls - s) * (ls + s + 1.0) - c * c * (d[:n] ** 2 + e[:n] ** 2 + np.concatenate([[0.0], e[: n - 1] ** 2])) + 2.0 * c * s * d[:n]
    band[1, 1:] = -c * c * e[: n - 1] * (d[: n - 1] + d[1:n]) + 2.0 * c * s * e[: n - 1]
    band[0, 2:] = -c * c * e[: n - 2] * e[1 : n - 1]
    i = lp - l
    vals, vecs = eig_banded(band, select="i", select_range=(i, i))
    return float(vecs[:, 0] @ np.sqrt(poly_weight(l - 1, ls))) ** 2, float(vals[0])


def pole_weight_ode(l, lp, c):
    """The same from Teukolsky's angular equation itself, shot from both poles with the eigenvalue of kerrmodes."""
    s, m = -2, l
    A = spheroidal_eigenvalue(lp, m, c, extra=int(3 * abs(c)) + 40)
    p, q = abs(m + s), abs(m - s)

    def rhs(th, y):
        co, si = math.cos(th), math.sin(th)
        return [y[1], -co / si * y[1] - (c * c * co * co - (m + s * co) ** 2 / (si * si) - 2 * c * s * co + s + A) * y[0]]

    eps, mid = 1e-4, 1.3
    kw = dict(method="DOP853", rtol=1e-12, atol=1e-300, dense_output=True)
    north = solve_ivp(rhs, (eps, mid), [eps**p, p * eps ** (p - 1) if p else 0.0], **kw)
    south = solve_ivp(rhs, (math.pi - eps, mid), [eps**q, -q * eps ** (q - 1)], **kw)
    scale = north.y[0, -1] / south.y[0, -1]
    mismatch = abs(north.y[1, -1] - scale * south.y[1, -1]) / (abs(north.y[1, -1]) + abs(north.y[0, -1]))
    th1, th2 = np.linspace(eps, mid, 20001), np.linspace(mid, math.pi - eps, 20001)
    norm = simpson(north.sol(th1)[0] ** 2 * np.sin(th1), x=th1) + simpson((scale * south.sol(th2)[0]) ** 2 * np.sin(th2), x=th2)
    return 4 * math.pi * 4.0 ** (l - 2) * math.factorial(l - 2) ** 2 / (2 * math.pi * norm), mismatch


# --- one mode's integrals --------------------------------------------------------------------------------------------


def _centre(job):
    a, lp, m = job
    L = lp + 0.5
    return brentq(lambda x: greybody(lp, m, a, float(x)) - 0.5, 0.02, L / 1.8 + 1.0, xtol=2e-3)


def grid(lp, l, xc):
    """Pieces: (xs, uniform in ln x?)."""
    top = xc + 1.1
    if lp <= l + 3:
        return [np.geomspace(0.002, 0.02, 21), np.linspace(0.02, top, 2 * int(math.ceil((top - 0.02) / 0.008)) + 1)]
    lo = max(0.02, xc - 1.1)
    return [np.linspace(lo, top, 2 * int(math.ceil((top - lo) / 0.04)) + 1)]


XTOP = 160.0


def above(xc):
    """Above the rise Gamma = 1 and only the weight moves: one grid per mode, all ending at XTOP, steps of 1.7 per
    cent. Past c = a x of twenty or so a mode can change place with its neighbour abruptly (the two poles' wells);
    the sum over modes is what counts, and it is smooth."""
    n = int(math.log(XTOP / (xc + 1.1)) / 0.017)
    return np.geomspace(xc + 1.1, XTOP, n + 1 - n % 2)


def _gamma(job):
    a, lp, m, x = job
    return greybody(lp, m, a, float(x))


def _weight(job):
    l, lp, c = job
    return pole_weight(l, lp, float(c))[0]


def integral(pieces_x, pieces_g, pieces_w, xa, wa, power):
    total = 0.0
    for i, (xs, g, w) in enumerate(zip(pieces_x, pieces_g, pieces_w)):
        if len(pieces_x) == 2 and i == 0:
            total += simpson(w * g * xs ** (1 - power), x=np.log(xs))
        else:
            total += simpson(w * g * xs**-power, x=xs)
    total += simpson(wa * xa ** (1 - power), x=np.log(xa))
    # past XTOP: the weight held at its last value; for all modes together this is under 1e-5 of N_k
    total += wa[-1] * xa[-1] ** (1 - power) / (power - 1)
    return total


def run(a, pool):
    cache = HERE / f"f2_kerr_{a}.npz"
    if cache.exists():
        d = np.load(cache)
        return {key: d[key] for key in d.files}
    modes = [(lp, m) for l in range(2, KMAX + 2) for m in (l, -l) for lp in range(l, LBIG + 1)]
    centres = pool.map(_centre, [(a, lp, m) for lp, m in modes], chunksize=4)
    out, gjobs, wjobs, index = {}, [], [], []
    for (lp, m), xc in zip(modes, centres):
        l, sg = abs(m), (1 if m > 0 else -1)
        out[f"c_{lp}_{m}"] = np.array(xc)
        for i, xs in enumerate(grid(lp, l, xc)):
            index.append((f"{lp}_{m}_{i}", len(xs)))
            gjobs += [(a, lp, m, x) for x in xs]
            wjobs += [(l, lp, sg * a * x) for x in xs]
        xa = above(xc)
        index.append((f"{lp}_{m}_a", len(xa)))
        gjobs += [None] * len(xa)
        wjobs += [(l, lp, sg * a * x) for x in xa]
    real = [j for j in gjobs if j is not None]
    print(f"   a = {a}: {len(real)} values of Gamma, {len(wjobs)} weights", flush=True)
    gs = iter(pool.map(_gamma, real, chunksize=32))
    ws = pool.map(_weight, wjobs, chunksize=256)
    i = 0
    for key, n in index:
        out["w" + key] = np.array(ws[i : i + n])
        if not key.endswith("_a"):
            out["g" + key] = np.array([next(gs) for _ in range(n)])
        i += n
    np.savez(cache, **out)
    return out


def terms(a, d):
    """T[k][sign] = array over l' = k+1..LBIG of the weighted integrals."""
    T = {}
    for k in range(1, KMAX + 1):
        l = k + 1
        for sg in (1, -1):
            m = sg * l
            vals = []
            for lp in range(l, LBIG + 1):
                xc = float(d[f"c_{lp}_{m}"])
                px = grid(lp, l, xc)
                pg = [d[f"g{lp}_{m}_{i}"] for i in range(len(px))]
                pw = [d[f"w{lp}_{m}_{i}"] for i in range(len(px))]
                vals.append(integral(px, pg, pw, above(xc), d[f"w{lp}_{m}_a"], 2 * k + 2))
            T[k, sg] = np.array(vals)
    return T


def summed(Tk, k, lbig=LBIG, fit0=22, degree=3, odd=True):
    """Sum over l' of the terms Tk (from l' = k+1), the rest fitted: T L^2 = c0 + c1 / L + ... (or even powers only)."""
    ls = np.arange(k + 1, lbig + 1)
    Tk = Tk[: len(ls)]
    L = ls + 0.5
    sel = ls >= fit0
    powers = list(range(degree + 1)) if odd else [2 * i for i in range(degree + 1)]
    A = np.stack([L[sel] ** -float(p) for p in powers], axis=1)
    coef = np.linalg.lstsq(A, Tk[sel] * L[sel] ** 2, rcond=None)[0]
    lt = np.arange(lbig + 1, 200001) + 0.5
    tail = lt**-2.0 * sum(c * lt ** -float(p) for c, p in zip(coef, powers))
    rest = float(np.sum(tail)) + coef[0] / (lt[-1] + 0.5)
    return float(np.sum(Tk)) + rest, rest, coef[0]


def moments(T, which, **kw):
    """N_0..N_KMAX for 'both' (the front), +1 (with the hole) or -1 (against it)."""
    N = [1.0]
    for k in range(1, KMAX + 1):
        Tk = 0.5 * (T[k, 1] + T[k, -1]) if which == "both" else T[k, which]
        N.append(k * k / (2 * math.pi * 4.0**k) * summed(Tk, k, **kw)[0])
    return N


VARIANTS = (dict(), dict(degree=2, odd=False), dict(fit0=28), dict(lbig=34, fit0=20), dict(degree=4, fit0=18))

if __name__ == "__main__":
    spins = [float(s) for s in sys.argv[1:]] or [0.0, 0.5, 0.7, 0.9, 0.99]

    print("The weight at the pole, from the matrix and from the equation itself (m = +l):")
    for l, lp, c in ((2, 2, 0.8), (2, 2, -0.8), (2, 4, 3.0), (2, 4, -3.0), (3, 3, 1.5), (3, 6, -2.5), (4, 5, 2.0), (5, 5, -1.2), (5, 9, 4.0)):
        wm, A = pole_weight(l, lp, c)
        wo, mis = pole_weight_ode(l, lp, c)
        w0 = float(poly_weight(l - 1, lp))
        big = pole_weight(l, lp, c, pad=2 * (int(3 * abs(c)) + 30))[0]
        same = abs(A - spheroidal_eigenvalue(lp, -l, -c, extra=60))  # A_(l, m)(c) = A_(l, -m)(-c)
        print(f"   l = {l}, l' = {lp}, c = {c:+.1f}: W / w = {wm / w0:.8f} (matrix), {wo / w0:.8f} (equation; mismatch at the join {mis:.0e});"
              f"  larger basis {big / wm - 1:+.0e};  eigenvalue against kerrmodes' (l', -l, -c): {same:.0e}")

    print("Gamma at a = 0 against r21, and the two flux routes at a = 0.9:")
    from r21_transmission_refined import transmission2
    for lp, m, x in ((2, 2, 0.3), (10, 3, 2.0), (30, 5, 5.9), (40, -4, 7.6)):
        ref = transmission2(lp, x, reach=80.0, far=160.0)[0]
        h, inf = greybody_both(lp, m, 0.9, x)
        print(f"   l' = {lp}, m = {m}, x = {x}: a = 0: {greybody(lp, m, 0.0, x) / ref - 1:+.1e};  a = 0.9: Gamma = {h:.8e}, horizon - infinity = {h - inf:+.1e}")

    with Pool(9) as pool:
        results = {a: run(a, pool) for a in spins}

    print()
    print("N_k of the front (both helicities) in M r_s^2k, and R_k = N_k^2 / (N_k-1 N_k+1); in brackets the spread over five ways of fitting the rest")
    for a in spins:
        T = terms(a, results[a])
        N = moments(T, "both")
        Rk = ratios(N)
        alts = [moments(T, "both", **kw) for kw in VARIANTS[1:]]
        spread = [max(abs(ratios(v)[i] - Rk[i]) for v in alts) for i in range(3)]
        nspread = [max(abs(v[k] / N[k] - 1) for v in alts) for k in range(1, 5)]
        print(f"a/M = {a}:  N_1..N_4 = " + "  ".join(f"{v:.6g}" for v in N[1:]) + "   (" + " ".join(f"{v:.0e}" for v in nspread) + ")")
        print("      R_1..R_3 = " + "  ".join(f"{v:.5f}" for v in Rk) + "   (" + " ".join(f"{v:.0e}" for v in spread) + ")"
              + f"   l Omega_H for l = 2: {2 * horizon_frequency(a):.4f}")
        if a == 0.0:
            print("      against r22: N / N_hole - 1 = " + "  ".join(f"{N[k] / HOLE[k] - 1:+.1e}" for k in range(1, 5)) + ";  R - R_hole = " + "  ".join(f"{x - y:+.1e}" for x, y in zip(Rk, ratios(HOLE))))
        for sg, name in ((1, "with the hole"), (-1, "against it")):
            Ns = moments(T, sg)
            print(f"      {name:14s}: N_1..N_4 = " + "  ".join(f"{v:.6g}" for v in Ns[1:]) + ";  share of the fitted rest in N_1, N_4: "
                  + f"{summed(T[1, sg], 1)[1] / summed(T[1, sg], 1)[0]:.3f} {summed(T[4, sg], 4)[1] / summed(T[4, sg], 4)[0]:.3f}")
