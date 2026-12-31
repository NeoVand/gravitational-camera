"""What a reading costs (Section cost): one look at three bodies, and the blur that an energy buys.

    python paper/figures/fig_cost.py        (from the repository root)

Writes paper/figures/cost.pdf and .svg with the helpers of make_figures.py. Numbers from reference/gravcam/cost.py
and capacity.py (the cut-off q_c).

(a) int rho / |x - y|^4 dV over M / y^4, for a uniform ball and a thin shell of radius R (cost.look); one for a point.
(b) The blur 4.43 / q_c of a flat array against the energy (15 pi / 64) hbar^2 SNR^2 / m z^2 it leaves in a point of 70
kg a metre away (cost.array_snr).
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_figures as mf  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from gravcam import capacity, cost, readings  # noqa: E402
from gravcam.constants import c  # noqa: E402

M, Z = 70.0, 1.0
KELVIN = 3500.0 * M                      # J, one kelvin for a person at 3.5 kJ per kilogram and kelvin


def blur(energy: float) -> float:
    return math.degrees(4.43 / capacity.cutoff(cost.array_snr(energy, M, Z)))


def cost_figure():
    mf.setup_fonts()
    fig = plt.figure(figsize=(mf.COL, 4.1))
    ax = fig.add_axes([0.15, 0.60, 0.80, 0.37])
    ball, shell = readings.uniform_layer(1.0, 0.0, 1.0, n=60), [(1.0, 1.0)]
    y = np.linspace(1.06, 4.0, 600)
    ax.plot([1.0, 4.0], [1, 1], color=mf.DIM, lw=mf.CURVE, ls="--")
    ax.text(3.95, 0.90, "point", color=mf.DIM, ha="right", va="top", fontsize=7.5)
    for body, colour, name, at in ((ball, mf.ACCENT2, "ball", (1.25, 1.62)), (shell, mf.ACCENT, "shell", (1.62, 2.95))):
        v = np.array([cost.look(body, t) * t**4 for t in y])
        keep = v < 6.0
        ax.plot(y[keep], v[keep], color=colour, lw=mf.CURVE)
        ax.plot([1.5], [cost.look(body, 1.5) * 1.5**4], "o", color=colour, ms=3.4)
        ax.text(*at, name, color=colour, fontsize=7.5, ha="left" if name == "shell" else "center", va="center")
    ax.set_xlim(1.0, 4.0)
    ax.set_ylim(0, 6)
    ax.set_xlabel(r"distance of the reading, $y/R$")
    ax.set_ylabel("energy left, point $=1$")
    ax.text(0.98, 0.95, "(a)", transform=ax.transAxes, ha="right", va="top", fontsize=8)

    bx = fig.add_axes([0.15, 0.10, 0.80, 0.37])
    e = np.logspace(-64, math.log10(M * c * c), 300)
    bx.plot(np.log10(e), [blur(t) for t in e], color=mf.ACCENT, lw=mf.CURVE)
    marks = ((cost.array_energy(1e6, M, Z), r"$\mathrm{SNR}=10^{6}$", (2.0, 0.6), "left"),
             (KELVIN, "one kelvin", (-1.5, 2.1), "right"), (M * c * c, "rest energy", (0.0, 4.6), "right"))
    for energy, name, (dx, dy), ha in marks:
        x0, y0 = math.log10(energy), blur(energy)
        bx.plot([x0], [y0], "o", color=mf.ACCENT, ms=3.4, clip_on=False)
        bx.text(x0 + dx, y0 + dy, name, fontsize=7.5, color=mf.DIM, ha=ha, va="center")
    for energy, dy in ((KELVIN, 1.6), (M * c * c, 4.0)):
        x0, y0 = math.log10(energy), blur(energy)
        bx.plot([x0, x0], [y0 + 0.45, y0 + dy], color=mf.FAINT, lw=0.5)
    bx.set_xlim(-64, math.log10(M * c * c))
    bx.set_ylim(0, 25)
    ticks = [-60, -45, -30, -15, 0, 15]
    bx.set_xticks(ticks)
    bx.set_xticklabels([rf"$10^{{{t}}}$" if t else "1" for t in ticks])
    bx.set_yticks([0, 5, 10, 15, 20, 25])
    bx.set_yticklabels([rf"${t}^\circ$" for t in (0, 5, 10, 15, 20, 25)])
    bx.set_xlabel("energy left in the person (J)")
    bx.set_ylabel("blur")
    bx.text(0.98, 0.95, "(b)", transform=bx.transAxes, ha="right", va="top", fontsize=8)
    for a in (ax, bx):
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
    mf.centre(fig)
    mf.trim(fig)
    mf.save(fig, "cost", web=True)


if __name__ == "__main__":
    cost_figure()
