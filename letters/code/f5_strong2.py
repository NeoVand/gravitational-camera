"""Check 5, the frequency quadrature near x_c = 1 (quadrupole alone, gamma = 80): ny = 96 and 144.
Run: .venv/bin/python letters/code/f5_strong2.py
"""
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f5_flyby_direct as F  # noqa: E402
import f5_curve as C  # noqa: E402
import f5_strong as T  # noqa: E402

if __name__ == "__main__":
    print("l = 2 alone:  x_c  gamma  ny   direct / law   model (n = 200, 400)   direct / model - 1   seconds")
    with Pool(9) as pool:
        for xc, gamma, ny in ((0.5, 80.0, 96), (0.5, 80.0, 144), (1.0, 80.0, 96), (1.0, 80.0, 144), (0.3, 80.0, 96)):
            t0 = time.time()
            mod, mod2 = C.model_l(xc, 2), C.model_l(xc, 2, n=400)
            le, lo = F.law(gamma)
            r = T.absorbed(pool, gamma, gamma / xc, ny) / (le + lo)
            print(f"{xc:5.2f} {gamma:5.0f} {ny:3d}   {r:.6f}   {mod:.6f} {mod2:.6f}   {r / mod2 - 1:+.2e}   {time.time() - t0:.0f}", flush=True)
