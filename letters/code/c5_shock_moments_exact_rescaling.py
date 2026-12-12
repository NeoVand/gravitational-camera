"""r14: two checks for the revised paper C "How much of a stress tensor its null energies determine".

A. The energy a stationary body absorbs from the shock of a massless particle that passes at the transverse
   position b outside it is  (8 G^2 p^2 / c^6) F(b),  F(b) = int N(x) / |x - b|^2 d^2x.
   Claim: F(b) = sum_{m,n>=0} M_mn b^-(m+1) conj(b)^-(n+1),  M_mn = int N zeta^m conj(zeta)^n d^2x,
   so that F on the outside of the body gives every moment of N.  Tested for an N without symmetry, and the
   moments are recovered from values of F alone by a least-squares fit.

B. An exact conformal rescaling.  For g~ = e^{2 sigma} g and a null geodesic of g with affine parameter lam,
       int G~(k~,k~) dlam~ = int e^{-2 sigma} G(k,k) dlam - 2 int ((e^{-sigma})')^2 dlam ,
   where k~ = e^{-2 sigma} k is affine for g~ and the prime is d/dlam, provided sigma' vanishes at both ends.
   B1. Flat background, sigma without symmetry: the Ricci tensor of e^{2 sigma} eta is computed from its
       Christoffel symbols by finite differences (no use of the conformal formula) and integrated along lines.
   B2. Schwarzschild background, sigma(r) constant inside r = 10 M and zero outside r = 20 M: the Einstein tensor
       of the rescaled metric from the general static spherical formula, integrated along a radial null ray.
   B3. The same rescaled metric: area of the horizon and surface gravity per unit time at infinity.

Run:  python letters/code/c5_shock_moments_exact_rescaling.py
"""
import numpy as np
import mpmath as mp
from scipy import integrate

rng = np.random.default_rng(7)


# ------------------------------------------------------------------------------------------------ A
def part_a():
    print("A. moments of the null energy from the shocks of massless particles")
    # N on the unit disc, without symmetry, vanishing at the edge
    def N(x, y):
        r2 = x * x + y * y
        return np.where(r2 < 1, (1 - r2) ** 2 * (1 + 0.6 * x - 0.4 * y + 0.5 * x * y + 0.3 * x * x), 0.0)

    # quadrature on the disc: Gauss-Legendre in r, uniform in angle
    nr, nt = 80, 256
    xr, wr = np.polynomial.legendre.leggauss(nr)
    r = 0.5 * (xr + 1)
    w_r = 0.5 * wr * r
    th = 2 * np.pi * np.arange(nt) / nt
    R, TH = np.meshgrid(r, th, indexing="ij")
    X, Y = R * np.cos(TH), R * np.sin(TH)
    Wq = np.outer(w_r, np.full(nt, 2 * np.pi / nt))
    Z = X + 1j * Y
    Nv = N(X, Y)

    def F(b):
        return float(np.sum(Wq * Nv / np.abs(Z - b) ** 2))

    def M(m, n):
        return np.sum(Wq * Nv * Z**m * np.conj(Z) ** n)

    worst = 0.0
    for b in (1.6 + 0.3j, -0.4 + 2.2j, 2.5 - 1.7j, -3.0 - 0.5j):
        series = sum(M(m, n) * b ** (-(m + 1)) * np.conj(b) ** (-(n + 1)) for m in range(60) for n in range(60))
        worst = max(worst, abs(F(b) - series.real) / F(b), abs(series.imag) / F(b))
    print(f"   F(b) against the moment series, four positions: largest relative difference {worst:.1e}")

    # recover the low moments from F alone: fit sum_{m+n<=L} c_mn b^-(m+1) conj(b)^-(n+1) on |b| in [4, 8]
    L = 7
    idx = [(m, n) for m in range(L + 1) for n in range(L + 1 - m)]
    pts = []
    for rad in np.linspace(4.0, 8.0, 9):
        for k in range(40):
            pts.append(rad * np.exp(2j * np.pi * (k + 0.37 * rad) / 40))
    pts = np.array(pts)
    A = np.array([[b ** (-(m + 1)) * np.conj(b) ** (-(n + 1)) for (m, n) in idx] for b in pts])
    # real unknowns: Re and Im of c_mn; F is real
    Areal = np.hstack([A.real, -A.imag])
    rhs = np.array([F(b) for b in pts])
    sol, *_ = np.linalg.lstsq(Areal, rhs, rcond=None)
    c = sol[: len(idx)] + 1j * sol[len(idx):]
    # only the Hermitian combination enters a real F: compare c_mn + conj(c_nm) with M_mn + conj(M_nm) = 2 M_mn
    err = 0.0
    lookup = {mn: c[i] for i, mn in enumerate(idx)}
    for (m, n) in idx:
        if m + n <= 3:
            got = 0.5 * (lookup[(m, n)] + np.conj(lookup[(n, m)]))
            err = max(err, abs(got - M(m, n)))
    print(f"   moments with m+n <= 3 recovered from F alone (360 positions): largest error {err:.1e}"
          f"   (M_00 = {M(0, 0).real:.6f})")


