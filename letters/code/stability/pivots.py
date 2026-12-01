"""Pivot counts: single mass (reproduces the chapter) and pairs (points on the sphere; harmonic tides; residual only)."""
import math
from core import *

print("kappa integrals, Lam = ln 3:  c=2 (single) %.5f   c=1 (pairs) %.5f" % (kappa_int(LAM3, 2), kappa_int(LAM3, 1)))
for r in (1.2, 2, 3, 10):
    print("  R_c/a = %4.1f: kappa single %.4f, pairs %.4f" % (r, kappa_int(math.log(r), 2), kappa_int(math.log(r), 1)))
print()
print("%8s %7s | %8s %7s %6s | %8s %8s %8s %7s %6s %6s" % ("SNR", "N1", "single", "ratio", "d/a", "pair-pt", "pair-hm", "pair-res", "ratio", "d/a", "N2/N1"))
for e in (3, 6, 10, 12, 30, 70, 120):
    Ls = e * math.log(10)
    s = count_pivot(Ls, protocol="single")
    p = count_pivot(Ls, protocol="pair", tides="points")
    q = count_pivot(Ls, protocol="pair", tides="harmonic")
    r = count_pivot(Ls, protocol="pair_residual_only")
    n1 = N1(Ls)
    print("%8s %7d | %8d %7.4f %6.4f | %8d %8d %8d %7.4f %6.4f %6.2f   single N2/N1 %.2f" % (
        "1e%d" % e, n1, s, s / (Ls / LAM3) ** 3, (4 * math.pi / 3 / s) ** (1 / 3), p, q, r, p / (Ls / LAM3) ** 3,
        (4 * math.pi / 3 / p) ** (1 / 3), p / n1, s / n1))
print()
for Ls in (400, 800, 1600):
    s = count_pivot(Ls, protocol="single"); p = count_pivot(Ls, protocol="pair")
    print("L = %d: ratio single %.4f, pair %.4f" % (Ls, s / (Ls / LAM3) ** 3, p / (Ls / LAM3) ** 3))
