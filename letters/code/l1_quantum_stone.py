"""L1. The quantum stone: one particle of mass m in a plane, in a potential with no symmetry, on a sinc-DVR grid.

Exterior observables: the harmonic moments Q_h = m h(x) and the energy H. Checks, in this order:
  (a) the push: <H> after exp(i eps Q_g / hbar) minus before = eps <dQ_g/dt> + (eps^2 / 2) int rho |grad g|^2,
      for a state that is not stationary, at two values of hbar;
  (b) no push, ground state: Re <0| Q_h (H - E0) Q_g |0> = (hbar^2 / 2) int rho grad h . grad g;
  (c) thermal state: Kubo's correlation of dQ_h/dt and dQ_g/dt = kT int rho_T grad h . grad g at every kT, while
      the ordinary symmetrised correlation equals it only when kT is large;
  (e) the chance of finding the ground state after the push, against hbar, at a fixed push.
Run: .venv/bin/python letters/code/l1_quantum_stone.py
"""
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh

M = 1.3


def grid(n, L):
    x = np.linspace(-L, L, n)
    return x, x[1] - x[0]


def kinetic_1d(n, a, hbar):
    i = np.arange(n)
    d = i[:, None] - i[None, :]
    safe = np.where(d == 0, 1, d)
    t = np.where(d == 0, np.pi**2 / 3, 2.0 * (-1.0) ** d / safe**2)
    return hbar**2 / (2 * M * a * a) * t


def potential(X, Y):
    return 0.5 * X**2 + 0.85 * Y**2 + 0.1 * X**4 + 0.05 * Y**4 + 0.2 * X * Y + 0.1 * X**3


HARMONIC = {
    "x2-y2": (lambda X, Y: X**2 - Y**2, lambda X, Y: (2 * X, -2 * Y)),
    "2xy": (lambda X, Y: 2 * X * Y, lambda X, Y: (2 * Y, 2 * X)),
    "x3-3xy2": (lambda X, Y: X**3 - 3 * X * Y**2, lambda X, Y: (3 * X**2 - 3 * Y**2, -6 * X * Y)),
}


def dense_h(n, L, hbar):
    x, a = grid(n, L)
    X, Y = np.meshgrid(x, x, indexing="ij")
    T = kinetic_1d(n, a, hbar)
    I = np.eye(n)
    H = np.kron(T, I) + np.kron(I, T) + np.diag(potential(X, Y).ravel())
    return H, X.ravel(), Y.ravel()


def grad_dot(hname, gname, X, Y):
    hx, hy = HARMONIC[hname][1](X, Y)
    gx, gy = HARMONIC[gname][1](X, Y)
    return hx * gx + hy * gy


def check_push(hbar, n=40, L=5.0):
    H, X, Y = dense_h(n, L, hbar)
    E, U = np.linalg.eigh(H)
    psi = U[:, 0] + 0.6j * U[:, 1] + 0.3 * U[:, 3]
    psi /= np.linalg.norm(psi)
    out = []
    for gname in ("x2-y2", "x3-3xy2"):
        g = HARMONIC[gname][0](X, Y)
        Qg = M * g
        comm = H @ (Qg * psi) - Qg * (H @ psi)                      # [H, Q_g] psi
        qdot = (1j / hbar * np.vdot(psi, comm)).real
        inertia = M * np.sum(np.abs(psi) ** 2 * grad_dot(gname, gname, X, Y))
        for eps in (0.02, 0.05):
            kicked = np.exp(1j * eps * Qg / hbar) * psi
            dE = (np.vdot(kicked, H @ kicked) - np.vdot(psi, H @ psi)).real
            out.append((gname, eps, dE, eps * qdot + 0.5 * eps**2 * inertia))
    return out


