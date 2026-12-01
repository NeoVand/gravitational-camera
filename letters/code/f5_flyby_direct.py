"""Check 5: the energy a Schwarzschild hole absorbs from a passing particle, computed directly.

The letter's Eq. (20) adds a term of order G^8 to the known law for the energy absorbed from a fast passer, on an
estimate. Here the absorbed energy is computed from black-hole perturbation theory with no expansion in G M / b:
a particle of mass mu on an unbound geodesic of the hole, Lorentz factor gamma at infinity and impact parameter b
(angular momentum mu b gamma v), to first order in mu (the probe limit). G = c = M = mu = 1.

Method. The Zerilli-Moncrief (even) and Cunningham-Price-Moncrief (odd) master functions obey
    [-d_t^2 + d_r*^2 - V] Psi_lm = G~_lm(t) delta(r - r_p) + F~_lm(t) delta'(r - r_p),
with the sources of Hopper and Evans (2010, arXiv:1006.4907, App. D; their Eqs. for q's and p's), which hold for any
geodesic. In frequency, with psi+ the solution that is e^{+i w r*} at infinity and W the Wronskian with the
solution that is e^{-i w r*} at the horizon, the amplitude that enters the hole is (their Eq. 3.24, without the
orbital average)
    C_lm(w) = (1/W) Int dt e^{i w t} { psi+ G~ / f + [2 psi+ / (r^2 f^2) - psi+' / f] F~ },   |W|^2 = 4 w^2 / Gamma_l(w),
and the energy absorbed is (their Eq. 4.1)
    E_H = (1/64 pi) (l+2)!/(l-2)! Sum_m (1/2 pi) Int dw w^2 |C_lm(w)|^2.
Only l = 2 is kept: l = 3 is smaller by (M w)^2 ~ (gamma M / b)^2.

The integral over the orbit does not converge absolutely (its integrand tends to a constant times a phase). It
is taken on a finite range by Gauss-Legendre panels in xi, r = r_min + xi^2, and its two ends by the asymptotic
series from repeated integration by parts; the result must not depend on where the ends are put.

Checks: as M / b -> 0 the even and odd parts must tend to the electric and magnetic parts of the known law,
    (5 pi/32) sqrt(g^2-1) (21 g^4 - 14 g^2 + 9)   and   (35 pi/32) (g^2-1)^(3/2) (3 g^2 + 1)   times mu^2 M^6 / b^7,
at every gamma. What is new is the next term in M / b.

Run: .venv/bin/python letters/code/f5_flyby_direct.py [gamma b ...]
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from r21_transmission_refined import transmission2  # noqa: E402

from scipy.special import lpmv  # noqa: E402


def harmonic(l, m):
    """Y_lm(pi/2, 0) and d_theta Y_lm(pi/2, 0), Condon-Shortley phase."""
    ma = abs(m)
    norm = math.sqrt((2 * l + 1) / (4 * math.pi) * math.factorial(l - ma) / math.factorial(l + ma))
    y = norm * lpmv(ma, l, 0.0)
    dy = -norm * (l + ma) * lpmv(ma, l - 1, 0.0) if l - 1 >= ma else 0.0      # dP/dx at 0 = (l+m) P_(l-1)^m(0); d_theta = -dP/dx
    if m < 0:
        y, dy = (-1) ** ma * y, (-1) ** ma * dy
    return float(y), float(dy)


NGL = 16
XG, WG = np.polynomial.legendre.leggauss(NGL)


def _integration_matrix():
    """Q[i, j]: weight of node j in the integral from -1 to node i (exact for polynomials of degree NGL - 1)."""
    V = np.vander(XG, NGL, increasing=True)
    Q = np.zeros((NGL, NGL))
    for i, x in enumerate(XG):
        mom = np.array([(x ** (k + 1) - (-1.0) ** (k + 1)) / (k + 1) for k in range(NGL)])
        Q[i] = np.linalg.solve(V.T, mom)
    return Q


QG = _integration_matrix()


def rstar(r):
    return r + 2.0 * np.log(r / 2.0 - 1.0)


# --- the orbit -------------------------------------------------------------------------------------------------------


class Orbit:
    def __init__(self, gamma, b):
        self.E, self.b = float(gamma), float(b)
        self.v = math.sqrt(1.0 - 1.0 / gamma**2)
        self.L = b * gamma * self.v
        E, L = self.E, self.L
        self.r0 = brentq(lambda r: E * E - (1 - 2 / r) * (1 + L * L / r**2), 0.5 * b, b, xtol=1e-14, rtol=1e-15)

    def P(self, r):
        """R(r) / (r - r0), R = E^2 - f (1 + L^2 / r^2), with no cancellation at the turning point."""
        r0, L = self.r0, self.L
        return -2.0 / (r * r0) + L * L * (r + r0) / (r * r0) ** 2 - 2.0 * L * L * (r * r + r * r0 + r0 * r0) / (r * r0) ** 3

    def rates(self, xi):
        """At r = r0 + xi^2: r, sqrt(R) / xi, and the derivatives in xi of U = T - r* and of the azimuth Phi."""
        r = self.r0 + xi * xi
        sp = np.sqrt(self.P(r))
        sR = xi * sp
        dU = 2.0 * (1.0 + self.L**2 / r**2) / (sp * (self.E + sR))
        dPhi = 2.0 * self.L / (r * r * sp)
        return r, sp, dU, dPhi


# --- the wave that leaves to infinity, in both parities -----------------------------------------------------------------


def far_coefficients(w, l, nmax=40):
    a = np.zeros(nmax + 1, dtype=complex)
    a[0] = 1.0
    lam = l * (l + 1)
    for n in range(nmax):
        prev = a[n - 1] if n >= 1 else 0.0
        a[n + 1] = ((n * (n + 1) - lam) * a[n] - 2 * (n * n - 4) * prev) / (2j * w * (n + 1))
    return a


def v_odd(r, l):
    return (1 - 2 / r) * (l * (l + 1) / r**2 - 6 / r**3)


class Up:
    """psi+ e^{-i w r*} and (d psi+/dr) e^{-i w r*} for the Regge-Wheeler and Zerilli equations of degree l."""

    def __init__(self, w, r_low, l=2):
        self.w, self.l, self.lam = w, l, (l + 2) * (l - 1) / 2.0
        self.a = far_coefficients(w, l)
        self.r_switch = (60.0 + 2.0 * l * (l + 1)) / w
        self.sol = None
        if r_low < self.r_switch:
            k0, kr0 = self._series(np.array([self.r_switch]))
            ph = np.exp(1j * w * rstar(self.r_switch))
            y0 = [ph * k0[0], ph * kr0[0]]

            def rhs(r, y):
                f = 1 - 2 / r
                return [y[1], -(2 / r**2) * y[1] / f - (w * w - v_odd(r, l)) * y[0] / f**2]

            self.sol = solve_ivp(rhs, (self.r_switch, 0.999 * r_low), np.array(y0, dtype=complex), method="DOP853", rtol=1e-13, atol=1e-300, dense_output=True)
            assert self.sol.success

    def _series(self, r):
        n = np.arange(len(self.a))
        pw = r[:, None] ** (-n[None, :])
        chi = pw @ self.a
        dchi = (pw * (-n[None, :] / r[:, None])) @ self.a
        f = 1 - 2 / r
        return chi, dchi + 1j * self.w * chi / f

    def odd(self, r):
        """K = psi e^{-i w r*}, K_r = psi_r e^{-i w r*}."""
        K = np.empty(r.shape, dtype=complex)
        Kr = np.empty(r.shape, dtype=complex)
        far = r >= self.r_switch
        if np.any(far):
            K[far], Kr[far] = self._series(r[far])
        if np.any(~far):
            y = self.sol.sol(r[~far])
            ph = np.exp(-1j * self.w * rstar(r[~far]))
            K[~far], Kr[~far] = y[0] * ph, y[1] * ph
        return K, Kr

    def even(self, r):
        """Chandrasekhar's map: Z = [alpha psi + 3 f psi_r] / (lam (lam+1) + 3 i w), alpha = lam (lam+1) + 9 f / (r (lam r + 3))."""
        K, Kr = self.odd(r)
        LAM = self.lam
        f = 1 - 2 / r
        den = r * (LAM * r + 3.0)
        alpha = LAM * (LAM + 1) + 9.0 * f / den
        dalpha = 9.0 * ((2 / r**2) * den - f * (2 * LAM * r + 3.0)) / den**2
        norm = LAM * (LAM + 1) + 3j * self.w
        Z = (alpha * K + 3.0 * f * Kr) / norm
        # (f psi_r)_r = psi_r*r* / f = (V - w^2) psi / f
        Zr = (dalpha * K + alpha * Kr + 3.0 * (v_odd(r, self.l) - self.w**2) * K / f) / norm
        return Z, Zr


