"""Check 1d: the convention of the reflecting surface (Table III of the null-front Letter).

An independent integration of the Regge-Wheeler equation in r*, from the surface outward, with
d psi / d r* = -i w Z psi and Z = (1 - r0) / (1 + r0); the absorbed fraction is compared with
f1b_reflecting_surface.gamma_z at the same Z and at 1/Z. Near the surface psi = A e^(-i w r*) + B e^(+i w r*) and
B / A is printed where V << w^2 holds (high frequency), to show that it is +r0. Units G = c = M = 1.
Run: .venv/bin/python letters/code/f1d_surface_convention.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reference"))
sys.path.insert(0, str(HERE))
import f1b_reflecting_surface as f1b  # noqa: E402

R = 2.1


def gamma_direct(l, w, Z, rmax=4000.0):
    def rhs(r, y):                               # y = (psi, d psi / d r*), independent variable r
        f = 1.0 - 2.0 / r
        V = f * (l * (l + 1) / r**2 - 6.0 / r**3)
        return [y[1] / f, (V - w * w) * y[0] / f]
    sol = solve_ivp(rhs, (R, rmax), [1.0 + 0j, -1j * w * Z], method="DOP853", rtol=1e-11, atol=1e-13)
    psi, dpsi = sol.y[0, -1], sol.y[1, -1]
    # at large r: psi = a_in e^(-i w r*) + a_out e^(+i w r*) up to 1/r corrections; flux conservation gives Gamma
    a_in = 0.5 * (psi - dpsi / (1j * w))
    a_out = 0.5 * (psi + dpsi / (1j * w))
    return 1.0 - abs(a_out) ** 2 / abs(a_in) ** 2, Z / abs(a_in) ** 2


if __name__ == "__main__":
    print("l    w     r0     Z     | Gamma: independent (1 - |out/in|^2), independent (Z / |a_in|^2), f1b at Z, f1b at 1/Z")
    for l, w in ((2, 0.25), (2, 0.4), (3, 0.5), (4, 0.8)):
        for r0 in (0.55, -0.55):
            Z = (1 - r0) / (1 + r0)
            g1, g2 = gamma_direct(l, w, Z)
            print(f"{l}  {w:5.2f}  {r0:+.2f}  {Z:6.4f} |  {g1:.6f}  {g2:.6f}  {f1b.gamma_z(l, w, Z):.6f}  {f1b.gamma_z(l, w, 1 / Z):.6f}")
    print("at the surface, by construction: psi'/psi = -i w (A - B)/(A + B) = -i w Z, so B/A = (1 - Z)/(1 + Z) = r0:")
    for r0 in (0.55, -0.55):
        Z = (1 - r0) / (1 + r0)
        print(f"   r0 = {r0:+.2f}: Z = {Z:.4f}, (1 - Z)/(1 + Z) = {(1 - Z) / (1 + Z):+.4f}")
