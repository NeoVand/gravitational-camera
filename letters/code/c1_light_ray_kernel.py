#!/usr/bin/env python3
"""
c1_light_ray_kernel.py  (3 December 2026)
What do impulsive plane-fronted waves read of a stress tensor, and what stays hidden?

Letter B, Eq. (exact): a front along the null direction k leaves the energy (1/8) int |grad H|^2 N d^2x_perp,
N(x_perp) = int T_{mu nu} k^mu k^nu d lambda. Fronts of all profiles H (harmonic in the transverse plane), all
directions and all times therefore read the light ray transform of T.

  A  per wave vector p: the span of k (x) k over null k with k.p = 0
       spacelike p: rank 5 of 10; hidden = p v + v p (4) and eta (1): coordinate changes and a local rescaling
       conserved T (6 components): rank 5 of 6; hidden = p p - p^2 eta, the improvement term, i.e. the trace
       timelike p: nothing is read;  null p: one number
  B  static body, wave vector along z: read T00 + (T11+T22)/2, T01, T02, T11-T22, T12; hidden (1, -1, -1)
  C  explicit pair in position space: T and T + (d d - eta Box) Omega have the same null energy on every ray,
     the same first moment along it, and the same exterior field
  D  a round body in equilibrium: every ray weighs e = rho + p_r/2 + p_t (Letter B, Eq. (e)); its whole
     stress is the improvement term of Omega(r) = (1/2) int_r^R r' p_r dr'
  E  two dimensions: conservation with trace = a R gives the flux a kappa^2 / 2 (Christensen and Fulling)

Run:  python letters/code/c1_light_ray_kernel.py
"""
from math import gamma
import numpy as np
from scipy.linalg import null_space

rng = np.random.default_rng(11)
eta = np.diag([-1.0, 1.0, 1.0, 1.0])
SYM = [(a, b) for a in range(4) for b in range(a, 4)]


def flat(T):                                   # symmetric 4x4 -> 10 numbers, off-diagonals doubled
    return np.array([T[a, b] * (1 if a == b else 2) for a, b in SYM])


def null_rays(p, n=60):
    """Null vectors k with k.p = 0 (signature -+++). Empty for timelike p."""
    E = null_space((eta @ p).reshape(1, 4))    # columns span the orthogonal complement of p
    lam, V = np.linalg.eigh(E.T @ eta @ E)     # induced metric on it
    if lam[0] > -1e-12:
        return np.zeros((0, 4)), lam
    out = []
    for th in np.linspace(0, 2 * np.pi, n, endpoint=False):
        c = V @ np.array([1 / np.sqrt(-lam[0]), np.cos(th) / np.sqrt(lam[1]), np.sin(th) / np.sqrt(lam[2])])
        out.append(E @ c)
    return np.array(out), lam


def rank(M):
    s = np.linalg.svd(M, compute_uv=False)
    return int(np.sum(s > 1e-10 * s[0])) if s.size and s[0] > 0 else 0


print("=" * 78)
print("A. Per wave vector")
p = np.array([0.4, 0.3, -0.7, 1.1])
ks, lam = null_rays(p)
assert np.allclose([k @ eta @ k for k in ks], 0, atol=1e-12) and np.allclose(ks @ eta @ p, 0, atol=1e-12)
KK = np.array([np.outer(k, k)[tuple(zip(*SYM))] for k in ks])          # components k^a k^b, a <= b
print(f"  spacelike p (p.p = {p @ eta @ p:+.2f}): rank of the readings = {rank(KK)} of 10")
pl = eta @ p                                                            # p with lower indices
gauge = [flat(np.outer(pl, v) + np.outer(v, pl)) for v in np.eye(4)] + [flat(eta)]
print(f"    largest reading of p v + v p and of eta: {np.max(np.abs(KK @ np.array(gauge).T)):.1e};"
      f"  these five are independent: rank {rank(np.array(gauge))}")
Pr = np.eye(4) - np.outer(p, pl) / (p @ eta @ p)                        # projector off p (acts on upper index)
basis = []
for a, b in SYM:                                                        # conserved tensors: p^mu T_{mu nu} = 0
    S = np.zeros((4, 4)); S[a, b] = S[b, a] = 1.0
    basis.append(flat(Pr.T @ S @ Pr))
