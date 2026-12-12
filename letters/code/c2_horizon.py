#!/usr/bin/env python3
"""
c2_horizon.py  (3 December 2026)
The two layers of the shell theorem at a horizon.  G = c = 1, Schwarzschild with M = 1, ingoing
Eddington-Finkelstein coordinates x = (v, r, th, ph):  ds^2 = -f dv^2 + 2 dv dr + r^2 dOmega^2.

    I[Om]_{mu nu} = (nabla_mu nabla_nu - g_{mu nu} Box) Om        (improvement term, vacuum background)

A  local identities at four points (one on the horizon): hand Christoffels against numerical ones;
   conservation of I; Killing current of I = divergence of  B = xi ^ dOm + Om d xi
B  null rays that escape:  int I_kk d lambda = 0,  first moment = 0
C  null rays that enter:   int I_kk d lambda = k.grad Om at the horizon
D  the horizon: I(xi, xi) = Om_vv - kappa Om_v; energy through it when Om is switched on = -kappa * Om;
   Killing energy outside of the static Om = +kappa * (horizon integral of Om)
E  Einstein tensor of e^{2 sigma} g, numerically, against the conformal identity (nonlinear)
F  stationary state with a flux: Om = a (v - r - 2M ln(r/2M)); L = 4 pi a M; drift of the Misner-Sharp mass
   of (1 - 8 pi Om) g; static frame formulas used to show it is not radiation
G  flat space: first moment of the null energy of I on a Rindler generator = Om on the cut

Run:  python letters/code/c2_horizon.py
"""
import math
import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp

mp.mp.dps = 30
M = mp.mpf(1)
KAP = 1 / (4 * M)
PI = mp.pi


def f(r):
    return 1 - 2 * M / r


def fp(r):
    return 2 * M / r**2


# ---------------------------------------------------------------- geometry (Eddington-Finkelstein)
def g_EF(x):
    v, r, th, ph = x
    g = mp.zeros(4)
    g[0, 0] = -f(r)
    g[0, 1] = g[1, 0] = 1
    g[2, 2] = r**2
    g[3, 3] = (r * mp.sin(th))**2
    return g


def gi_EF(x):
    v, r, th, ph = x
    gi = mp.zeros(4)
    gi[0, 1] = gi[1, 0] = 1
    gi[1, 1] = f(r)
    gi[2, 2] = 1 / r**2
    gi[3, 3] = 1 / (r * mp.sin(th))**2
    return gi


def gam_EF(x):
    v, r, th, ph = x
    G = [[[mp.mpf(0)] * 4 for _ in range(4)] for _ in range(4)]
    s, c = mp.sin(th), mp.cos(th)
    G[0][0][0] = fp(r) / 2
    G[0][2][2] = -r
    G[0][3][3] = -r * s * s
    G[1][0][0] = f(r) * fp(r) / 2
    G[1][0][1] = G[1][1][0] = -fp(r) / 2
    G[1][2][2] = -r * f(r)
    G[1][3][3] = -r * f(r) * s * s
    G[2][1][2] = G[2][2][1] = 1 / r
    G[2][3][3] = -s * c
    G[3][1][3] = G[3][3][1] = 1 / r
    G[3][2][3] = G[3][3][2] = c / s
    return G


def put(x, i, s):
    y = list(x)
    y[i] = s
    return y


def d1(fun, x, i):
    return mp.diff(lambda s: fun(put(x, i, s)), x[i])


def d2(fun, x, i, j):
    if i == j:
        return mp.diff(lambda s: fun(put(x, i, s)), x[i], 2)
    return mp.diff(lambda s, t: fun(put(put(x, i, s), j, t)), (x[i], x[j]), (1, 1))


def gam_num(gfun, x):
    g = gfun(x)
    gi = g**-1
    dg = [[[d1(lambda y, a=a, b=b: gfun(y)[a, b], x, c) for b in range(4)] for a in range(4)] for c in range(4)]
    return [[[sum(gi[l, s] * (dg[m][s][n] + dg[n][s][m] - dg[s][m][n]) for s in range(4)) / 2
              for n in range(4)] for m in range(4)] for l in range(4)]


