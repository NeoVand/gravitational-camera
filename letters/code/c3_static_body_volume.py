#!/usr/bin/env python3
"""
c3_static_body_volume.py  (3 December 2026)
Checks for Letter C: the hidden function of a static body as the difference of its two potentials, the volume
of space it changes, and the form factor D.

Units G = c = 1.  A round body of unit radius in equilibrium with no gravity of its own:
    p_r(r) = 0.3 (1 - r^2)^3 (1 + r^2),   p_t = p_r + (r/2) p_r',   rho(r) = (1 - r^2)^2 (1 + r^2/2)   (free).

A  Omega(r) = (1/2) int_r^1 r' p_r dr':  Lap Omega = -T_kk/2;  U[T_kk] = 8 pi Omega, so Phi - Psi = -8 pi Omega,
   where Lap Phi = 4 pi (rho + T_kk) (clocks) and Lap Psi = 4 pi rho (lengths);  e = rho + T_kk/2 sources (Phi+Psi)/2
B  int Omega d^3x = (1/6) int r^2 p_r d^3x = -(1/4) int r^2 p d^3x   (so D = m int r^2 p = -4 m int Omega)
C  volume inside a sphere of given area, computed directly from the metric in harmonic gauge (the stress part of
   the metric by quadrature), against
       V_ex = 2 pi (M R^2 - int rho r^2)                                  (stresses drop out)
            = 2 pi (M R^2 - int e r^2) - 12 pi int Omega                  (dust of density e, plus the hidden shift)
D  algebra of the D term: zero on an on-shell transverse-traceless graviton; a contact term (1/4) Delta^2 D T'
   against a conserved source with trace T'
E  numbers quoted in the Letter

Run:  python letters/code/c3_static_body_volume.py
"""
import numpy as np
from numpy.polynomial import polynomial as P
from numpy.polynomial.legendre import leggauss

# ---------------------------------------------------------------- the body (polynomials in r)
x = P.Polynomial([0, 1])
pr = 0.3 * (1 - x**2)**3 * (1 + x**2)
pt = pr + 0.5 * x * pr.deriv()
rho = (1 - x**2)**2 * (1 + 0.5 * x**2)
Tkk = pr + 2 * pt
pbar = Tkk / 3
s = pr - pt
Om_anti = (0.5 * x * pr).integ()
Om = Om_anti(1.0) - Om_anti                       # Omega(r) = (1/2) int_r^1 r' p_r dr'


def vol(f):
    """int f(r) d^3x over the unit ball, f a polynomial in r."""
    F = (4 * np.pi * x**2 * f).integ()
    return F(1.0) - F(0.0)


def U_in(f, r):
    """U[f](r) = int f(x')/|x - x'| d^3x' for r <= 1, f a polynomial supported in the unit ball."""
    a = (x**2 * f).integ()
    b = (x * f).integ()
    return 4 * np.pi * ((a(r) - a(0.0)) / r + b(1.0) - b(r))


print("A. The hidden function of a round body")
for r in (0.2, 0.5, 0.8):
    lap = Om.deriv(2)(r) + 2 * Om.deriv()(r) / r
    print(f"  r = {r}: Lap Omega + T_kk/2 = {lap + 0.5 * Tkk(r):+.1e};  U[T_kk] - 8 pi Omega = "
          f"{U_in(Tkk, r) - 8 * np.pi * Om(r):+.1e}  (8 pi Omega = {8 * np.pi * Om(r):.4f})")
print(f"  int T_kk d^3x = {vol(Tkk):+.1e} (virial);  Omega(1) = {Om(1.0):+.1e}")

print("\nB. Its volume integral and the D term")
a1, a2, a3 = vol(Om), vol(x**2 * pr) / 6, -vol(x**2 * pbar) / 4
print(f"  int Omega = {a1:.12f};  (1/6) int r^2 p_r = {a2:.12f};  -(1/4) int r^2 p = {a3:.12f}")

# ---------------------------------------------------------------- C: volume inside a sphere of radius Rs
Rs = 1.5
M = vol(rho)
I_rho = vol(x**2 * rho)
e = rho + 0.5 * Tkk
I_e = vol(x**2 * e)

# stress part of the metric at the point Rs z^: U_zz = int T_zz(x')/|x - x'| d^3x', by quadrature
gr, wr = leggauss(120)
gm, wm = leggauss(120)
rr = 0.5 * (gr + 1)
Unn = 0.0
for ri, wi in zip(rr, 0.5 * wr):
    Tzz = pt(ri) + (pr(ri) - pt(ri)) * gm**2
    dist = np.sqrt(Rs**2 + ri**2 - 2 * Rs * ri * gm)
    Unn += wi * ri**2 * 2 * np.pi * np.sum(wm * Tzz / dist)
Unn_formula = 2 * vol(x**2 * s) / (15 * Rs**3)

# harmonic gauge: h_ij = 4 U[T_ij] + 2 delta_ij (U[rho] - U[T_kk]);  volume change = int (3 U[rho] - U[T_kk]) d^3x
gq, wq = leggauss(200)


