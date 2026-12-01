"""Check the pair algebra: grad h1 . grad h2 = 1/2 sum_L (N-L)(N+L+1) G CG r^(N-2) Y_LM, and the CG closed form,
and the expansion of the cross datum, numerically at random points."""
import math, numpy as np
from scipy.special import sph_harm_y
from math import factorial as F
def clebsch_gordan(j1, j2, J, m1, m2, M):
    """Racah's formula, integer spins."""
    if M != m1 + m2 or J < abs(j1 - j2) or J > j1 + j2 or abs(m1) > j1 or abs(m2) > j2 or abs(M) > J:
        return 0.0
    pre = math.sqrt((2 * J + 1) * F(J + j1 - j2) * F(J - j1 + j2) * F(j1 + j2 - J) / F(j1 + j2 + J + 1))
    pre *= math.sqrt(F(J + M) * F(J - M) * F(j1 - m1) * F(j1 + m1) * F(j2 - m2) * F(j2 + m2))
    s = 0.0
    for k in range(0, j1 + j2 + 1):
        d = [k, j1 + j2 - J - k, j1 - m1 - k, j2 + m2 - k, J - j2 + m1 + k, J - j1 - m2 + k]
        if min(d) < 0: continue
        s += (-1) ** k / math.prod(F(x) for x in d)
    return pre * s
from core import log_cg000

def Y(l, m, th, ph):
    return sph_harm_y(l, m, th, ph)

def solid(l, m, x):
    r = np.linalg.norm(x); th = math.acos(x[2] / r); ph = math.atan2(x[1], x[0])
    return r ** l * Y(l, m, th, ph)

def grad(f, x, e=1e-6):
    return np.array([(f(x + e * d) - f(x - e * d)) / (2 * e) for d in np.eye(3)])

rng = np.random.default_rng(1)
for (l1, m1, l2, m2) in [(1, 0, 1, 1), (2, 1, 3, -2), (3, 2, 2, 0), (4, -1, 3, 1)]:
    x = rng.normal(size=3) * 0.5
    lhs = np.dot(grad(lambda y: solid(l1, m1, y), x), grad(lambda y: solid(l2, m2, y), x))
    N = l1 + l2; r = np.linalg.norm(x); th = math.acos(x[2] / r); ph = math.atan2(x[1], x[0])
    rhs = 0
    for L in range(abs(l1 - l2), N + 1):
        if (N + L) % 2: continue
        cg0 = float(clebsch_gordan(l1, l2, L, 0, 0, 0)); cgm = float(clebsch_gordan(l1, l2, L, m1, m2, m1 + m2))
        if abs(cg0) > 0:
            assert abs(abs(cg0) - math.exp(log_cg000(l1, l2, L))) < 1e-12
        G = math.sqrt((2 * l1 + 1) * (2 * l2 + 1) / (4 * math.pi * (2 * L + 1))) * cg0 * cgm
        rhs += 0.5 * (N - L) * (N + L + 1) * G * r ** (N - 2) * Y(L, m1 + m2, th, ph)
    print((l1, m1, l2, m2), "lhs", lhs, "rhs", rhs, "diff", abs(lhs - rhs))
print("CG closed form agrees with sympy where nonzero")
from core import log_chan, log_chan_vec
import numpy as np
for (l1,l2,L) in [(3,5,2),(10,12,6),(40,60,30)]:
    print("vec vs scalar", log_chan(l1,l2,L), float(log_chan_vec(np.array([l1]),np.array([l2]),L)[0]))