def check_sum_rules(hbar=1.0, n=40, L=5.0):
    H, X, Y = dense_h(n, L, hbar)
    E, U = np.linalg.eigh(H)
    rows = []
    names = list(HARMONIC)
    Q = {k: U.T @ ((M * HARMONIC[k][0](X, Y))[:, None] * U) for k in names}       # matrix elements in the eigenbasis
    dE = E[:, None] - E[None, :]
    for hname, gname in (("x2-y2", "x2-y2"), ("x2-y2", "x3-3xy2"), ("2xy", "2xy"), ("x3-3xy2", "x3-3xy2")):
        rho0 = M * U[:, 0] ** 2
        lhs = np.sum((E - E[0]) * Q[hname][0, :] * Q[gname][:, 0])
        rhs = 0.5 * hbar**2 * np.sum(rho0 * grad_dot(hname, gname, X, Y))
        rows.append(("ground", hname, gname, lhs, rhs, None))
        for kT in (0.3, 1.0, 3.0):
            w = np.exp(-(E - E[0]) / kT)
            p = w / w.sum()
            rhoT = M * (U**2 @ p)
            target = kT * np.sum(rhoT * grad_dot(hname, gname, X, Y))
            dp = p[None, :] - p[:, None]                                         # p_n - p_m
            kubo = kT / hbar**2 * np.sum(dE * dp * Q[hname] * Q[gname].T)
            qdh, qdg = dE * Q[hname] / hbar, dE * Q[gname] / hbar                # |(dQ/dt)_mn| = dE Q_mn / hbar
            sym = np.sum(p[:, None] * qdh * qdg)                                 # Re sum_mn p_m Qdot_mn Qdot_nm (real basis)
            rows.append((f"kT={kT}", hname, gname, kubo, target, sym / target))
    return rows


def ground_state(n, L, hbar):
    x, a = grid(n, L)
    X, Y = np.meshgrid(x, x, indexing="ij")
    T = kinetic_1d(n, a, hbar)
    V = potential(X, Y)

    def apply(v):
        f = v.reshape(n, n)
        return (T @ f + f @ T + V * f).ravel()

    E, v = eigsh(LinearOperator((n * n, n * n), matvec=apply, dtype=float), k=1, which="SA")
    return E[0], v[:, 0], X.ravel(), Y.ravel(), apply


def check_projector(eps=0.3):
    rows = []
    for hbar, n in ((1.0, 48), (0.5, 64), (0.25, 96), (0.125, 128)):
        E0, psi, X, Y, apply = ground_state(n, 4.0, hbar)
        Qg = M * ((X - 1.0) ** 2 - Y**2)                           # a tide whose gradient does not vanish at the particle
        kicked = np.exp(1j * eps * Qg / hbar) * psi
        p0 = abs(np.vdot(psi, kicked)) ** 2
        dE = (np.vdot(kicked, apply(kicked.real) + 1j * apply(kicked.imag))).real - E0
        classical = 0.5 * eps**2 * M * np.sum(psi**2 * 4 * ((X - 1.0) ** 2 + Y**2))
        var = np.sum(psi**2 * Qg**2) - np.sum(psi**2 * Qg) ** 2
        rows.append((hbar, p0, np.exp(-(eps**2) * var / hbar**2), dE, classical))
    return rows


if __name__ == "__main__":
    print("(a) the push: energy gained, and eps <dQ/dt> + (eps^2/2) int rho |grad g|^2")
    for hbar in (1.0, 0.5):
        for gname, eps, dE, pred in check_push(hbar):
            print(f"   hbar={hbar:<4} g={gname:<8} eps={eps:<5} gained {dE:+.8f}  formula {pred:+.8f}  diff {dE - pred:+.1e}")
    print("(b), (c) sum rules without a push")
    for state, h, g, lhs, rhs, ratio in check_sum_rules():
        extra = "" if ratio is None else f"   ordinary correlation / target = {ratio:.4f}"
        print(f"   {state:<7} h={h:<8} g={g:<8} lhs {lhs:+.6f}  rhs {rhs:+.6f}  rel {abs(lhs - rhs) / abs(rhs):.1e}{extra}")
    print("(e) after the same push (eps = 0.3, g = (x-1)^2 - y^2): chance of the ground state, and the mean energy gained")
    for hbar, p0, gauss, dE, classical in check_projector():
        print(f"   hbar={hbar:<6} P(ground) {p0:.3e}  exp(-eps^2 Var Q / hbar^2) {gauss:.3e}   gained {dE:.6f}  (eps^2/2) int rho |grad g|^2 {classical:.6f}")
