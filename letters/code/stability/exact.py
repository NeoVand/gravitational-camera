"""Exact (multiple-precision) singular-value counts for the single-mass and the paired protocol.

Sector L: unknown f in L^2([0,1], r^2 dr); moments q_j = int f r^(L+2j) r^2 dr; Gin_jk = 1/(2L+2j+2k+3).
  pair  : data = W_Lj q_j in separate white-noise channels      -> sigma^2 = eig(W Gin W)
  single: data D(u) = sum_j w_j q_j u^(L+2j+2) in L^2([0,1],du) -> sigma^2 = eig(W Gout W Gin), Gout = 1/(2L+2j+2k+5)
Counted: (2L+1) x #{sigma > sigma_top / SNR}, sigma_top the largest over all sectors.
Usage: python exact.py pair|single e1 e2 ...   (SNR = 10^e)
"""
import math, sys, time
import mpmath as mp
from multiprocessing import Pool
from core import log_w_pair, log_w_single, LAM3, amp

def sector_ev(args):
    L, J, dps, protocol, Lam, tides = args
    mp.mp.dps = dps
    Gin = mp.matrix(J, J)
    for i in range(J):
        for k in range(J):
            Gin[i, k] = mp.mpf(1) / (2 * L + 2 * i + 2 * k + 3)
    if protocol == "pair":
        w = [mp.e ** mp.mpf(log_w_pair(L, j, Lam, tides)) for j in range(J)]
        M = mp.matrix(J, J)
        for i in range(J):
            M[i, i] = w[i] ** 2
    else:
        w = [mp.e ** mp.mpf(log_w_single(L, j, Lam)) for j in range(J)]
        M = mp.matrix(J, J)
        for i in range(J):
            for k in range(J):
                M[i, k] = w[i] * w[k] / (2 * L + 2 * i + 2 * k + 5)
    C = mp.cholesky(Gin)
    H = C.T * M * C
    ev = mp.eigsy(H, eigvals_only=True)
    return L, sorted([ev[i] for i in range(J)], reverse=True)

def rungs_pivot(L, Ls, protocol, Lam, tides, ref):
    n = 0
    for j in range(400):
        a = amp(L, j, Lam, protocol, tides)
        if a - ref + Ls > 0:
            n = j + 1
        elif a - ref + Ls < -40:
            break
    return n

def exact_count(e, protocol="pair", Lam=LAM3, tides="points", extra=10, pool=None, verbose=True):
    Ls = e * math.log(10)
    ref = amp(0, 0, Lam, protocol, tides)
    jobs = []
    for L in range(int(Ls / Lam) + 5):
        if -L * Lam + 15 < -Ls:      # sector far below threshold even at j = 0
            break
        J = rungs_pivot(L, Ls, protocol, Lam, tides, ref) + extra
        dps = int(2 * Ls / math.log(10) + 1.6 * J + 60)
        jobs.append((L, J, dps, protocol, Lam, tides))
    jobs.sort(key=lambda x: -x[1] * x[2])
    res = dict(pool.map(sector_ev, jobs, chunksize=1))
    top = max(res[L][0] for L in res)
    thr = top / mp.mpf(10) ** (2 * e)
    per = {L: sum(1 for x in res[L] if x > thr) for L in res}
    full = [L for L in res if per[L] == len(res[L])]
    if full and verbose:
        print("   warning: truncation reached in sectors", full[:5])
    tot = sum((2 * L + 1) * per[L] for L in per)
    topL = max(res, key=lambda L: res[L][0])
    return tot, per, topL, res

if __name__ == "__main__":
    protocol = sys.argv[1]
    with Pool(9) as pool:
        for e in [int(x) for x in sys.argv[2:]]:
            t0 = time.time()
            tot, per, topL, res = exact_count(e, protocol, pool=pool)
            Ls = e * math.log(10)
            print(f"{protocol} SNR 1e{e}: exact N2 = {tot}  ratio {tot/(Ls/LAM3)**3:.4f}  d/a {(4*math.pi/3/tot)**(1/3):.4f}"
                  f"  top in sector {topL}  rungs L=0: {per[0]}  ({time.time()-t0:.0f}s)", flush=True)