def hessian(Om, x, Gam):
    dO = [d1(Om, x, a) for a in range(4)]
    H = mp.zeros(4)
    for a in range(4):
        for b in range(a, 4):
            H[a, b] = H[b, a] = d2(Om, x, a, b) - sum(Gam[c][a][b] * dO[c] for c in range(4))
    return H, dO


def improvement(Om, x):
    """I_{mu nu}, Box Om, Hessian, gradient."""
    g, gi, Gam = g_EF(x), gi_EF(x), gam_EF(x)
    H, dO = hessian(Om, x, Gam)
    box = sum(gi[a, b] * H[a, b] for a in range(4) for b in range(4))
    return H - box * g, box, H, dO


def div_improvement(Om, x):
    I0 = improvement(Om, x)[0]
    gi, Gam = gi_EF(x), gam_EF(x)
    cache = {}

    def Iat(y):
        key = tuple(mp.nstr(c, 120) for c in y) + (mp.mp.prec,)
        if key not in cache:
            cache[key] = improvement(Om, y)[0]
        return cache[key]

    dI = [mp.zeros(4) for _ in range(4)]
    for al in range(4):
        for m in range(4):
            for n in range(m, 4):
                dI[al][m, n] = dI[al][n, m] = mp.diff(lambda s: Iat(put(x, al, s))[m, n], x[al])
    out = []
    for n in range(4):
        tot = mp.mpf(0)
        for m in range(4):
            for al in range(4):
                if gi[m, al] == 0:
                    continue
                tot += gi[m, al] * (dI[al][m, n] - sum(Gam[l][al][m] * I0[l, n] + Gam[l][al][n] * I0[m, l]
                                                       for l in range(4)))
        out.append(tot)
    return out, I0


def B_up(Om, x):
    """B^{mu nu} for xi = d/dv:  B_{ab} = xi_a d_b Om - xi_b d_a Om + Om nabla_a xi_b."""
    g, gi, Gam = g_EF(x), gi_EF(x), gam_EF(x)
    xi = [g[a, 0] for a in range(4)]
    dO = [d1(Om, x, a) for a in range(4)]
    O = Om(x)
    Bl = mp.zeros(4)
    for a in range(4):
        for b in range(4):
            dxi = d1(lambda y, b=b: g_EF(y)[b, 0], x, a) - sum(Gam[l][a][b] * xi[l] for l in range(4))
            Bl[a, b] = xi[a] * dO[b] - xi[b] * dO[a] + O * dxi
    return gi * Bl * gi


def sqrtg(x):
    return x[1]**2 * mp.sin(x[2])


def div_B(Om, x):
    return [sum(mp.diff(lambda s, m=m, n=n: sqrtg(put(x, m, s)) * B_up(Om, put(x, m, s))[m, n], x[m])
                for m in range(4)) / sqrtg(x) for n in range(4)]


def mx(vals):
    return max(abs(v) for v in vals)


def e(x, n=3):
    return mp.nstr(x, n)


# ---------------------------------------------------------------- A: local identities
def Om_gen(x):
    v, r, th, ph = x
    return ((1 + mp.mpf('0.5') * mp.tanh(mp.mpf('0.3') * v)) * mp.exp(-((r - 4) / 2)**2)
            * (1 + mp.mpf('0.3') * mp.cos(th) + mp.mpf('0.2') * mp.sin(th) * mp.cos(ph))
            + mp.mpf('0.1') * mp.sin(mp.mpf('0.2') * v + r) * mp.cos(th)**2)


print("A. Local identities for a generic Om(v, r, th, ph) on Schwarzschild (M = 1)")
pts = [[mp.mpf('0.7'), mp.mpf('3.1'), mp.mpf('1.1'), mp.mpf('0.4')],
       [mp.mpf('-2.0'), mp.mpf('2.0'), mp.mpf('0.8'), mp.mpf('2.0')],
       [mp.mpf('1.3'), mp.mpf('7.5'), mp.mpf('2.0'), mp.mpf('5.0')],
       [mp.mpf('0.2'), mp.mpf('2.4'), mp.mpf('1.4'), mp.mpf('1.0')]]