B6 = null_space(null_space(np.array(basis)).T).T if rank(np.array(basis)) < 10 else np.array(basis)
B6 = np.linalg.svd(np.array(basis), full_matrices=False)[2][:6]         # orthonormal basis of the 6-dim space
M = KK @ B6.T
print(f"  conserved T: {B6.shape[0]} components at this p, rank of the readings = {rank(M)}")
hid = null_space(M)[:, 0] @ B6
imp = flat(np.outer(pl, pl) - (p @ eta @ p) * eta)
cos = abs(hid @ imp) / (np.linalg.norm(hid) * np.linalg.norm(imp))
print(f"    the one hidden direction against p p - p^2 eta: cosine {cos:.12f};  its trace {np.trace(np.linalg.inv(eta) @ (np.outer(pl, pl) - (p @ eta @ p) * eta)):+.3f} (= -3 p.p)")
pt = np.array([1.3, 0.3, -0.2, 0.5])
print(f"  timelike p (p.p = {pt @ eta @ pt:+.2f}): induced metric on its complement has eigenvalues {np.round(null_rays(pt)[1], 3)}: no null ray, nothing read")
pn = np.array([1.0, 0.6, 0.0, 0.8])
En = null_space((eta @ pn).reshape(1, 4))
print(f"  null p: induced metric eigenvalues {np.round(np.linalg.eigvalsh(En.T @ eta @ En), 3)}: the only null ray is p itself, one number read")

print("\n" + "=" * 78)
print("B. Static body, wave vector along z: readings T00 + 2 n_a T0a + n_a n_b Tab over unit n in the x-y plane")
th = np.linspace(0, 2 * np.pi, 50, endpoint=False)
n1, n2 = np.cos(th), np.sin(th)
Mb = np.stack([np.ones_like(th), 2 * n1, 2 * n2, n1 * n1, 2 * n1 * n2, n2 * n2], axis=1)   # T00,T01,T02,T11,T12,T22
print(f"  rank {rank(Mb)} of 6;  hidden direction (T00, T01, T02, T11, T12, T22) = {np.round(null_space(Mb)[:, 0] / null_space(Mb)[0, 0], 6)}")
print("  so the readings are T00 + (T11+T22)/2, T01, T02, T11 - T22, T12")

# ----------------------------------------------------------------------------- polynomials in x, y, z
def padd(a, b, s=1.0):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0.0) + s * v
    return out


def pmul(a, b):
    out = {}
    for (i, j, k), u in a.items():
        for (l, m, n), v in b.items():
            out[(i + l, j + m, k + n)] = out.get((i + l, j + m, k + n), 0.0) + u * v
    return out


def pd(a, ax):
    out = {}
    for key, v in a.items():
        if key[ax]:
            nk = list(key); nk[ax] -= 1
            out[tuple(nk)] = out.get(tuple(nk), 0.0) + key[ax] * v
    return out


def pev(a, X):
    return sum(v * X[0]**i * X[1]**j * X[2]**k for (i, j, k), v in a.items())


def lap(a):
    return padd(padd(pd(pd(a, 0), 0), pd(pd(a, 1), 1)), pd(pd(a, 2), 2))


def pmax(a):
    return max((abs(v) for v in a.values()), default=0.0)


def ball_int(a):
    tot = 0.0
    for (i, j, k), v in a.items():
        if i % 2 == 0 and j % 2 == 0 and k % 2 == 0:
            tot += v * 2 * gamma((i + 1) / 2) * gamma((j + 1) / 2) * gamma((k + 1) / 2) / (gamma((i + j + k + 3) / 2) * (i + j + k + 3))
    return tot


R2 = {(2, 0, 0): 1.0, (0, 2, 0): 1.0, (0, 0, 2): 1.0}
ONE = {(0, 0, 0): 1.0}


def of_r2(coeffs):                              # sum c_m (r^2)^m as a polynomial in x, y, z
    out, pw = {}, dict(ONE)
    for c in coeffs:
        out = padd(out, pw, c)
        pw = pmul(pw, R2)
    return out


gx, gw = np.polynomial.legendre.leggauss(24)


def chord(fn, x0, n):
    b, c = x0 @ n, x0 @ x0 - 1.0
    s1, s2 = -b - np.sqrt(b * b - c), -b + np.sqrt(b * b - c)
    s = 0.5 * (s2 - s1) * gx + 0.5 * (s2 + s1)
    return 0.5 * (s2 - s1) * sum(w * fn(x0 + si * n, n) for si, w in zip(s, gw))