# --- the sources (Hopper and Evans 2010, App. D), without the factor e^{-i m phi_p} -------------------------------------


def amplitude(orb, up, r, sR, s, m):
    """A in  Int dt A e^{i theta}: the integrand of C W, on the leg with u^r = s sqrt(R)."""
    E, L = orb.E, orb.L
    l, LAM = up.l, up.lam
    ll1 = l * (l + 1)
    Y0, X0 = harmonic(l, m)
    f = 1 - 2 / r
    ur = s * sR
    if (l + m) % 2 == 0:                                                   # even parity
        K, Kr = up.even(r)
        Lam = LAM + 3 / r
        q_tt = 8 * math.pi * E / (r * r * f) * Y0
        q_rr = 8 * math.pi * f * sR**2 / (E * r * r) * Y0
        q_r = 16 * math.pi / ll1 * (L / E) * (f / r**2) * ur * (-1j * m * Y0)
        q_fl = 8 * math.pi * (L * L / E) * (f / r**4) * Y0
        q_sh = 32 * math.pi * math.factorial(l - 2) / math.factorial(l + 2) * (L * L / E) * (f / r**2) * (ll1 / 2.0 - m * m) * Y0
        G_rr = ((LAM + 1) * (LAM * r + 6) * r + 3) / ((LAM + 1) * r * Lam**2)
        G_tt = -f * f * (LAM * (LAM + 1) * r * r + 6 * LAM * r + 15) / ((LAM + 1) * r * Lam**2)
        G = G_rr * q_rr + G_tt * q_tt + (2 * f / Lam) * q_r + (r * f * f / ((LAM + 1) * Lam)) * q_fl - (f / r) * q_sh
        F = (-r * r * f / ((LAM + 1) * Lam)) * q_rr + (r * r * f**3 / ((LAM + 1) * Lam)) * q_tt
    else:                                                                  # odd parity
        K, Kr = up.odd(r)
        c = 16 * math.pi / ll1 * X0
        rdot = ur * f / E
        phidot = L * f / (E * r * r)
        dR = -(2 / r**2) * (1 + L * L / r**2) + f * 2 * L * L / r**3      # dR/dr
        p_t = c * L / r**2
        p_r = c * (L / E) * (f / r**2) * ur
        dfr2 = 2 / r**4 - 2 * f / r**3                                     # d(f / r^2)/dr
        dp_r = c * (L / E) * (dfr2 * rdot * ur + (f / r**2) * (f / E) * 0.5 * dR - 1j * m * phidot * (f / r**2) * ur)
        G = (rdot / LAM) * p_r + (r / LAM) * dp_r - (f / LAM) * p_t
        F = -(r * rdot / LAM) * p_r + (r * f * f / LAM) * p_t
    return K * G / f + (2 * K / (r * r * f * f) - Kr / f) * F