for x in pts:
    Gh, Gn = gam_EF(x), gam_num(g_EF, x)
    dG = mx([Gh[l][m][n] - Gn[l][m][n] for l in range(4) for m in range(4) for n in range(4)])
    div, I0 = div_improvement(Om_gen, x)
    gi = gi_EF(x)
    J = [sum(gi[n, a] * I0[a, 0] for a in range(4)) for n in range(4)]       # I^nu_mu xi^mu
    dB = div_B(Om_gen, x)
    scale = mx([I0[a, b] for a in range(4) for b in range(4)])
    print(f"  r = {e(x[1])}: Christoffels {e(dG)};  max|I| {e(scale)};  |div I| {e(mx(div))};"
          f"  |I.xi - div B| {e(mx([J[n] - dB[n] for n in range(4)]))}  (|I.xi| {e(mx(J))})")


# ---------------------------------------------------------------- B, C: null rays (float)
def ff(r):
    return 1 - 2.0 / r


def ffp(r):
    return 2.0 / r**2


class Prod:
    """Om(v, r, ph) = A(v) B(r) C(ph) on the equatorial plane, with its derivatives."""

    def __init__(self, r0, w):
        self.r0, self.w = r0, w

    def parts(self, v, r, ph):
        A, A1, A2 = 1 + 0.3 * math.sin(0.2 * v), 0.06 * math.cos(0.2 * v), -0.012 * math.sin(0.2 * v)
        z = (r - self.r0) / self.w
        B = math.exp(-z * z / 2)
        B1, B2 = -z / self.w * B, (z * z - 1) / self.w**2 * B
        C, C1, C2 = 1 + 0.4 * math.cos(ph - 0.3), -0.4 * math.sin(ph - 0.3), -0.4 * math.cos(ph - 0.3)
        return A, A1, A2, B, B1, B2, C, C1, C2

    def Ikk(self, v, r, ph, kv, kr, kp):
        A, A1, A2, B, B1, B2, C, C1, C2 = self.parts(v, r, ph)
        fr, fpr = ff(r), ffp(r)
        Ov, Or, Op = A1 * B * C, A * B1 * C, A * B * C1
        Hvv = A2 * B * C - fpr / 2 * Ov - fr * fpr / 2 * Or
        Hvr = A1 * B1 * C + fpr / 2 * Or
        Hrr = A * B2 * C
        Hvp = A1 * B * C1
        Hrp = A * B1 * C1 - Op / r
        Hpp = A * B * C2 + r * Ov + r * fr * Or
        return (kv * kv * Hvv + 2 * kv * kr * Hvr + kr * kr * Hrr + 2 * kv * kp * Hvp
                + 2 * kr * kp * Hrp + kp * kp * Hpp)

    def dOm(self, v, r, ph, kv, kr, kp):
        A, A1, A2, B, B1, B2, C, C1, C2 = self.parts(v, r, ph)
        return kv * A1 * B * C + kr * A * B1 * C + kp * A * B * C1


def ray(Om, b, v0, r0=40.0, E=1.0):
    """Null geodesic in the equatorial plane from r0 inward; H = p_v p_r + f p_r^2/2 + p_ph^2/2r^2."""
    L = b * E

    def rhs(lam, y):
        v, r, ph, pr = y[:4]
        fr = ff(r)
        kv, kr, kp = pr, -E + fr * pr, L / r**2
        I = Om.Ikk(v, r, ph, kv, kr, kp)
        return [kv, kr, kp, -0.5 * ffp(r) * pr * pr + L * L / r**3, I, lam * I, abs(I)]

    def out(lam, y):
        return y[1] - r0
    out.terminal, out.direction = True, 1

    def hor(lam, y):
        return y[1] - 2.0
    hor.terminal, hor.direction = True, -1

    pr0 = (E - math.sqrt(E * E - ff(r0) * L * L / r0**2)) / ff(r0)
    sol = solve_ivp(rhs, [0, 400], [v0, r0, 0.0, pr0, 0, 0, 0], method='DOP853', rtol=1e-12, atol=1e-14,
                    events=[out, hor])
    y = sol.y[:, -1]
    v, r, ph, pr = y[:4]
    k = (pr, -E + ff(r) * pr, L / r**2)
    return dict(escaped=len(sol.t_events[0]) > 0, r=r, n0=y[4], n1=y[5], na=y[6], lam=sol.t[-1],
                dOm=Om.dOm(v, r, ph, *k), rmin=sol.y[1].min())