def random_lines(m):
    out = []
    while len(out) < m:
        x0 = rng.uniform(-1, 1, 3)
        if x0 @ x0 < 0.8:
            n = rng.normal(size=3)
            out.append((x0, n / np.linalg.norm(n)))
    return out


print("\n" + "=" * 78)
print("C. An explicit hidden change: dT = (d d - eta Box) Omega, Omega = (1 - r^2)^4 (1 + 0.3 x + 0.2 y z - 0.25 z^2)")
bump = of_r2(np.polynomial.polynomial.polypow([1.0, -1.0], 4))
Om = pmul(bump, {(0, 0, 0): 1.0, (1, 0, 0): 0.3, (0, 1, 1): 0.2, (0, 0, 2): -0.25})
dT00 = lap(Om)
dT = [[padd(pd(pd(Om, i), j), lap(Om), -1.0 if i == j else 0.0) for j in range(3)] for i in range(3)]
div = max(pmax(padd(padd(pd(dT[i][0], 0), pd(dT[i][1], 1)), pd(dT[i][2], 2))) for i in range(3))
print(f"  conservation, largest coefficient of d_j dT_ij: {div:.1e}   (dT00 = Lap Omega, dT_ij = d_i d_j Omega - delta_ij Lap Omega)")
lines = random_lines(300)
full = [chord(lambda X, n: pev(dT00, X) + sum(n[i] * n[j] * pev(dT[i][j], X) for i in range(3) for j in range(3)), x0, n) for x0, n in lines]
dens = [chord(lambda X, n: pev(dT00, X), x0, n) for x0, n in lines]
print(f"  null energy of dT along 300 random rays: largest |value| = {np.max(np.abs(full)):.1e};  of its density alone: up to {np.max(np.abs(dens)):.3f}")
# moments along the ray: the conserved charges after a front (energy, momentum, boosts, rotations) involve the
# zeroth and first moments of the null energy along each ray; the second moment is not a conserved charge
def chord_m(fn, x0, n, m):
    b, c = x0 @ n, x0 @ x0 - 1.0
    s1, s2 = -b - np.sqrt(b * b - c), -b + np.sqrt(b * b - c)
    s = 0.5 * (s2 - s1) * gx + 0.5 * (s2 + s1)
    return 0.5 * (s2 - s1) * sum(w * si**m * fn(x0 + si * n, n) for si, w in zip(s, gw))
fk = lambda X, n: pev(dT00, X) + sum(n[i] * n[j] * pev(dT[i][j], X) for i in range(3) for j in range(3))
mom1 = [chord_m(fk, x0, n, 1) for x0, n in lines[:100]]
mom2 = [chord_m(fk, x0, n, 2) - 2 * chord(lambda X, n: pev(Om, X), x0, n) for x0, n in lines[:100]]
print(f"  first moment along the ray: largest |value| = {np.max(np.abs(mom1)):.1e};  second moment minus 2 int Omega ds: {np.max(np.abs(mom2)):.1e}"
      f"  (so only the second moment, which is no conserved charge, would show it)")
harm = {"1": ONE, "x": {(1, 0, 0): 1.0}, "xy": {(1, 1, 0): 1.0}, "2z^2-x^2-y^2": {(0, 0, 2): 2.0, (2, 0, 0): -1.0, (0, 2, 0): -1.0},
        "x^3-3xy^2": {(3, 0, 0): 1.0, (1, 2, 0): -3.0}}
trace_sp = padd(padd(dT[0][0], dT[1][1]), dT[2][2])
m1 = max(abs(ball_int(pmul(dT00, h))) for h in harm.values())
m2 = max(abs(ball_int(pmul(padd(dT00, trace_sp), h))) for h in harm.values())
print(f"  exterior field: harmonic moments of dT00 up to {m1:.1e}, of dT00 + dT_kk up to {m2:.1e} (both potentials stay inside)")
print(f"  what changed: the trace -dT00 + dT_kk = -3 Lap Omega, e.g. at the origin {pev(padd(trace_sp, dT00, -1.0), np.zeros(3)):+.3f}; and e = dT00 + dT_kk/2 = 0 identically: {pmax(padd(dT00, trace_sp, 0.5)):.1e}")

