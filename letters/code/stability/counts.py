"""All counts for paired-tides.md.  Run: .venv/bin/python counts.py > counts.out"""
import math, time
from multiprocessing import Pool
from core import *
from exact import exact_count

G, c, hbar = 6.67430e-11, 2.99792458e8, 1.054571817e-34
lP2 = hbar * G / c ** 3

def dA(N):
    return (4 * math.pi / 3 / N) ** (1 / 3)

if __name__ == "__main__":
    pool = Pool(9)
    ex = lambda e, prot, tides="points": exact_count(e, prot, tides=tides, pool=pool, verbose=False)[0]

    print("== main table (Lam = ln 3) ==")
    print("SNR | N1 | single: pivot exact | pairs on sphere: pivot exact | ratio exact/(L/Lam)^3 | d/a | N2/N1 |"
          " single exact ratio, d/a, N2/N1 | pairs: volume-spread exact, harmonic-tide exact | N2pair/N2single")
    for e in (3, 6, 10, 12, 30, 70, 120):
        Ls = e * math.log(10); n1 = N1(Ls); x3 = (Ls / LAM3) ** 3
        sp, se = count_pivot(Ls, protocol="single"), ex(e, "single")
        pp, pe = count_pivot(Ls, protocol="pair"), ex(e, "pair")
        pv, ph = ex(e, "pair", "volume"), ex(e, "pair", "harmonic")
        print(f"1e{e} | {n1} | {sp} {se} | {pp} {pe} | {pe/x3:.4f} | {dA(pe):.4f} | {pe/n1:.2f} | "
              f"{se/x3:.4f} {dA(se):.4f} {se/n1:.2f} | {pv} {ph} | {pe/se:.2f}", flush=True)

    print("\n== kappa ==")
    print(f"integral: single {kappa_int(LAM3, 2):.5f}  pairs {kappa_int(LAM3, 1):.5f}")
    for Ls in (400, 800, 1600):
        print(f"pivot ratio at L = {Ls}: single {count_pivot(Ls, protocol='single')/(Ls/LAM3)**3:.4f}"
              f"  pairs {count_pivot(Ls, protocol='pair')/(Ls/LAM3)**3:.4f}", flush=True)
    print("cell-size coefficient (4pi/3kappa)^(1/3): single %.3f, pairs %.3f" % (
        (4 * math.pi / 3 / kappa_int(LAM3, 2)) ** (1 / 3), (4 * math.pi / 3 / kappa_int(LAM3, 1)) ** (1 / 3)))

    print("\n== R/d = 100 ==")
    def solve(target, prot, exact=True, lo=100.0, hi=600.0):
        f = (lambda L: ex(L / math.log(10), prot)) if exact else (lambda L: count_pivot(L, protocol=prot))
        while hi - lo > 0.05:
            mid = (lo + hi) / 2
            if f(mid) < target: lo = mid
            else: hi = mid
        return hi
    for d, ex_ in ((0.03, True), (0.01, False)):
        target = 4 * math.pi / 3 / d ** 3
        for prot in ("single", "pair"):
            L = solve(target, prot, ex_)
            print(f"d = {d} a ({target:.4g} cells), {prot} ({'exact' if ex_ else 'pivot'}): ln SNR = {L:.2f}, SNR = 10^{L/math.log(10):.1f}", flush=True)

    print("\n== sparseness: region radius l, stone l/3 read from 3 radii ==")
    regions = [("one metre", 1.0), ("Earth", 6.371e6), ("Sun", 6.957e8), ("Milky Way", 5e20), ("Hubble", 1.37e26)]
    for name, l in regions:
        S = math.pi * l * l / lP2
        for lab, snr in (("S/2pi", S / (2 * math.pi)), ("S/6pi", S / (6 * math.pi))):
            Ls = math.log(snr); e = Ls / math.log(10); n1 = N1(Ls)
            sp = count_pivot(Ls, protocol="single"); se = ex(e, "single"); pe = ex(e, "pair")
            print(f"{name:10s} S_BH {S:.2e} {lab} ln {Ls:6.1f} | N1 {n1} | single pivot {sp:.3e} exact {se:.3e} (N2/N1 {se/n1:.1f})"
                  f" | pairs exact {pe:.3e} (N2/N1 {pe/n1:.1f}, d/a {dA(pe):.4f}) | pair/single {pe/se:.2f}", flush=True)

    print("\n== Stretch: the Earth read from 3 radii ==")
    RE, ME = 6.371e6, 5.972e24
    l = 3 * RE
    for lab, snr in (("region ceiling l^2/2lP^2", l * l / 2 / lP2), ("Earth's own mass M c l/hbar", ME * c * l / hbar)):
        Ls = math.log(snr); e = Ls / math.log(10)
        sp = count_pivot(Ls, protocol="single"); se = ex(e, "single"); pe = ex(e, "pair")
        print(f"{lab}: SNR {snr:.2e}, ln {Ls:.1f}, L/Lam {Ls/LAM3:.1f}")
        for k, N in (("single pivot", sp), ("single exact", se), ("pairs exact", pe)):
            print(f"   {k}: N2 = {N:.3e}, ratio {N/(Ls/LAM3)**3:.4f}, d = {dA(N):.4f} R_E = {dA(N)*6371:.0f} km")
    pool.close()