def ball_int(fun, R):
    r = 0.5 * R * (gq + 1)
    return np.sum(0.5 * R * wq * 4 * np.pi * r**2 * np.array([fun(t) for t in r]))


def U_any(f, r):
    return U_in(f, r) if r <= 1 else vol(f) / r


dV = ball_int(lambda r: 3 * U_any(rho, r) - U_any(Tkk, r), 1.0) + \
     ball_int(lambda r: 0.0, 1.0)
# the shell 1 < r < Rs, where U[rho] = M/r and U[T_kk] = 0
dV += 3 * M * 2 * np.pi * (Rs**2 - 1.0)
h_ii = 6 * M / Rs
h_nn = 4 * Unn + 2 * M / Rs
dA = 4 * np.pi * Rs**2 * 0.5 * (h_ii - h_nn)
V_direct = dV - 0.5 * Rs * dA
V_rho = 2 * np.pi * (M * Rs**2 - I_rho)
V_split = 2 * np.pi * (M * Rs**2 - I_e) - 12 * np.pi * vol(Om)
print("\nC. Volume of space inside a sphere of given area (Rs = 1.5), minus the flat value")
print(f"  stress part of the metric at the sphere: quadrature {Unn:.12f}; multipole formula {Unn_formula:.12f}")
print(f"  directly from the metric            {V_direct:.10f}")
print(f"  2 pi (M R^2 - int rho r^2)          {V_rho:.10f}")
print(f"  2 pi (M R^2 - int e r^2) - 12 pi int Omega   {V_split:.10f}")
print(f"  the two parts of the last line: {2 * np.pi * (M * Rs**2 - I_e):.6f} and {-12 * np.pi * vol(Om):.6f}")

# ---------------------------------------------------------------- D: algebra of the D term
print("\nD. The D term against gravitons and against another body (signature - + + +)")
rng = np.random.default_rng(3)
eta = np.diag([-1.0, 1, 1, 1])
# on-shell graviton along z with momentum Delta = w (1, 0, 0, 1); TT polarizations
w = 0.7
Dl = np.array([w, 0, 0, w])
Dterm = np.outer(Dl, Dl) - eta * (Dl @ eta @ Dl)
for name, eps in (("plus", np.diag([0.0, 1, -1, 0])), ("cross", np.array([[0, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0.0]]))):
    print(f"  on-shell graviton, {name}: eps_mu_nu (Delta Delta - eta Delta^2)^mu^nu = {np.sum(eps * Dterm):+.1e}")
# exchange: T1 = (1/2)(q q - eta q^2) D, T2 conserved (q.T2 = 0), spacelike q
q = np.array([0.3, 0.9, -0.4, 0.5])
q_low = eta @ q
q2 = q @ q_low
Pj = np.eye(4) - np.outer(q, q_low) / q2             # projects out q: Pj^mu_nu q^nu = 0
S = rng.normal(size=(4, 4))
S = S + S.T
T2 = Pj @ S @ Pj.T                                  # T2^{mu nu} with q_mu T2^{mu nu} = 0
Dval = -1.3
T1 = 0.5 * (np.outer(q, q) - np.linalg.inv(eta) * q2) * Dval
low = lambda T: eta @ T @ eta
tr = lambda T: np.sum(eta * T)
exch = np.sum(T1 * low(T2)) - 0.5 * tr(T1) * tr(T2)
print(f"  conservation of the source: |q.T2| = {np.abs(q_low @ T2).max():.1e}")
print(f"  T1.T2 - (1/2) T1 T2 = {exch:.12f};  (1/4) q^2 D T2 = {0.25 * q2 * Dval * tr(T2):.12f}  (no pole in q^2)")

# ---------------------------------------------------------------- E: numbers
print("\nE. Numbers")
G, c, hbar = 6.67430e-11, 2.99792458e8, 1.054571817e-34
Om0 = c**4 / (8 * np.pi * G)
lP2 = G * hbar / c**3
mp = 1.67262192e-27
lam = hbar / (mp * c)
print(f"  Omega_0 = c^4/8 pi G = {Om0:.4e} N;  l_P^2 = {lP2:.4e} m^2;  proton hbar/mc = {lam:.4e} m")
for D in (-1.0, -3.87):
    dV = 3 * np.pi * D * lP2 * lam
    print(f"  D = {D}: 3 pi D l_P^2 hbar/mc = {dV:.3e} m^3 = {dV / lP2**1.5:.2e} Planck volumes;"
          f"  -(3/2) D (hbar/mc)^2 = {-1.5 * D * lam**2 * 1e30:.4f} fm^2")
Me, Re = 5.9722e24, 6.371e6
C = G * Me / (Re * c**2)
print(f"  uniform ball: Omega_c = (3/64 pi) G M^2/R^2, Omega_c/Omega_0 = (3/8)(GM/Rc^2)^2;"
      f" Earth {3 / (64 * np.pi) * G * Me**2 / Re**2:.2e} N, ratio {0.375 * C**2:.1e};  C = 0.2: {0.375 * 0.04:.3f}")