print("\nB. Null rays that escape (critical impact parameter 5.196): Om = A(v) exp(-(r-6)^2/2) C(ph)")
shell = Prod(6.0, 1.0)
for b in (5.3, 6.0, 8.0):
    for v0 in (0.0, 7.0):
        s = ray(shell, b, v0)
        print(f"  b = {b}, v0 = {v0}: r_min {s['rmin']:.3f}; int I_kk {s['n0']:+.2e}; first moment {s['n1']:+.2e};"
              f" int |I_kk| {s['na']:.3f}; first moment of |I_kk| about {s['na'] * s['lam'] / 2:.1f}")

print("\nC. Null rays that enter: Om = A(v) exp(-(r-3)^2/4.5) C(ph), which is 0.80 A C on the horizon")
wide = Prod(3.0, 1.5)
for b in (0.0, 3.0, 5.0):
    s = ray(wide, b, 2.0)
    print(f"  b = {b}: ends at r = {s['r']:.6f}; int I_kk {s['n0']:+.10f}; k.grad Om there {s['dOm']:+.10f};"
          f" difference {s['n0'] - s['dOm']:+.1e}")


# ---------------------------------------------------------------- D: the horizon
mp.mp.dps = 20


def W_stat(x):
    v, r, th, ph = x
    return (mp.exp(-((r - 3) / mp.mpf('1.5'))**2 / 2)
            * (1 + mp.mpf('0.3') * mp.cos(th) + mp.mpf('0.2') * mp.sin(th) * mp.cos(ph)))


def Om_on(x):
    return (1 + mp.tanh(x[0] / 3)) / 2 * W_stat(x)


print("\nD. The horizon (r = 2M, kappa = 1/4)")
xH = [mp.mpf('0.4'), mp.mpf(2), mp.mpf('1.1'), mp.mpf('0.7')]
Ivv = improvement(Om_on, xH)[0][0, 0]
form = d2(Om_on, xH, 0, 0) - KAP * d1(Om_on, xH, 0)
print(f"  I(xi, xi) from the tensor {e(Ivv, 15)};  Om_vv - kappa Om_v {e(form, 15)};  difference {e(Ivv - form)}")

gl_x, gl_w = np.polynomial.legendre.leggauss(160)
vs = [mp.mpf(float(40 * t)) for t in gl_x]
mu_x, mu_w = np.polynomial.legendre.leggauss(4)
phis = [2 * math.pi * k / 4 for k in range(4)]


def through_horizon(th, ph):
    return sum(mp.mpf(float(40 * w)) * improvement(Om_on, [v, mp.mpf(2), th, ph])[0][0, 0]
               for v, w in zip(vs, gl_w))


for th, ph in ((mp.mpf('1.1'), mp.mpf('0.7')), (mp.mpf('2.0'), mp.mpf('4.0'))):
    got = through_horizon(th, ph)
    want = -KAP * W_stat([0, mp.mpf(2), th, ph])
    print(f"  switch-on, generator at ({e(th)}, {e(ph)}): int I(xi,xi) dv = {e(got, 12)};"
          f"  -kappa * Om = {e(want, 12)};  difference {e(got - want)}")

dM = mp.mpf(0)
hor_int = mp.mpf(0)
for mu, wm in zip(mu_x, mu_w):
    th = mp.acos(mp.mpf(float(mu)))
    for ph in phis:
        wt = mp.mpf(float(wm)) * 2 * PI / 4 * 4          # dA = r^2 d mu d ph, r = 2
        dM += wt * through_horizon(th, mp.mpf(ph))
        hor_int += wt * W_stat([0, mp.mpf(2), th, mp.mpf(ph)])