def theta_rate(orb, r, sR, s, m, w):
    """d theta / dt on the leg s: theta = w (t + r*) - m phi_p."""
    f = 1 - 2 / r
    slow = w * f * (1 + orb.L**2 / r**2) / (orb.E * (orb.E + sR))           # w d(t - r*)/dt on the way out; w d(t + r*)/dt on the way in
    return slow + (2 * w * sR / orb.E if s > 0 else 0.0) - m * orb.L * f / (orb.E * r * r)


def tail(orb, up, r_end, s, m, w, theta_end, terms=4):
    """The integral beyond r_end on the leg s, by repeated integration by parts: e^{i theta} (B0 - B1 + B2 - ...)."""
    n = 14
    xc = np.cos(math.pi * (np.arange(n) + 0.5) / n)
    r = r_end * (1 + 0.02 * xc)
    sR = np.sqrt((r - orb.r0) * orb.P(r))
    A = amplitude(orb, up, r, sR, s, m)
    th = theta_rate(orb, r, sR, s, m, w)
    drdt = s * (1 - 2 / r) * sR / orb.E
    V = np.polynomial.chebyshev.chebvander(xc, n - 1)

    def ddt(y):
        c = np.linalg.solve(V, y)
        return np.polynomial.chebyshev.chebval(xc, np.polynomial.chebyshev.chebder(c)) / (0.02 * r_end) * drdt

    B = A / (1j * th)
    total, sign = np.zeros(n, dtype=complex), 1.0
    for _ in range(terms):
        total = total + sign * B
        B = ddt(B) / (1j * th)
        sign = -sign
    c = np.linalg.solve(V, total)
    val = np.polynomial.chebyshev.chebval(0.0, c)
    # outgoing leg: Int_T^inf = -e^{i theta} (B0 - B1 + ...);  incoming leg: Int_-inf^-T = +e^{i theta} (B0 - B1 + ...)
    return (-val if s > 0 else val) * np.exp(1j * theta_end)