# ------------------------------------------------------------------------------------------------ B1
def sigma_flat(x):
    t, X, Y, Zc = x
    r2 = X * X + Y * Y + Zc * Zc
    if r2 >= 1:
        return 0.0
    return 0.3 * (1 - r2) ** 4 * (1 + 0.5 * X - 0.3 * Y * Zc + 0.4 * Zc)


ETA = np.diag([-1.0, 1.0, 1.0, 1.0])


def grad(fn, x, h=1e-4):
    g = np.zeros(4)
    for a in range(4):
        e = np.zeros(4)
        e[a] = h
        g[a] = (fn(x - 2 * e) - 8 * fn(x - e) + 8 * fn(x + e) - fn(x + 2 * e)) / (12 * h)
    return g


def christoffel(x):
    """Gamma^a_bc of e^{2 sigma} eta, from the metric itself by finite differences."""
    h = 1e-4

    def metric(y):
        return np.exp(2 * sigma_flat(y)) * ETA

    dg = np.zeros((4, 4, 4))  # dg[c, a, b] = d_c g_ab
    for c in range(4):
        e = np.zeros(4)
        e[c] = h
        dg[c] = (metric(x - 2 * e) - 8 * metric(x - e) + 8 * metric(x + e) - metric(x + 2 * e)) / (12 * h)
    ginv = np.linalg.inv(metric(x))
    G = np.zeros((4, 4, 4))
    for a in range(4):
        for b in range(4):
            for c in range(4):
                G[a, b, c] = 0.5 * sum(ginv[a, d] * (dg[b, d, c] + dg[c, d, b] - dg[d, b, c]) for d in range(4))
    return G


def ricci(x):
    h = 2e-3
    dG = np.zeros((4, 4, 4, 4))  # dG[e, a, b, c] = d_e Gamma^a_bc
    for e_ in range(4):
        e = np.zeros(4)
        e[e_] = h
        dG[e_] = (christoffel(x - 2 * e) - 8 * christoffel(x - e) + 8 * christoffel(x + e)
                  - christoffel(x + 2 * e)) / (12 * h)
    G = christoffel(x)
    Ric = np.zeros((4, 4))
    for b in range(4):
        for d in range(4):
            Ric[b, d] = (sum(dG[a, a, b, d] for a in range(4)) - sum(dG[d, a, b, a] for a in range(4))
                         + sum(G[a, a, e_] * G[e_, b, d] for a in range(4) for e_ in range(4))
                         - sum(G[a, d, e_] * G[e_, b, a] for a in range(4) for e_ in range(4)))
    return Ric


def part_b1():
    print("B1. flat background: averaged null energy of e^{2 sigma} eta against -2 int ((e^-sigma)')^2")
    xg, wg = np.polynomial.legendre.leggauss(48)
    for trial in range(3):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        k = np.array([1.0, *n])
        y = rng.uniform(-0.35, 0.35, size=3)
        y -= n * (y @ n)  # closest point of the line to the origin
        Lh = np.sqrt(1 - y @ y)
        lam = Lh * xg
        lhs = 0.0
        rhs = 0.0
        for l, w in zip(lam, wg):
            x = np.array([l, *(y + l * n)])
            s = sigma_flat(x)
            Ric = ricci(x)
            # k~ = e^{-2 sigma} k, dlam~ = e^{2 sigma} dlam;  G~(k,k) = R~(k,k) for null k
            lhs += Lh * w * np.exp(-2 * s) * (k @ Ric @ k)
            ds = grad(sigma_flat, x) @ k
            rhs += Lh * w * (-2) * (np.exp(-s) * ds) ** 2
        print(f"   line {trial + 1}: lhs = {lhs:+.9f}   rhs = {rhs:+.9f}   difference {abs(lhs - rhs):.1e}")