print(f"  energy into the hole over the whole horizon: {e(dM, 12)};  -kappa * (horizon integral of Om) = "
      f"{e(-KAP * hor_int, 12)}")

rg_x, rg_w = np.polynomial.legendre.leggauss(90)
E_out = mp.mpf(0)
for t, w in zip(rg_x, rg_w):
    r = mp.mpf(float(11 + 9 * t))                          # r in [2, 20]
    for mu, wm in zip(mu_x, mu_w):
        th = mp.acos(mp.mpf(float(mu)))
        for ph in phis:
            Irv = improvement(W_stat, [mp.mpf(0), r, th, mp.mpf(ph)])[0][1, 0]
            E_out += mp.mpf(float(9 * w * wm)) * 2 * PI / 4 * r**2 * (-Irv)
print(f"  Killing energy of the static Om outside the hole: {e(E_out, 12)};  +kappa * (horizon integral) = "
      f"{e(KAP * hor_int, 12)};  sum with the energy into the hole: {e(E_out + dM)}")
xs = [mp.mpf('0.3'), mp.mpf('3.7'), mp.mpf('1.2'), mp.mpf('2.1')]
Is = improvement(W_stat, xs)[0]
print(f"  static Om: radial energy flux I_vv + f I_rv = {e(Is[0, 0] + f(xs[1]) * Is[1, 0])}  (|I_vv| {e(abs(Is[0, 0]))})")
mp.mp.dps = 30


# ---------------------------------------------------------------- E: conformal identity
def sig(x):
    v, r, th, ph = x
    return (mp.mpf('0.2') * mp.exp(-((r - 4) / 2)**2) * (1 + mp.mpf('0.3') * mp.cos(th))
            * (1 + mp.mpf('0.25') * mp.sin(mp.mpf('0.3') * v + ph)))


def g_conf(x):
    return mp.exp(2 * sig(x)) * g_EF(x)


def gi_conf(x):
    return mp.exp(-2 * sig(x)) * gi_EF(x)


def gam_comp(gfun, gifun, x, l, m, n):
    gi = gifun(x)
    tot = mp.mpf(0)
    for s in range(4):
        if gi[l, s] == 0:
            continue
        tot += gi[l, s] * (d1(lambda y: gfun(y)[s, n], x, m) + d1(lambda y: gfun(y)[s, m], x, n)
                           - d1(lambda y: gfun(y)[m, n], x, s))
    return tot / 2


def einstein(gfun, gifun, x):
    Gam = [[[gam_comp(gfun, gifun, x, l, m, n) for n in range(4)] for m in range(4)] for l in range(4)]
    R = mp.zeros(4)
    for m in range(4):
        for n in range(m, 4):
            t = mp.mpf(0)
            for l in range(4):
                t += mp.diff(lambda s: gam_comp(gfun, gifun, put(x, l, s), l, m, n), x[l])
                t -= mp.diff(lambda s: gam_comp(gfun, gifun, put(x, n, s), l, m, l), x[n])
                for q in range(4):
                    t += Gam[l][l][q] * Gam[q][m][n] - Gam[l][n][q] * Gam[q][m][l]
            R[m, n] = R[n, m] = t
    gi, g = gifun(x), gfun(x)
    Rs = sum(gi[a, b] * R[a, b] for a in range(4) for b in range(4))
    return R - g * Rs / 2, R