def panels(orb, w, m, z_out, z_in):
    """Edges in xi: phase advance per panel at most 2.5 on either leg; r_out = z_out / (2 w), r_in = z_in 2 gamma^2 / w."""
    r_out = max(z_out / (2 * w), 6 * orb.r0)
    r_in = max(z_in * 2 * orb.E**2 / w, 2 * r_out)
    edges = [0.0]
    scale = math.sqrt(orb.r0)
    while True:
        xi = edges[-1]
        r = orb.r0 + xi * xi
        if r >= r_in:
            break
        x = max(xi, 1e-3 * scale)
        _, sp, dU, dPhi = orb.rates(np.array([x]))
        rate_in = abs(w * dU[0]) + abs(m * dPhi[0])
        rate_out = rate_in + 4 * w * x / (1 - 2 / r) if r < r_out else 0.0
        step = min(0.08 * scale if xi < 4 * scale else 0.06 * xi, 2.5 / max(rate_in, rate_out, 1e-300))
        edges.append(xi + step)
    return np.array(edges), r_out, r_in


def orbit_integral(orb, w, m, z_out=600.0, z_in=600.0, terms=4, l=2):
    """I_lm(w) = W C_lm(w)."""
    edges, r_out, r_in = panels(orb, w, m, z_out, z_in)
    up = Up(w, orb.r0, l)
    a, h = edges[:-1], np.diff(edges)
    xi = a[:, None] + 0.5 * h[:, None] * (XG[None, :] + 1)                 # panels x nodes
    r, sp, dU, dPhi = orb.rates(xi.ravel())
    r, sp, dU, dPhi = (z.reshape(xi.shape) for z in (r, sp, dU, dPhi))
    # U and Phi at the nodes, panel by panel
    incU = 0.5 * h[:, None] * (dU @ QG.T)
    incP = 0.5 * h[:, None] * (dPhi @ QG.T)
    endU = np.concatenate([[0.0], np.cumsum(0.5 * h * (dU @ WG))])
    endP = np.concatenate([[0.0], np.cumsum(0.5 * h * (dPhi @ WG))])
    U, Phi = endU[:-1, None] + incU, endP[:-1, None] + incP
    sR = xi * sp
    wt = 0.5 * h[:, None] * WG[None, :] * 2.0 * orb.E / ((1 - 2 / r) * sp)  # dt = wt per node
    # U was started from zero at the turning point, so t - r* = U - r*(r0) there on: with rs0 = r*(r0),
    # the way in has theta = w (-U + rs0) + m Phi and the way out theta = w (U + 2 r* - rs0) - m Phi
    rs0 = float(rstar(orb.r0))
    th_in = w * (rs0 - U) + m * Phi
    A_in = amplitude(orb, up, r.ravel(), sR.ravel(), -1, m).reshape(r.shape)
    total = np.sum(wt * A_in * np.exp(1j * th_in))
    # the way out: theta = w (U + 2 r*) - m Phi, to the first edge beyond r_out
    r_edge = orb.r0 + edges**2
    k_out = int(np.searchsorted(r_edge, r_out))
    sl = slice(0, k_out)
    th_out = w * (U[sl] + 2 * rstar(r[sl]) - rs0) - m * Phi[sl]
    A_out = amplitude(orb, up, r[sl].ravel(), sR[sl].ravel(), +1, m).reshape(r[sl].shape)
    total += np.sum(wt[sl] * A_out * np.exp(1j * th_out))
    # the two ends
    r_o, r_i = r_edge[k_out], r_edge[-1]
    total += tail(orb, up, r_o, +1, m, w, w * (endU[k_out] + 2 * rstar(r_o) - rs0) - m * endP[k_out], terms)
    total += tail(orb, up, r_i, -1, m, w, w * (rs0 - endU[-1]) + m * endP[-1], terms)
    return total


@lru_cache(maxsize=None)
def gamma_l(l, w):
    return transmission2(l, w, rho=1e-5, reach=80.0, far=160.0)[0]


def gamma2(w):
    return gamma_l(2, w)


