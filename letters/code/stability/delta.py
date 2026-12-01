"""The gap between the exact singular values of the pure paired operator (weights t^n) and the pivot formula, per unit
total degree n, delta(p) = [ln sigma_exact - ln sigma_pivot]/n at rung j = p n of sector L = (1 - 2p) n; then kappa with
the gap put back: kappa_exact = Lam^3 int (2/3)(1-2p) / (Lam + h(p) - delta(p))^3 dp."""
import math
import numpy as np
from multiprocessing import Pool
from scipy.integrate import quad
from rates import run
from core import log_piv_in, LAM3, h, kappa_int

if __name__ == "__main__":
    Lam = LAM3
    ps = [0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5]
    out = {}
    for n in (120, 240):
        jobs = []
        for p in ps:
            j = int(round(p * n)); L = n - 2 * j
            jobs.append((L, int(1.3 * j) + 25, Lam))   # truncation well beyond rung j
        with Pool(9) as pool:
            res = dict(pool.map(run, jobs))
        for p in ps:
            j = int(round(p * n)); L = n - 2 * j
            d = res[L][j] - (-(L + 2 * j) * Lam + float(log_piv_in(L, j)))
            out[(n, p)] = d / n
        print(f"n = {n}: " + "  ".join(f"p={p}: {out[(n,p)]:.5f}" for p in ps), flush=True)
    # extrapolate in 1/n (the O(ln n) term makes the per-n value drift like 1/n)
    dinf = {p: 2 * out[(240, p)] - out[(120, p)] for p in ps}
    print("extrapolated delta(p): " + "  ".join(f"{p}: {dinf[p]:.5f}" for p in ps))
    s = math.exp(-2 * Lam)
    print("check p = 1/2 against Grotzsch: (2Lam + ln4 - mu(t^2))/2 =", end=" ")
    from rates import grotzsch
    print(f"{(2*Lam + math.log(4) - float(grotzsch(s)))/2:.5f}")
    xs = np.array([0.0] + ps); ys = np.array([0.0] + [dinf[p] for p in ps])
    dfun = lambda p: float(np.interp(p, xs, ys))
    k_ex = Lam ** 3 * quad(lambda p: (2 / 3) * (1 - 2 * p) / (Lam + h(p) - dfun(p)) ** 3, 0, 0.5, limit=200)[0]
    k_hi = Lam ** 3 * quad(lambda p: (2 / 3) * (1 - 2 * p) / (Lam + h(p) - max(ys)) ** 3, 0, 0.5, limit=200)[0]
    print(f"kappa pairs: pivot {kappa_int(Lam, 1):.5f}, with delta(p) {k_ex:.5f}, with delta = max {k_hi:.5f}")