print("\nE. Einstein tensor of e^{2 sigma} g against  -2 Hess sigma + 2 g Box sigma + 2 d sigma d sigma + g (d sigma)^2")
mp.mp.dps = 20
for x in ([mp.mpf('0.5'), mp.mpf('3.3'), mp.mpf('1.2'), mp.mpf('0.9')],
          [mp.mpf('-1.0'), mp.mpf('2.0'), mp.mpf('0.7'), mp.mpf('2.2')]):
    Ric0 = einstein(g_EF, gi_EF, x)[1]
    Gt = einstein(g_conf, gi_conf, x)[0]
    g, gi, Gam = g_EF(x), gi_EF(x), gam_EF(x)
    H, ds = hessian(sig, x, Gam)
    box = sum(gi[a, b] * H[a, b] for a in range(4) for b in range(4))
    sq = sum(gi[a, b] * ds[a] * ds[b] for a in range(4) for b in range(4))
    rhs = mp.zeros(4)
    lin = mp.zeros(4)
    for a in range(4):
        for b in range(4):
            lin[a, b] = -2 * H[a, b] + 2 * g[a, b] * box
            rhs[a, b] = lin[a, b] + 2 * ds[a] * ds[b] + g[a, b] * sq
    err = mx([Gt[a, b] - rhs[a, b] for a in range(4) for b in range(4)])
    print(f"  r = {e(x[1])}: |Ricci of Schwarzschild| {e(mx([Ric0[a, b] for a in range(4) for b in range(4)]))};"
          f"  max|G~| {e(mx([Gt[a, b] for a in range(4) for b in range(4)]))};  |G~ - identity| {e(err)};"
          f"  nonlinear part {e(mx([rhs[a, b] - lin[a, b] for a in range(4) for b in range(4)]))}")
mp.mp.dps = 30

# ---------------------------------------------------------------- F: stationary state with a flux
print("\nF. Om = a (v - r - 2M ln(r/2M)) = a (t + 2M ln f): harmonic, regular on the future horizon")
a = mp.mpf('0.01')


def Om_flux(x):
    return a * (x[0] - x[1] - 2 * M * mp.log(x[1] / (2 * M)))


for r in (mp.mpf(2), mp.mpf('2.5'), mp.mpf(4), mp.mpf(10), mp.mpf(100)):
    x = [mp.mpf('0.3'), r, mp.mpf('1.0'), mp.mpf('0.5')]
    I0, box, H, dO = improvement(Om_flux, x)
    L = -4 * PI * r**2 * (I0[0, 0] + f(r) * I0[1, 0])
    Tuu = f(r)**2 / 4 * I0[1, 1]
    Tvv = I0[0, 0] + f(r) * I0[0, 1] + f(r)**2 / 4 * I0[1, 1]
    print(f"  r = {e(r)}: Box Om {e(box)}; L / 4 pi a M = {e(L / (4 * PI * a * M), 15)};"
          f" T_uu / (a M f^2 / 2 r^2) = {e(Tuu / (a * M * f(r)**2 / (2 * r**2)), 12) if r != 2 else 'O(f^2)'};"
          f" T_vv / (-(a M / 2 r^2)(1 + 4M/r - 4M^2/r^2)) = {e(Tvv / (-(a * M / (2 * r**2)) * (1 + 4 * M / r - 4 * M**2 / r**2)), 12)}")
xh = [mp.mpf('0.3'), mp.mpf(2), mp.mpf('1.0'), mp.mpf('0.5')]
div, I0 = div_improvement(Om_flux, xh)
print(f"  on the horizon: I_vv = {e(I0[0, 0], 12)} (-kappa a = {e(-KAP * a, 12)}); |div I| {e(mx(div))};"
      f" every component finite: {all(mp.isfinite(I0[i, j]) for i in range(4) for j in range(4))}")

a_small = mp.mpf('1e-9')


def ms_mass(x):
    """Misner-Sharp mass of (1 - 8 pi Om) g for Om = a_small (v - r - 2M ln(r/2M))."""
    def rt(y):
        Om = a_small * (y[0] - y[1] - 2 * M * mp.log(y[1] / (2 * M)))
        return mp.sqrt(1 - 8 * PI * Om) * y[1]
    Om = a_small * (x[0] - x[1] - 2 * M * mp.log(x[1] / (2 * M)))
    rv, rr = d1(rt, x, 0), d1(rt, x, 1)
    return rt(x) / 2 * (1 - (2 * rv * rr + f(x[1]) * rr * rr) / (1 - 8 * PI * Om))