def flux_prefactor(l):
    """E_H = prefactor * Sum_m Int_0^inf Gamma_l |I_lm|^2 dw."""
    return math.factorial(l + 2) / math.factorial(l - 2) / (256.0 * math.pi**2)


def absorbed(gamma, b, ny=40, ymax=18.0, verbose=False, **kw):
    """(even, odd) parts of the absorbed energy times b^7, in units mu^2 M^6."""
    orb = Orbit(gamma, b)
    # y = w b / gamma on two Gauss-Legendre stretches
    xs, ws = [], []
    for lo, hi, n in ((0.0, 6.0, ny), (6.0, ymax, ny // 2)):
        xg, wg = np.polynomial.legendre.leggauss(n)
        xs.append(lo + 0.5 * (hi - lo) * (xg + 1))
        ws.append(0.5 * (hi - lo) * wg)
    ys, wy = np.concatenate(xs), np.concatenate(ws)
    even = odd = 0.0
    for y, wgt in zip(ys, wy):
        w = gamma * y / b
        g = gamma2(w)
        se = sum(abs(orbit_integral(orb, w, m, **kw)) ** 2 for m in (-2, 0, 2))
        so = sum(abs(orbit_integral(orb, w, m, **kw)) ** 2 for m in (-1, 1))
        dw = wgt * gamma / b
        even += dw * g * se
        odd += dw * g * so
        if verbose:
            print(f"      y = {y:7.4f}: Gamma = {g:.4e}, even {g * se:.6e}, odd {g * so:.6e}", flush=True)
    pref = 3.0 / (32.0 * math.pi**2)
    return pref * even * b**7, pref * odd * b**7


def law(gamma):
    s = math.sqrt(gamma**2 - 1)
    return 5 * math.pi / 32 * s * (21 * gamma**4 - 14 * gamma**2 + 9), 35 * math.pi / 32 * s**3 * (3 * gamma**2 + 1)


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:]]
    cases = list(zip(args[0::2], args[1::2])) or [(3.0, 3000.0)]
    for gamma, b in cases:
        ev, od = absorbed(gamma, b)
        le, lo = law(gamma)
        print(f"gamma = {gamma}, b = {b}: even / electric = {ev / le:.7f}, odd / magnetic = {od / lo:.7f}, total / law = {(ev + od) / (le + lo):.7f}   (M/b = {1 / b:.3e}, x_c = {gamma / b:.3e})", flush=True)


# --- what the letter's estimate predicts at finite gamma ----------------------------------------------------------------


def tail_only(gamma, n=2**16, span=400.0):
    """If the only term of first order in M were the tail factor 1 + 2 pi M |w| on the hole's absorption of the
    flat-space tide of a uniformly moving mass, the correction would be C (M / b) with C = 2 pi <|w| b>, the mean
    taken with the weight w^2 |tide(w)|^2. Returns (C_electric, C_magnetic, electric law, magnetic law), b = 1."""
    v = math.sqrt(1 - 1 / gamma**2)
    t = np.linspace(-span, span, n, endpoint=False) / gamma
    x, y = -gamma * v * t, -np.ones_like(t)                                # the hole seen from the mass, in the mass's frame
    r = np.sqrt(x * x + y * y)
    nvec = np.stack([x / r, y / r, np.zeros_like(r)])
    Q = (np.eye(3)[:, :, None] - 3 * nvec[:, None, :] * nvec[None, :, :]) / r**3           # E' of a mass at rest; B' = 0
    ch, sh = gamma, gamma * v
    Rm = np.array([[1, 0, 0], [0, ch, 1j * sh], [0, -1j * sh, ch]])       # boost along x: a rotation of E + i B by an imaginary angle
    Qlab = np.einsum("ia,abt,jb->ijt", Rm, Q.astype(complex), Rm)
    Eij, Bij = Qlab.real, Qlab.imag
    dt = t[1] - t[0]
    w = 2 * math.pi * np.fft.fftfreq(n, dt)
    out = []
    for T in (Eij, Bij):
        ft = np.fft.fft(T, axis=2) * dt
        p = np.sum(np.abs(ft) ** 2, axis=(0, 1))
        s2 = np.sum(w**2 * p) * (w[1] - w[0]) / (2 * math.pi)             # Int (dT/dt)^2 dt
        s3 = np.sum(np.abs(w) ** 3 * p) * (w[1] - w[0]) / (2 * math.pi)
        out.append((2 * math.pi * s3 / s2, 16 / 45 * s2))
    return out[0][0], out[1][0], out[0][1], out[1][1]
