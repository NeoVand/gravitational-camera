"""Two checks:
(A) Explicit numerical verification of Penrose/Rosen map, inverse Jacobian, metric continuity,
    d_u sqrt(-g) = 0 for harmonic H, and covariant stress transformation T_{v_hat u_hat} at u = 0+.
(B) Flat-space sphere with constant surface impedance Z = (1-r0)/(1+r0) across Z in [0.01, 100],
    plus the exact pure eikonal step-function moments Gamma_l'(w) = alpha Theta(w b - (l'+1/2)).

Run: .venv/bin/python letters/code/r27_flat_impedance_and_eikonal.py
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad, simpson
from scipy.special import spherical_jn, spherical_yn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from r22_hole_refined import poly_weight  # noqa: E402


def verify_penrose_proof():
    """Part A: verify Steps 1 and 3 of the proof of the energy formula numerically for a random harmonic H(x,y)."""
    rng = np.random.default_rng(42)
    # Random harmonic polynomial H = a(x^2-y^2) + 2bxy + c(x^3-3xy^2) + d(3x^2y-y^3)
    a, b, c, d = rng.normal(size=4)
    x0, y0 = 0.7, -0.4

    def H_fn(x, y):
        return a * (x**2 - y**2) + 2 * b * x * y + c * (x**3 - 3 * x * y**2) + d * (3 * x**2 * y - y**3)

    def gradH(x, y):
        hx = 2 * a * x + 2 * b * y + 3 * c * (x**2 - y**2) + 6 * d * x * y
        hy = -2 * a * y + 2 * b * x - 6 * c * x * y + 3 * d * (x**2 - y**2)
        return np.array([hx, hy])

    def hessH(x, y):
        hxx = 2 * a + 6 * c * x + 6 * d * y
        hxy = 2 * b - 6 * c * y + 6 * d * x
        hyy = -2 * a - 6 * c * x - 6 * d * y
        return np.array([[hxx, hxy], [hxy, hyy]])

    # 1. Check metric g_Rosen = J^T eta_hat J at finite u > 0 (must have g_uu = g_uv+1/2 = g_ui = 0 identically!)
    eta = np.array([[0, -0.5, 0, 0], [-0.5, 0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]])
    gH = gradH(x0, y0)
    HH = hessH(x0, y0)
    u_test = 0.13
    # Forward Jacobian J = d(u_hat, v_hat, x_hat, y_hat) / d(u, v, x, y) at (u_test, v, x0, y0)
    J_u = np.eye(4)
    J_u[1, 0] = 0.25 * float(gH @ gH)
    J_u[1, 2:] = gH + 0.5 * u_test * (HH @ gH)
    J_u[2:, 0] = 0.5 * gH
    J_u[2:, 2:] = np.eye(2) + 0.5 * u_test * HH
    g_rosen = J_u.T @ eta @ J_u
    g_expected = eta.copy()
    g_expected[2:, 2:] = np.eye(2) + u_test * HH + 0.25 * u_test**2 * (HH @ HH)
    err_metric = float(np.max(np.abs(g_rosen - g_expected)))

    # 2. Check det(g_ij) = (1 - (u^2/4)(hxx^2 + hxy^2))^2 -> d_u sqrt(-g)|_{u=0+} = 0
    det_gij = float(np.linalg.det(g_rosen[2:, 2:]))
    det_formula = (1.0 - 0.25 * u_test**2 * (HH[0, 0] ** 2 + HH[0, 1] ** 2)) ** 2
    err_det = abs(det_gij - det_formula)

    # 3. Check exact inverse Jacobian at u = 0+ and T_{v_hat u_hat}, T_{v_hat v_hat}
    J0 = np.eye(4)
    J0[1, 0] = 0.25 * float(gH @ gH)
    J0[1, 2:] = gH
    J0[2:, 0] = 0.5 * gH
    J0_inv_analytic = np.eye(4)
    J0_inv_analytic[1, 0] = 0.25 * float(gH @ gH)
    J0_inv_analytic[1, 2:] = -gH
    J0_inv_analytic[2:, 0] = -0.5 * gH
    err_inv = float(np.max(np.abs(J0_inv_analytic @ J0 - np.eye(4))))

    # Random symmetric T_{mu nu}
    A = rng.normal(size=(4, 4))
    T = 0.5 * (A + A.T)
    T_hat = J0_inv_analytic.T @ T @ J0_inv_analytic
    # T_vu = T[1,0], T_vi = T[1,2:], T_vv = T[1,1]
    pred_vu = T[1, 0] - 0.5 * float(gH @ T[1, 2:]) + 0.25 * float(gH @ gH) * T[1, 1]
    err_Tvu = abs(T_hat[1, 0] - pred_vu)
    err_Tvv = abs(T_hat[1, 1] - T[1, 1])

    # 4. Single-particle check: E = int (T_vu + T_vv) dv d^2x with int T_{v mu} dv d^2x = -p_mu
    # p^mu = (E0, px, py, pz) -> p_u = -(E0+pz)/2, p_v = -(E0-pz)/2, p_i = (px, py)
    E0, px, py, pz = 2.5, 0.4, -0.7, 0.9
    q = E0 - pz
    I_vu, I_vv, I_vi = 0.5 * (E0 + pz), 0.5 * (E0 - pz), -np.array([px, py])
    E_after = (I_vu + I_vv) - 0.5 * float(gH @ I_vi) + 0.25 * float(gH @ gH) * I_vv
    # Direct geodesic result: p'_perp = p_perp + (1/2) q gradH, q' = q, E' = (|p'_perp|^2 + m^2 + q^2)/(2q)
    # -> dE = (1/2) p_perp . gradH + (1/8) q |gradH|^2
    dE_geod = 0.5 * float(np.array([px, py]) @ gH) + 0.125 * q * float(gH @ gH)
    err_part = abs((E_after - E0) - dE_geod)

    print("=== Part A: numerical verification of the proof of the energy formula ===")
    print(f"  Rosen metric check at u={u_test}:         max error = {err_metric:.1e}")
    print(f"  det(g_ij) = (1 - u^2|H|^2/4)^2 check:    error     = {err_det:.1e}  (=> d_u sqrt(-g)|_0+ = 0)")
    print(f"  Inverse Jacobian J0^-1 J0 = I at u=0+:   max error = {err_inv:.1e}")
    print(f"  T_{{v_hat u_hat}} and T_{{v_hat v_hat}}:     errors    = {err_Tvu:.1e}, {err_Tvv:.1e}")
    print(f"  Single-particle dE vs geodesic formula:  error     = {err_part:.1e}")
    print()


def gamma_flat_Z(l, z, Z):
    j, y = spherical_jn(l, z), spherical_yn(l, z)
    dj, dy = spherical_jn(l, z, derivative=True), spherical_yn(l, z, derivative=True)
    h, dh = j + 1j * y, dj + 1j * dy
    u, up = z * h, h + z * dh
    return 4.0 * Z / np.abs(up + 1j * Z * u) ** 2


def flat_impedance_and_eikonal():
    print("=== Part B1: Pure Eikonal Step Function Gamma_l'(w) = alpha Theta(w b - (l'+1/2)) ===")
    c_step = []
    for k in range(1, 9):
        gk = 1.0 / (2 * k + 1)
        ls = np.arange(k + 1, 30001, dtype=float)
        L = ls + 0.5
        log_p = np.zeros_like(ls)
        for j in range(2, k + 1):
            log_p += np.log(ls * (ls + 1) - j * (j + 1))
        Sk = float(np.sum((2 * ls + 1) * np.exp(log_p - (2 * k + 1) * np.log(L)))) + 2.0 / (L[-1] + 0.5)
        c_step.append(k * k / (2 * math.pi) * Sk * gk)
    print("  c_step(k) = N_k / (alpha c^4 b^(2k+1) / G) for k=1..8:")
    print("   ", "  ".join(f"{v:.5f}" for v in c_step))
    R_step = [c_step[k] ** 2 / (c_step[k - 1] * c_step[k + 1]) for k in range(1, len(c_step) - 1)]
    print("  R_k = c_k^2/(c_{k-1} c_{k+1}) for k=2..7 (independent of alpha > 0!):")
    print("   ", "  ".join(f"{v:.5f}" for v in R_step))
    print()

    print("=== Part B2: Flat-Space Sphere With Constant Surface Impedance Z = (1-r0)/(1+r0) ===")
    LMAX = 32
    print(f"  {'Z':>8} {'r0':>7} {'alpha':>7} | {'n_1':>8} {'n_2':>8} {'n_3':>8} | {'R_2':>8} {'R_3':>8}")
    for Z in (0.01, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 10.0, 100.0):
        r0 = (1.0 - Z) / (1.0 + Z)
        alpha = 4.0 * Z / (1.0 + Z) ** 2
        ns = [1.0]
        for k in range(1, 5):
            power = 2 * k + 2
            ls = np.arange(k + 1, LMAX + 1)
            Jk = []
            for lp in ls:
                L = lp + 0.5
                z1 = np.geomspace(L / 200.0, 0.5 * L, 121, endpoint=False)
                z2 = np.linspace(0.5 * L, 2.5 * L, 241, endpoint=False)
                z3 = np.geomspace(2.5 * L, 40.0 * L, 121)
                I = (
                    simpson(gamma_flat_Z(lp, z1, Z) * z1 ** (1 - power), x=np.log(z1))
                    + simpson(gamma_flat_Z(lp, z2, Z) * z2 ** (-power), x=z2)
                    + simpson(gamma_flat_Z(lp, z3, Z) * z3 ** (1 - power), x=np.log(z3))
                    + alpha * z3[-1] ** (1 - power) / (power - 1)
                )
                Jk.append(I)
            Jk = np.array(Jk)
            T = float(np.sum(poly_weight(k, ls) * Jk))
            sel = ls >= 18
            Lf = ls[sel] + 0.5
            Tl = poly_weight(k, ls[sel]) * Jk[sel]
            c = np.polyfit(1.0 / Lf**2, Tl * Lf**2, 2)
            lt = np.arange(LMAX + 1, 200001) + 0.5
            T += float(np.sum(lt**-2 * np.polyval(c, 1.0 / lt**2))) + c[-1] / (lt[-1] + 0.5)
            ns.append(k * k / (2.0 * math.pi) * T)
        R2 = ns[2] ** 2 / (ns[1] * ns[3])
        R3 = ns[3] ** 2 / (ns[2] * ns[4])
        print(f"  {Z:8.3f} {r0:+7.3f} {alpha:7.4f} | {ns[1]:8.5f} {ns[2]:8.5f} {ns[3]:8.5f} | {R2:8.5f} {R3:8.5f}")


if __name__ == "__main__":
    verify_penrose_proof()
    flat_impedance_and_eikonal()