for r in (mp.mpf(3), mp.mpf(30)):
    x = [mp.mpf('0.3'), r, mp.mpf('1.0'), mp.mpf('0.5')]
    print(f"  r = {e(r)}: d/dv of the Misner-Sharp mass of (1 - 8 pi Om) g, over (-4 pi a M): "
          f"{e(d1(ms_mass, x, 0) / (-4 * PI * a_small * M), 12)}")

print("  static frame, Om = a t + W(r) with W = 2 a M ln f + 0.3 a r exp(-r/10):")


def Om_tW(x):
    v, r = x[0], x[1]
    rstar = r + 2 * M * mp.log(r / (2 * M) - 1)
    return a * (v - rstar) + 2 * a * M * mp.log(f(r)) + mp.mpf('0.3') * a * r * mp.exp(-r / 10)


def W1(r):
    return mp.diff(lambda s: 2 * a * M * mp.log(f(s)) + mp.mpf('0.3') * a * s * mp.exp(-s / 10), r)


def W2(r):
    return mp.diff(lambda s: 2 * a * M * mp.log(f(s)) + mp.mpf('0.3') * a * s * mp.exp(-s / 10), r, 2)


for r in (mp.mpf(6), mp.mpf(30)):
    x = [mp.mpf('0.3'), r, mp.mpf('1.0'), mp.mpf('0.5')]
    I0 = improvement(Om_tW, x)[0]
    fr = f(r)
    eps = I0[0, 0] / fr
    flux = -(I0[0, 1] + I0[0, 0] / fr)
    pr = fr * (I0[1, 1] + 2 * I0[0, 1] / fr + I0[0, 0] / fr**2)
    print(f"    r = {e(r)}: energy density - [f W'' + (f'/2 + 2f/r) W'] = {e(eps - (fr * W2(r) + (fp(r) / 2 + 2 * fr / r) * W1(r)))};"
          f" flux - a f'/2f = {e(flux - a * fp(r) / (2 * fr))};"
          f" radial pressure + (f'/2 + 2f/r) W' = {e(pr + (fp(r) / 2 + 2 * fr / r) * W1(r))}"
          f"  (sizes {e(eps)}, {e(flux)}, {e(pr)})")

# ---------------------------------------------------------------- G: flat space, Rindler generator
print("\nG. Flat space: generator x = t = lambda of a Rindler horizon, Om = exp(-((x-0.3)^2 + (t-0.1)^2 + y^2 + z^2))")


def Om_line(lam):
    return mp.exp(-((lam - mp.mpf('0.3'))**2 + (lam - mp.mpf('0.1'))**2))


first = mp.quad(lambda s: s * mp.diff(Om_line, s, 2), [0, 1, 3, 12])
zeroth = mp.quad(lambda s: mp.diff(Om_line, s, 2), [0, 1, 3, 12])
print(f"  int_0^inf lambda Om'' d lambda = {e(first, 15)};  Om on the cut = {e(Om_line(mp.mpf(0)), 15)};"
      f"  difference {e(first - Om_line(mp.mpf(0)))}")
print(f"  int_0^inf Om'' d lambda = {e(zeroth, 15)};  -Om' on the cut = {e(-mp.diff(Om_line, 0), 15)}")

# ---------------------------------------------------------------- H: Kerr (a = 0.6 M), ingoing Kerr coordinates
print("\nH. Kerr, a = 0.6 M, ingoing coordinates (v, r, th, ph~); chi = d/dv + Omega_H d/dph~")
mp.mp.dps = 20
AK = mp.mpf('0.6')
RP = M + mp.sqrt(M * M - AK * AK)
KAPK = (RP - M) / (2 * M * RP)
OMH = AK / (2 * M * RP)


