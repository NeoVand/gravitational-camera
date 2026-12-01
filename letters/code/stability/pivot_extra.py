"""Pair pivot counts at the ceilings and the Stretch values (for comparison with the exact counts in counts.out)."""
import math
from core import count_pivot, LAM3
G, c, hbar = 6.67430e-11, 2.99792458e8, 1.054571817e-34
lP2 = hbar * G / c ** 3
for name, l in [("one metre", 1.0), ("Earth", 6.371e6), ("Sun", 6.957e8), ("Milky Way", 5e20), ("Hubble", 1.37e26)]:
    S = math.pi * l * l / lP2
    for lab, k in (("S/2pi", 2), ("S/6pi", 6)):
        Ls = math.log(S / (k * math.pi))
        print(f"{name:10s} {lab}: pair pivot {count_pivot(Ls, protocol='pair'):.4e}", flush=True)
RE, ME = 6.371e6, 5.972e24
for lab, snr in (("Stretch region", (3*RE)**2/2/lP2), ("Stretch Earth mass", ME*c*3*RE/hbar)):
    N = count_pivot(math.log(snr), protocol='pair')
    print(f"{lab}: pair pivot {N:.4e}, d = {(4*math.pi/3/N)**(1/3)*6371:.0f} km")
