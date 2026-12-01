"""Absorbing compact object (ECO) compactness & reflectivity test under null fronts.

Tests the key GR referee question for Proposal B (PRL #2):
Does Schwarzschild's violation of transverse ANEC positivity (R_k = N_k^2 / (N_{k-1} N_{k+1}) > 1 for k = 2, 3, 4)
require an event horizon, or is it triggered by strong-field light-ring capture + absorption?

Model (Cardoso-Pani standard ECO in Regge-Wheeler exterior r >= R > 2M, G = c = M = 1, r_s = 2):
  d^2 psi / dr*^2 + [w^2 - V_l(r)] psi = 0,   V_l(r) = (1 - 2/r) [l(l+1)/r^2 - 6/r^3].
At the surface r = R, impose a partially reflecting boundary condition in tortoise coordinate r*:
  psi(R) = e^{-i w r*(R)} + r_0 e^{+i w r*(R)},
  d psi / dr* |_R = -i w [e^{-i w r*(R)} - r_0 e^{+i w r*(R)}],
with surface reflectivity r_0 in [0, 1) (so surface absorptivity alpha = 1 - |r_0|^2).
Wronskian conservation gives exact absorption probability:
  Gamma_l(w) = 1 - |A_out / A_in|^2 = (1 - |r_0|^2) / |A_in|^2.
At R -> 2+, r_0 = 0 recovers the exact Schwarzschild black hole.
At r_0 = 0 and R > 2, it is a perfectly absorbing surface (black-body membrane for GWs) at radius R.
At R = 2.02 (compactness inside the photon sphere r = 3) and varying |r_0|, it is a reflective ECO with echoes.

Run: .venv/bin/python letters/code/r25_eco_compactness.py
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import simpson, solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from r21_transmission_refined import _far, _rstar  # noqa: E402
from r22_hole_refined import poly_weight, ratios  # noqa: E402

BETA_BH = 3.0 * math.sqrt(3.0)


def b_app(R):
    """Apparent optical capture radius b_app(R) in units of M for an absorber at r = R > 2."""
    if R <= 3.0:
        return BETA_BH
    return R / math.sqrt(1.0 - 2.0 / R)


def eco_transmission(l, w, R, r0=0.0, reach=35.0, far=70.0, rtol=1e-9):
    """Gamma_l(w) for an ECO of radius R > 2 and complex surface reflectivity r0 (|r0| < 1)."""
    r1 = max(reach / w, far, R + 20.0)
    fR = 1.0 - 2.0 / R
    rsR = _rstar(R)
    # Remove overall e^{-i w r*(R)} phase (unit modulus): psi(R) = 1 + r0_eff, psi'(R) = -i w (1 - r0_eff) / fR
    # Using r0_eff = r0 * e^{2 i w r*(R)} matches physical reflection at the surface r = R.
    # For a fixed surface phase (r0 real, relative to local ingoing wave at R), set phase at R to 0:
    # psi(R) = 1 + r0,  dpsi/dr*(R) = -i w (1 - r0).
    psi0 = 1.0 + r0
    dpsi0 = (-1j * w * (1.0 - r0)) / fR
    lam = l * (l + 1)

    def rhs(r, y):
        f = 1.0 - 2.0 / r
        V = f * (lam / r**2 - 6.0 / r**3)
        psi, dpsi = y[0] + 1j * y[1], y[2] + 1j * y[3]
        d2 = -(2.0 / r**2) * dpsi / f - (w * w - V) * psi / f**2
        return [dpsi.real, dpsi.imag, d2.real, d2.imag]

    sol = solve_ivp(rhs, (R, r1), [psi0.real, psi0.imag, dpsi0.real, dpsi0.imag], method="DOP853", rtol=rtol, atol=1e-30)
    if not sol.success:
        raise RuntimeError(f"IVP failed at l={l}, w={w}, R={R}, r0={r0}: {sol.message}")
    psi, dpsi = sol.y[0, -1] + 1j * sol.y[1, -1], sol.y[2, -1] + 1j * sol.y[3, -1]
    f1 = 1.0 - 2.0 / r1
    chi, dchi, _ = _far(l, w, r1)
    ph1 = np.exp(1j * w * _rstar(r1))
    U, dU = ph1 * chi, ph1 * (1j * w * chi / f1 + dchi)
    Ub, dUb = np.conj(U), np.conj(dU)
    wr = U * dUb - dU * Ub
    a_in = (U * dpsi - dU * psi) / wr
    a_out = (psi * dUb - dpsi * Ub) / wr
    alpha = 1.0 - abs(r0) ** 2
    g_hor = alpha / abs(a_in) ** 2
    g_inf = 1.0 - abs(a_out / a_in) ** 2
    return float(g_hor), float(g_hor - g_inf)


def _worker(args):
    lp, x, R, r0 = args
    return eco_transmission(lp, float(x), R, r0)[0]


def xgrid_eco(lp, b_eff, has_echoes=False):
    L = lp + 0.5
    if lp <= 6:
        n = 221 if has_echoes else 141
        return np.geomspace(L / b_eff / 100.0, 2.5 * L / b_eff, n), True
    step = 0.03 if has_echoes else 0.04
    lo = max(0.02, (L - 4.5) / b_eff)
    hi = (L + 5.0) / b_eff
    return np.arange(lo, hi + 0.5 * step, step), False


def compute_moments_eco(R, r0, lmax=20, kmax=4, pool=None):
    b_eff = b_app(R)
    alpha = 1.0 - abs(r0) ** 2
    has_echoes = (abs(r0) > 0.0) and (R < 2.8)
    grids = {}
    todo = []
    for lp in range(2, lmax + 1):
        xs, is_log = xgrid_eco(lp, b_eff, has_echoes)
        grids[lp] = (xs, is_log)
        for x in xs:
            todo.append((lp, x, R, r0))
    if pool is not None:
        res = pool.map(_worker, todo, chunksize=25)
    else:
        res = [_worker(t) for t in todo]
    idx = 0
    gdata = {}
    for lp in range(2, lmax + 1):
        xs, is_log = grids[lp]
        n = len(xs)
        gdata[lp] = (xs, np.array(res[idx: idx + n]), is_log)
        idx += n

    out = [1.0]
    for k in range(1, kmax + 1):
        power = 2 * k + 2
        ls = np.arange(k + 1, lmax + 1)
        Jk = []
        for lp in ls:
            xs, g, is_log = gdata[lp]
            # High-frequency tail: Gamma -> alpha
            high = alpha * xs[-1] ** (1 - power) / (power - 1)
            # Low-frequency tail: Gamma ~ c * x^(2*lp+2)
            n_exp = 2 * lp + 3 - power
            low = g[0] * xs[0] ** (1 - power) / n_exp
            if is_log:
                mid = simpson(g * xs ** (1 - power), x=np.log(xs))
            else:
                mid = simpson(g * xs ** (-power), x=xs)
            Jk.append(low + mid + high)
        Jk = np.array(Jk)
        T = float(np.sum(poly_weight(k, ls) * Jk))
        # Large-l' tail fit using exact eikonal scaling alpha * b_eff^(2k+1) / ((2k+1) * L^(2k+1))
        lead = alpha * b_eff ** (2 * k + 1) / (2 * k + 1)
        sel = ls >= max(12, k + 8)
        Lf = ls[sel] + 0.5
        c = np.polyfit(1.0 / Lf**2, Jk[sel] * Lf ** (2 * k + 1) / lead, 2)
        lt = np.arange(lmax + 1, 200001)
        Lt = lt + 0.5
        terms = poly_weight(k, lt) * lead * Lt ** (-2.0 * k - 1) * np.polyval(c, 1.0 / Lt**2)
        T += float(np.sum(terms)) + float(terms[-1]) * (Lt[-1] + 0.5)
        out.append(k * k / (2 * math.pi * 4.0**k) * T)
    return out


if __name__ == "__main__":
    print("=== Experiment 1: Absorbing-ECO Compactness & Reflectivity Test ===")
    print("Benchmark Schwarzschild (r22): N_1..N_4 = 2.84308, 20.0215, 131.444, 851.871 | R_1..R_3 = 0.40372, 1.07267, 1.01301")
    print()

    # Quick flux conservation sanity check
    for R, r0 in ((2.001, 0.0), (2.5, 0.0), (4.0, 0.0), (2.02, 0.5)):
        g, err = eco_transmission(2, 0.4, R, r0)
        print(f"Flux check l=2, x=0.4, R={R}, r0={r0}: Gamma={g:.8f}, |G_hor - G_inf|={abs(err):.1e}")
    print()

    with Pool(8) as pool:
        print("--- Scan A: Purely absorbing surface (r_0 = 0, alpha = 1) vs radius R/r_s ---", flush=True)
        print(f"{'R/r_s':>7} {'R/M':>6} {'b_app/M':>8} {'M_sh/M':>8} | {'N_1':>9} {'N_2':>10} {'N_3':>10} | {'R_1':>8} {'R_2':>8} {'R_3':>8}", flush=True)
        for R_rs in (1.0005, 1.10, 1.35, 1.48, 1.55, 1.75, 2.0, 2.5):
            R = 2.0 * R_rs
            be = b_app(R)
            m_sh = (9.0 / (2.0 * math.pi)) * (be / BETA_BH)
            N = compute_moments_eco(R, 0.0, lmax=20, kmax=4, pool=pool)
            Rs = ratios(N)
            print(f"{R_rs:7.4f} {R:6.3f} {be:8.4f} {m_sh:8.4f} | {N[1]:9.4f} {N[2]:10.4f} {N[3]:10.3f} | {Rs[0]:8.5f} {Rs[1]:8.5f} {Rs[2]:8.5f}", flush=True)

        print(flush=True)
        print("--- Scan B: Ultracompact ECO inside light ring (R = 1.05 r_s = 2.1 M) vs surface absorptivity alpha = 1 - r_0^2 ---", flush=True)
        print(f"{'r_0':>6} {'alpha':>7} {'M_sh/M':>8} | {'N_1':>9} {'N_2':>10} {'N_3':>10} | {'R_1':>8} {'R_2':>8} {'R_3':>8}", flush=True)
        for r0 in (0.0, 0.2, 0.4, 0.5, 0.55, 0.6, 0.7, 0.8):
            alpha = 1.0 - r0 * r0
            m_sh = alpha * (9.0 / (2.0 * math.pi))
            N = compute_moments_eco(2.1, r0, lmax=20, kmax=4, pool=pool)
            Rs = ratios(N)
            print(f"{r0:6.2f} {alpha:7.4f} {m_sh:8.4f} | {N[1]:9.4f} {N[2]:10.4f} {N[3]:10.3f} | {Rs[0]:8.5f} {Rs[1]:8.5f} {Rs[2]:8.5f}", flush=True)

        print(flush=True)
        print("--- Scan C: Opposite reflection phase (Dirichlet-like r_0 < 0) at R = 1.05 r_s = 2.1 M ---", flush=True)
        print(f"{'r_0':>6} {'alpha':>7} {'M_sh/M':>8} | {'N_1':>9} {'N_2':>10} {'N_3':>10} | {'R_1':>8} {'R_2':>8} {'R_3':>8}", flush=True)
        for r0 in (-0.40, -0.55, -0.60):
            alpha = 1.0 - r0 * r0
            m_sh = alpha * (9.0 / (2.0 * math.pi))
            N = compute_moments_eco(2.1, r0, lmax=20, kmax=4, pool=pool)
            Rs = ratios(N)
            print(f"{r0:6.2f} {alpha:7.4f} {m_sh:8.4f} | {N[1]:9.4f} {N[2]:10.4f} {N[3]:10.3f} | {Rs[0]:8.5f} {Rs[1]:8.5f} {Rs[2]:8.5f}", flush=True)
