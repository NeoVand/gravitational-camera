"""Figures 1 and 3 of the paper on null energies and the stress tensor, in the visual language of figure 1
(make_paper_c_fig2.py).

Figure 1: the wave vectors at which the light ray transform samples a stress tensor.  A null direction
    k = (1, n) samples the Fourier transform on the hyperplane omega = c q.n, so the sampled wave vectors
    are the spacelike ones, |omega|/c < |q|; the timelike ones are reached by analytic continuation in q.

Figure 3: a black hole in the cavity of a stressed shell (wall from 10 to 20 GM/c^2), to lowest order in
    GM/ac^2.  (a) the radial pressure of the two shells that are compared, p_r = P sin^4 and p_r = 0;
    (b) the function of their difference, Omega(r) = (1/2) int_r^b x p_r dx, which is constant from the
    horizon to the wall although the stress tensor vanishes there.

Output: figure1.pdf and figure3.pdf, beside this file (and a .png of each)
Run:    python letters/code/make_paper_c_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate

from make_paper_c_fig2 import (ACCENT, ACCENT2, COL, CURVE, DASH, DIM, FAINT, INK, RULE, clean_spines,
                                   panel_title, setup_fonts)

HERE = Path(__file__).resolve().parent
OUT = HERE
TINT = "#f3e3d0"     # light tint of the accent, for the sampled region
TINT2 = "#e4ecf5"    # light tint of the second accent, for the wall of the shell


def make_fig2() -> None:
    fig, ax = plt.subplots(figsize=(COL, 2.55))
    fig.subplots_adjust(left=0.135, right=0.955, top=0.955, bottom=0.165)
    clean_spines(ax)
    qmax, wmax = 3.0, 2.0
    q = np.linspace(0, qmax, 200)
    cone = np.minimum(q, wmax)
    ax.fill_between(q, -cone, cone, color=TINT, lw=0, zorder=0)
    ax.plot([0, wmax], [0, wmax], color=INK, lw=CURVE)
    ax.plot([0, wmax], [0, -wmax], color=INK, lw=CURVE)
    ax.axhline(0, color=RULE, lw=0.6, zorder=1)
    # one frequency: the part of the line that is sampled, and the part that is not
    w0 = 1.1
    ax.plot([w0, qmax], [w0, w0], color=ACCENT, lw=CURVE)
    ax.plot([0, w0], [w0, w0], color=ACCENT2, lw=CURVE, ls=DASH)
    ax.plot([w0], [w0], marker="o", ms=2.6, color=INK, zorder=5)
    ax.set_xlim(0, qmax)
    ax.set_ylim(-wmax, wmax)
    ax.set_xticks([0, 1, 2, 3])
    ax.set_yticks([-2, -1, 0, 1, 2])
    ax.set_xlabel(r"wave number $|\mathbf q|$ (arbitrary units)")
    ax.set_ylabel(r"frequency $\omega/c$ (same units)")
    ax.text(2.98, 0.74, r"spacelike: sampled", color=ACCENT, fontsize=7.6, va="center", ha="right")
    ax.text(2.98, 0.48, r"by null lines", color=ACCENT, fontsize=7.6, va="center", ha="right")
    ax.text(0.08, 1.80, r"timelike: reached only by", color=ACCENT2, fontsize=7.6, va="center")
    ax.text(0.08, 1.55, r"continuation in $\mathbf q$", color=ACCENT2, fontsize=7.6, va="center")
    ax.text(1.30, -1.62, r"$p^2=0$", color=INK, fontsize=7.6, va="center", ha="right")
    ax.text(2.98, -0.10, r"static bodies, $\omega=0$", color=DIM, fontsize=7.0, va="top", ha="right")
    ax.text(2.98, w0 + 0.10, r"one frequency", color=DIM, fontsize=7.0, va="bottom", ha="right")
    fig.savefig(OUT / "figure1.pdf")
    fig.savefig(HERE / "paper_c_figure2.png", dpi=400)
    plt.close(fig)


def make_fig3() -> None:
    a, b, rh = 10.0, 20.0, 2.0
    r = np.linspace(0.0, 26.0, 1301)
    s = np.sin(np.pi * (r - a) / (b - a))
    pr = np.where((r > a) & (r < b), s**4, 0.0)

    def omega(x):
        if x >= b:
            return 0.0
        lo = max(x, a)
        val, _ = integrate.quad(lambda y: y * np.sin(np.pi * (y - a) / (b - a)) ** 4, lo, b)
        return 0.5 * val

    om = np.array([omega(x) for x in r])
    omc = 3.0 / 32.0 * (b * b - a * a)
    assert abs(omega(5.0) - omc) < 1e-9
    om = om / omc

    fig, (a0, a1) = plt.subplots(2, 1, figsize=(COL, 3.30), sharex=True)
    fig.subplots_adjust(left=0.135, right=0.955, top=0.935, bottom=0.115, hspace=0.34)
    for ax in (a0, a1):
        clean_spines(ax)
        ax.axvspan(a, b, color=TINT2, lw=0, zorder=0)
        ax.axvspan(0, rh, color="#d9d5cb", lw=0, zorder=0)
        ax.set_xlim(0, 26)
        ax.set_xticks([2, 10, 20])
        ax.set_ylim(-0.08, 1.28)
        ax.set_yticks([0, 0.5, 1.0])

    out = r >= rh
    a0.plot(r[out], pr[out], color=ACCENT, lw=CURVE)
    a0.plot(r[out], 0 * r[out], color=INK, lw=CURVE, ls=DASH)
    a0.set_ylabel(r"radial pressure $/\,P$")
    panel_title(a0, r"(a) Two shells with the same $e$")
    a0.text(15.0, 1.13, r"stressed shell", color=ACCENT, fontsize=7.6, va="center", ha="center")
    a0.text(15.0, 0.11, r"$p_r=0$", color=INK, fontsize=7.6, va="center", ha="center")
    a0.text(6.0, 0.62, r"vacuum", color=DIM, fontsize=7.0, va="center", ha="center")
    a0.text(23.0, 0.62, r"vacuum", color=DIM, fontsize=7.0, va="center", ha="center")
    a0.text(1.0, 0.62, r"hole", color=DIM, fontsize=7.0, va="center", ha="center", rotation=90)

    a1.plot(r[out], om[out], color=ACCENT2, lw=CURVE)
    a1.set_ylabel(r"$\Delta\Omega\,/\,\Delta\Omega_c$")
    a1.set_xlabel(r"areal radius $r\,c^2/GM$")
    panel_title(a1, r"(b) The function $\Delta\Omega$ of their difference")
    a1.text(6.0, 1.13, r"constant", color=ACCENT2, fontsize=7.6, va="center", ha="center")
    a1.text(23.0, 0.11, r"zero", color=ACCENT2, fontsize=7.6, va="center", ha="center")
    a1.text(15.0, 1.13, r"wall of the shell", color=DIM, fontsize=7.0, va="center", ha="center")
    a1.text(1.0, 0.62, r"hole", color=DIM, fontsize=7.0, va="center", ha="center", rotation=90)
    a1.annotate(r"horizon", xy=(rh, 1.0), xytext=(3.4, 0.62), fontsize=7.0, color=DIM, va="center",
                arrowprops=dict(arrowstyle="-", color=DIM, lw=0.5, shrinkA=1.5, shrinkB=1.5))

    fig.savefig(OUT / "figure3.pdf")
    fig.savefig(HERE / "paper_c_figure3.png", dpi=400)
    plt.close(fig)


if __name__ == "__main__":
    setup_fonts()
    make_fig2()
    make_fig3()
    print("wrote figure1.pdf and figure3.pdf")
