"""Exact singular values of the pure moment operator f -> (t^(L+2j) q_j)_j (no polynomial weights) against the pivot
formula t^(L+2j) beta_Lj, and the L = 0 rate against the Grotzsch modulus mu(t^2) (Widom / Fisher-Micchelli)."""
import math, sys
import mpmath as mp
from multiprocessing import Pool
from core import log_piv_in, LAM3, h

def run(args):
    L, J, Lam = args
    mp.mp.dps = int((L + 2 * J) * (Lam + 0.8) / math.log(10) + 1.7 * J + 60)
    t = mp.e ** (-mp.mpf(Lam))
    G = mp.matrix(J, J)
    for i in range(J):
        for k in range(J):
            G[i, k] = t ** (2 * L + 2 * i + 2 * k) * 3 / mp.mpf(2 * L + 2 * i + 2 * k + 3)
    ev = mp.eigsy(G, eigvals_only=True)
    ev = sorted([ev[i] for i in range(J)], reverse=True)
    return L, [float(mp.log(x) / 2) for x in ev]

def grotzsch(r):
    r = mp.mpf(r)
    return mp.pi / 2 * mp.ellipk(1 - r * r) / mp.ellipk(r * r)

if __name__ == "__main__":
    Lam = LAM3
    s = math.exp(-2 * Lam)
    mu = float(grotzsch(s))
    print(f"t^2 = {s:.5f}: Grotzsch mu(t^2) = {mu:.6f}; pivot rate per rung 2 Lam + ln 4 = {2*Lam+math.log(4):.6f};"
          f" difference {2*Lam+math.log(4)-mu:.6f}; t^4/4 = {s*s/4:.6f}")
    J = 90
    Ls = [0, 10, 30, 60, 100, 160, 240]
    with Pool(7) as pool:
        res = dict(pool.map(run, [(L, J, Lam) for L in Ls]))
    for L in Ls:
        ex = res[L]
        pv = [-(L + 2 * j) * Lam + float(log_piv_in(L, j)) for j in range(J)]
        rows = []
        for j in (5, 10, 20, 40, 60, 80):
            if j >= J - 5: continue
            n = L + 2 * j; p = j / n
            d = ex[j] - pv[j]
            loc_ex = ex[j - 1] - ex[j]; loc_pv = pv[j - 1] - pv[j]
            rows.append(f"j={j:2d} p={p:.3f} dln={d:+.3f} (per n {d/n:+.5f}) local rate ex {loc_ex:.4f} pv {loc_pv:.4f}")
        print(f"L = {L}:"); print("   " + "\n   ".join(rows))