def g_kerr(x):
    v, r, th, ph = x
    s2 = mp.sin(th)**2
    Sig = r * r + AK * AK * mp.cos(th)**2
    Del = r * r - 2 * M * r + AK * AK
    g = mp.zeros(4)
    g[0, 0] = -(1 - 2 * M * r / Sig)
    g[0, 1] = g[1, 0] = 1
    g[1, 3] = g[3, 1] = -AK * s2
    g[0, 3] = g[3, 0] = -2 * AK * M * r * s2 / Sig
    g[2, 2] = Sig
    g[3, 3] = ((r * r + AK * AK)**2 - Del * AK * AK * s2) * s2 / Sig
    return g


def gi_kerr(x):
    return g_kerr(x)**-1


def Om_kerr(x):
    v, r, th, ph = x
    return ((1 + mp.mpf('0.5') * mp.tanh(mp.mpf('0.3') * v)) * mp.exp(-((r - 3) / 2)**2)
            * (1 + mp.mpf('0.3') * mp.cos(th) + mp.mpf('0.2') * mp.sin(th) * mp.cos(ph))
            + mp.mpf('0.1') * mp.sin(mp.mpf('0.2') * v + r + ph) * mp.cos(th)**2)


def improvement_gen(Om, x, gfun):
    g = gfun(x)
    gi = g**-1
    Gam = gam_num(gfun, x)
    H, dO = hessian(Om, x, Gam)
    box = sum(gi[a, b] * H[a, b] for a in range(4) for b in range(4))
    return H - box * g, Gam, gi


def div_gen(Om, x, gfun):
    I0, Gam, gi = improvement_gen(Om, x, gfun)
    cache = {}

    def Iat(y):
        key = tuple(mp.nstr(c, 120) for c in y) + (mp.mp.prec,)
        if key not in cache:
            cache[key] = improvement_gen(Om, y, gfun)[0]
        return cache[key]

    out = []
    dI = [mp.zeros(4) for _ in range(4)]
    for al in range(4):
        for m in range(4):
            for n in range(m, 4):
                dI[al][m, n] = dI[al][n, m] = mp.diff(lambda s: Iat(put(x, al, s))[m, n], x[al])
    for n in range(4):
        out.append(sum(gi[m, al] * (dI[al][m, n] - sum(Gam[l][al][m] * I0[l, n] + Gam[l][al][n] * I0[m, l]
                                                        for l in range(4)))
                       for m in range(4) for al in range(4)))
    return out, I0


xk = [mp.mpf('0.4'), mp.mpf('2.7'), mp.mpf('1.1'), mp.mpf('0.6')]
Ric = einstein(g_kerr, gi_kerr, xk)[1]
div, I0 = div_gen(Om_kerr, xk, g_kerr)
print(f"  r = 2.7: |Ricci| {e(mx([Ric[i, j] for i in range(4) for j in range(4)]))};"
      f"  max|I| {e(mx([I0[i, j] for i in range(4) for j in range(4)]))};  |div I| {e(mx(div))}")
xkh = [mp.mpf('0.4'), RP, mp.mpf('1.1'), mp.mpf('0.6')]
I0, Gam, gi = improvement_gen(Om_kerr, xkh, g_kerr)
chi = [mp.mpf(1), mp.mpf(0), mp.mpf(0), OMH]
gk = g_kerr(xkh)
chi2 = sum(gk[i, j] * chi[i] * chi[j] for i in range(4) for j in range(4))
Icc = sum(I0[i, j] * chi[i] * chi[j] for i in range(4) for j in range(4))
chiOm = d1(Om_kerr, xkh, 0) + OMH * d1(Om_kerr, xkh, 3)
chichiOm = d2(Om_kerr, xkh, 0, 0) + 2 * OMH * d2(Om_kerr, xkh, 0, 3) + OMH**2 * d2(Om_kerr, xkh, 3, 3)
print(f"  horizon r+ = {e(RP, 6)}, kappa = {e(KAPK, 6)}, Omega_H = {e(OMH, 6)}: g(chi, chi) = {e(chi2)};"
      f"  I(chi, chi) = {e(Icc, 15)};  chi chi Om - kappa chi Om = {e(chichiOm - KAPK * chiOm, 15)};"
      f"  difference {e(Icc - (chichiOm - KAPK * chiOm))}")
