"""Checks for the shell-theorem Letter.

  (1) the steel ball at 440 km/s: the kick at its edge, the fraction of the probe's speed lost, the internal part,
      and the length of the pass beside the ball's own time R / v_s;
  (2) two impulses a short time apart on the grid model of l1_quantum_stone.py: the cross gain in one order minus
      the other against 2 eps_g eps_h dt <{dQ_h/dt, dQ_g/dt}>;
  (3) the brackets of Appendix A on one relativistic particle, at 40 digits, with the stress term;
  (4) the chance of the ground state after a push, against exp(-eps^2 Var Q / hbar^2), for a strong and a weak push;
  (5) the sign in Kubo's identity, on a random Hermitian system.
Run: .venv/bin/python letters/code/a1_letter_a_checks.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import l1_quantum_stone as L1  # noqa: E402


def steel_ball(V):
    G, mu, R, b, rho, vs = 6.6743e-11, 1000.0, 0.5, 1.5, 7850.0, 3200.0
    M = rho * 4 / 3 * math.pi * R**3
    C = 2 * G * mu / V
    F, c = 0.0, 1.0
    for p in range(80):                      # uniform ball: <r^2p> = 3 R^2p / (2p + 3)
        F += c * 3 * R ** (2 * p) / (2 * p + 3) / b ** (2 * p + 2)
        c *= (2 * p + 2) / (2 * p + 3)
    lost = 0.5 * C**2 * M * F / (mu * V**2)
    inner = 0.5 * C**2 * M * (F - 1 / b**2) / (mu * V**2)
    return C / (b - R), lost, inner, inner / lost, (b / V) / (R / vs), 2.64 * vs / R * b / V


def two_impulses(eps=1e-2, dt=1e-3, hbar=1.0):
    H, X, Y = L1.dense_h(40, 5.0, hbar)
    E, U = np.linalg.eigh(H)
    psi = U[:, 0] + 0.6j * U[:, 1] + 0.3 * U[:, 3]
    psi /= np.linalg.norm(psi)
    Qg = L1.M * L1.HARMONIC["x2-y2"][0](X, Y)
    Qh = L1.M * L1.HARMONIC["x3-3xy2"][0](X, Y)

    def kick(Q, v):
        return np.exp(1j * eps * Q / hbar) * v

    def wait(v):
        return U @ (np.exp(-1j * E * dt / hbar) * (U.T @ v))

    def energy(v):
        return np.vdot(v, H @ v).real

    e0 = energy(psi)
    cross = []
    for Qa, Qb in ((Qg, Qh), (Qh, Qg)):      # a at time 0, b at time dt
        both = energy(kick(Qb, wait(kick(Qa, psi))))
        first = energy(kick(Qa, psi))
        second = energy(kick(Qb, wait(psi)))
        cross.append(both - first - second + e0)
    Hm = H
    dQg = 1j / hbar * (Hm * Qg[None, :] - Qg[:, None] * Hm)          # (i/hbar)[H, Q_g] as a matrix
    dQh = 1j / hbar * (Hm * Qh[None, :] - Qh[:, None] * Hm)
    comm = dQh @ dQg - dQg @ dQh
    bracket = (np.vdot(psi, comm @ psi) / (1j * hbar)).real          # {A, B} <-> [A, B] / (i hbar)
    return cross[0] - cross[1], 2 * eps * eps * dt * bracket


def brackets():
    """Numerical, at 40 digits: Poisson brackets by differentiation at random points of phase space."""
    import mpmath as mp
    mp.mp.dps = 40
    m, c = mp.mpf("1.3"), mp.mpf("2.7")

    def En(p):
        return mp.sqrt(m**2 * c**4 + sum(q * q for q in p) * c**2)

    def d(F, z, k):
        return mp.diff(lambda t: F(*(z[:k] + [t] + z[k + 1:])), z[k])

    def pb(A, B, z):                           # z = x1, x2, x3, p1, p2, p3
        return sum(d(A, z, i) * d(B, z, 3 + i) - d(A, z, 3 + i) * d(B, z, i) for i in range(3))

    f = lambda x: x[0] ** 3 * x[1] - 2 * x[2] ** 2 * x[0] + x[1]
    g = lambda x: x[0] * x[1] * x[2] + x[2] ** 3
    v = lambda x: [x[1] ** 2, x[0] * x[2], -x[0] ** 2 + x[1]]
    w = lambda x: [x[2], x[0] * x[1], x[1] ** 2]
    vq = lambda x: [-(x[0] ** 2 + x[1] ** 2), 2 * x[0] * x[1], 0]

    def grad(F, x):
        return [mp.diff(lambda t: F(x[:k] + [t] + x[k + 1:]), x[k]) for k in range(3)]

    def jac(V, x):                             # J[i][j] = d_j V_i
        return [[mp.diff(lambda t: V(x[:j] + [t] + x[j + 1:])[i], x[j]) for j in range(3)] for i in range(3)]

    Q = lambda F: (lambda *z: En(list(z[3:])) * F(list(z[:3])) / c**2)
    P = lambda V: (lambda *z: sum(z[3 + i] * V(list(z[:3]))[i] for i in range(3)))
    z = [mp.mpf(t) for t in ("0.37", "-0.81", "0.52", "0.9", "-0.4", "1.1")]
    x, p = z[:3], z[3:]
    out = {}
    gf, gg = grad(f, x), grad(g, x)
    out["{Q_f, Q_g} - P[g grad f - f grad g] / c^2"] = pb(Q(f), Q(g), z) - sum(p[i] * (g(x) * gf[i] - f(x) * gg[i]) for i in range(3)) / c**2
    Jv, Jw = jac(v, x), jac(w, x)
    lie = [sum(v(x)[j] * Jw[i][j] - w(x)[j] * Jv[i][j] for j in range(3)) for i in range(3)]
    out["{P[v], P[w]} + P[[v, w]]"] = pb(P(v), P(w), z) + sum(p[i] * lie[i] for i in range(3))
    S = f(x) * sum(p[i] * p[j] * Jv[i][j] for i in range(3) for j in range(3)) / En(p)     # c^-2 Int f T^jk d_k v_j with T^jk = p_j p_k c^2 / E
    out["{P[v], Q_f} + Q_(v.grad f) - S"] = pb(P(v), Q(f), z) + En(p) * sum(v(x)[i] * gf[i] for i in range(3)) / c**2 - S
    out["c^2 {Q_x1, Q_(x1^2 - x2^2)} - P[v_q]"] = c**2 * pb(Q(lambda y: y[0]), Q(lambda y: y[0] ** 2 - y[1] ** 2), z) - sum(p[i] * vq(x)[i] for i in range(3))
    n = 4
    out["v_q . grad x1^n + n (x1^(n+1) + x1^(n-1) x2^2)"] = sum(vq(x)[i] * grad(lambda y: y[0] ** n, x)[i] for i in range(3)) + n * (x[0] ** (n + 1) + x[0] ** (n - 1) * x[1] ** 2)
    ff = lambda y: y[0] ** 2 * y[2] - y[1] ** 3
    G1 = lambda y: y[0] ** 3 * y[2] / 3 - y[0] * y[1] ** 3                          # d_1 G1 = ff
    gradG = lambda y: grad(G1, y)
    JG = jac(gradG, x)
    e1 = [x[0], 0, 0]
    lhs = [sum(e1[j] * JG[i][j] for j in range(3)) - (gradG(x)[0] if i == 0 else 0) for i in range(3)]      # [x1 e1, grad g]
    rhs = grad(lambda y: y[0] * ff(y), x)
    rhs[0] -= 2 * ff(x)
    out["[x1 e1, grad g] - grad(x1 f) + 2 f e1 (largest component)"] = max(abs(lhs[i] - rhs[i]) for i in range(3))
    return {k: mp.nstr(val, 3) for k, val in out.items()}


def kubo_sign(n=7, beta=0.8, hbar=1.0, seed=3):
    rng = np.random.default_rng(seed)

    def herm():
        a = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        return (a + a.conj().T) / 2

    H, A, B = herm(), herm(), herm()
    E, U = np.linalg.eigh(H)
    rho = U @ np.diag(np.exp(-beta * E)) @ U.conj().T
    rho /= np.trace(rho).real
    Adot = 1j / hbar * (H @ A - A @ H)
    lam, wts = np.polynomial.legendre.leggauss(40)
    lam, wts = 0.5 * beta * (lam + 1), 0.5 * beta * wts
    K = 0.0
    for l, wt in zip(lam, wts):
        el = U @ np.diag(np.exp(l * E)) @ U.conj().T
        eml = U @ np.diag(np.exp(-l * E)) @ U.conj().T
        K += wt * np.trace(rho @ el @ Adot @ eml @ B)
    K /= beta
    return np.trace(rho @ (A @ B - B @ A)), 1j * hbar * beta * K


if __name__ == "__main__":
    print("(1) steel ball, a tonne at 1 m from its edge")
    for V in (4.4e4, 4.4e5):
        k, lost, inner, frac, ratio, wt = steel_ball(V)
        print(f"   V = {V / 1e3:.0f} km/s: edge kick {k:.3e} m/s; speed lost {lost:.3e}; internal part {inner:.3e} ({100 * frac:.2f}%);"
              f" (b/V)/(R/v_s) = {ratio:.3f}; omega b / V with omega = 2.64 v_s / R: {wt:.3f}")
    print("(2) two impulses a time dt apart: cross gain in one order minus the other, and 2 eps_g eps_h dt <{dQ_h/dt, dQ_g/dt}>")
    for eps, dt in ((1e-2, 1e-3), (1e-2, 1e-4), (1e-3, 1e-3), (1e-4, 1e-3)):     # the ratio tends to one as eps falls: terms of third order in eps remain
        a, b = two_impulses(eps, dt)
        print(f"   eps = {eps}, dt = {dt}: {a:+.6e}   {b:+.6e}   ratio {a / b:.6f}")
    print("(3) brackets on one relativistic particle (each should vanish)")
    for k, val in brackets().items():
        print(f"   {k}: {val}")
    print("(4) ground-state chance after the push g = (x-1)^2 - y^2: ln P_0 over -eps^2 Var Q / hbar^2")
    for eps in (0.3, 0.03):
        rows = L1.check_projector(eps)
        print(f"   eps = {eps}: " + "  ".join(f"hbar={h}: {math.log(p0) / math.log(gs):.4f}" for h, p0, gs, _, _ in rows))
    print("(5) Kubo: <[A, B]> and + i hbar beta K(dA/dt, B)")
    lhs, rhs = kubo_sign()
    print(f"   {lhs:.10f}   {rhs:.10f}")