print("\n" + "=" * 78)
print("D. A round body in equilibrium: p_r = 0.3 (1 - r^2)^3 (1 + r^2), p_t = p_r + (r/2) p_r'")
F = np.polynomial.polynomial.polymul(0.3 * np.polynomial.polynomial.polypow([1.0, -1.0], 3), [1.0, 1.0])   # p_r as a polynomial in t = r^2
dF = np.polynomial.polynomial.polyder(F)
p_r, slope = of_r2(F), of_r2(dF)                # (p_r - p_t)/r^2 = -F'(t)
p_t = padd(p_r, pmul(R2, slope))
xs = [{(1, 0, 0): 1.0}, {(0, 1, 0): 1.0}, {(0, 0, 1): 1.0}]
Tij = [[padd(pmul(pmul(xs[i], xs[j]), slope, ), {}, 0.0) for j in range(3)] for i in range(3)]
Tij = [[padd({k: -v for k, v in pmul(pmul(xs[i], xs[j]), slope).items()}, p_t, 1.0 if i == j else 0.0) for j in range(3)] for i in range(3)]
div = max(pmax(padd(padd(pd(Tij[i][0], 0), pd(Tij[i][1], 1)), pd(Tij[i][2], 2))) for i in range(3))
e_minus_rho = padd(p_t, p_r, 0.5)
diff = [chord(lambda X, n: sum(n[i] * n[j] * pev(Tij[i][j], X) for i in range(3) for j in range(3)) - pev(e_minus_rho, X), x0, n) for x0, n in lines]
print(f"  equilibrium, largest coefficient of d_j T_ij: {div:.1e}")
print(f"  along 300 random rays, int (T_ss - p_r/2 - p_t) ds: largest |value| = {np.max(np.abs(diff)):.1e}   (Letter B, Eq. (e))")
IF = np.polynomial.polynomial.polyint(F)        # Omega(t) = (1/4) int_t^1 F
OmR = of_r2(-0.25 * IF)
OmR = padd(OmR, ONE, 0.25 * np.polynomial.polynomial.polyval(1.0, IF))
resid = max(pmax(padd(padd(pd(pd(OmR, i), j), lap(OmR), -1.0 if i == j else 0.0), Tij[i][j], -1.0)) for i in range(3) for j in range(3))
print(f"  T_ij - (d_i d_j - delta_ij Lap) Omega with Omega = (1/2) int_r^1 r' p_r dr': largest coefficient {resid:.1e};  Omega(1) = {pev(OmR, np.array([1.0, 0, 0])):.1e}")

print("\n" + "=" * 78)
print("E. Two dimensions, ds^2 = -f dt^2 + dr^2/f, trace = a R with R = -f''. Conservation gives f T^r_r = -(a/4) f'^2 + C.")
print("   No flux coming in at infinity and regularity on the future horizon give the flux K = a kappa^2 / 2.")
a = 1.0 / (24 * np.pi)
for name, f, d1, d2, rh in (("f = 1 - 2/r", lambda r: 1 - 2 / r, lambda r: 2 / r**2, lambda r: -4 / r**3, 2.0),
                            ("f = (1 - 2/r)(1 - 0.6/r)", lambda r: (1 - 2 / r) * (1 - 0.6 / r),
                             lambda r: 2.6 / r**2 - 2.4 / r**3, lambda r: -5.2 / r**3 + 7.2 / r**4, 2.0)):
    kap = d1(rh) / 2
    K = a * kap**2 / 2
    Tuu = lambda r: 0.25 * (a * f(r) * d2(r) - 0.5 * a * d1(r)**2 + 4 * K)
    Tvv = lambda r: 0.25 * (a * f(r) * d2(r) - 0.5 * a * d1(r)**2)
    rs = rh * (1 + np.array([1e-2, 1e-3, 1e-4]))
    print(f"  {name}: kappa = {kap:.4f};  T_uu/f^2 near the horizon: {np.array2string(Tuu(rs) / f(rs)**2, precision=6)};"
          f"  T_vv at 1e6: {Tvv(1e6):.1e};  flux T_uu at 1e6: {Tuu(1e6):.6e} = (pi/12) T^2 with T = kappa/2pi: {np.pi / 12 * (kap / (2 * np.pi))**2:.6e}")