# ------------------------------------------------------------------------------------------------ B2, B3
def einstein_mixed(alpha, beta, R, r):
    """G^t_t, G^r_r of ds^2 = -e^{2 alpha} dt^2 + e^{2 beta} dr^2 + R^2 dOmega^2 (as in r13)."""
    d = lambda fn, n=1: mp.diff(fn, r, n)
    al1, be1 = d(alpha), d(beta)
    R0, R1, R2 = R(r), d(R), d(R, 2)
    e = mp.e ** (-2 * beta(r))
    gtt = -(1 / R0**2 - e * (2 * R2 / R0 - 2 * be1 * R1 / R0 + R1**2 / R0**2))
    grr = -1 / R0**2 + e * (R1**2 / R0**2 + 2 * al1 * R1 / R0)
    return gtt, grr


def part_b2():
    mp.mp.dps = 25
    M, a, b = mp.mpf(1), mp.mpf(10), mp.mpf(20)
    s_h = mp.mpf("0.2")  # not small: the statement is exact

    def sigma(r):
        if r <= a:
            return s_h
        if r >= b:
            return mp.mpf(0)
        x = (r - a) / (b - a)
        return s_h * (1 - x**3 * (10 - 15 * x + 6 * x**2))  # smooth step, zero first and second derivative at ends

    f = lambda r: 1 - 2 * M / r
    alpha = lambda r: sigma(r) + mp.log(f(r)) / 2
    beta = lambda r: sigma(r) - mp.log(f(r)) / 2
    Rr = lambda r: mp.e ** sigma(r) * r

    # radial null ray of Schwarzschild: k^t = 1/f, k^r = 1, r affine.  g~(k,k) components: g~_tt = -e^{2s} f,
    # g~_rr = e^{2s}/f, so G~(k,k) = (e^{2s}/f)(G~^r_r - G~^t_t), and with k~ = e^{-2s} k, dlam~ = e^{2s} dr:
    def integrand(r):
        gtt, grr = einstein_mixed(alpha, beta, Rr, r)
        return (grr - gtt) / f(r)

    lhs = mp.quad(integrand, mp.linspace(a, b, 9))
    rhs = -2 * mp.quad(lambda r: mp.diff(lambda x: mp.e ** (-sigma(x)), r) ** 2, mp.linspace(a, b, 9))
    print("B2. Schwarzschild background, sigma = 0.2 inside r = 10 M, zero outside r = 20 M, radial null ray")
    print(f"   int G~(k~,k~) dlam~ = {mp.nstr(lhs, 14)}   -2 int ((e^-sigma)')^2 dr = {mp.nstr(rhs, 14)}"
          f"   difference {mp.nstr(abs(lhs - rhs), 3)}")

    # B3: horizon area and surface gravity of the rescaled metric
    area_ratio = mp.e ** (2 * sigma(2 * M))
    # kappa^2 = -(1/2) nabla_a xi_b nabla^a xi^b = (alpha')^2 e^{2 alpha - 2 beta} for xi = d/dt
    r0 = 2 * M * (1 + mp.mpf(10) ** -12)
    kappa = mp.diff(alpha, r0) * mp.e ** (alpha(r0) - beta(r0))
    print("B3. the same metric: area of the horizon / area without rescaling ="
          f" {mp.nstr(area_ratio, 12)} = e^(2 sigma_H);  kappa = {mp.nstr(kappa, 12)} (1/(4M) = 0.25)")
    gtt, grr = einstein_mixed(alpha, beta, Rr, mp.mpf(5))
    gtt2, grr2 = einstein_mixed(alpha, beta, Rr, mp.mpf(30))
    print(f"   Einstein tensor in the cavity (r = 5 M) and outside (r = 30 M): {mp.nstr(abs(gtt) + abs(grr), 3)},"
          f" {mp.nstr(abs(gtt2) + abs(grr2), 3)}")


if __name__ == "__main__":
    part_a()
    part_b1()
    part_b2()
