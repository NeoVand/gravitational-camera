"""Figure 2 of the paper on null energies and the stress tensor: a round body with stresses, its three densities
and its two potentials.

Same visual language as make_letter_b_figures.py (Latin Modern, burnt orange and steel blue, thin rules, direct
labels, no legend box).

The body (radius R, test matter in flat space, linear theory for its field):
    e(r)     = e_c (1 - r^2/R^2)                      what the fronts weigh
    Omega(r) = Omega_c (1 - r^2/R^2)^3,  Omega_c = e_c R^2/36   the hidden function
    T_00 = e + Lap Omega,   T_kk = -2 Lap Omega,   T_00 + T_kk = e - Lap Omega
    Lap Psi = (4 pi G/c^2) T_00,   Lap Phi = (4 pi G/c^2)(T_00 + T_kk),   Psi - Phi = (8 pi G/c^2) Omega
It obeys the weak, dominant and strong energy conditions (asserted below).

Output: fig1_two_potentials.pdf, beside this file  (single column, 3.40 x 3.30 in)
Run:    python letters/code/make_paper_c_fig2.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent

INK = "#1c1a16"
DIM = "#5d5a52"
FAINT = "#8b877d"
ACCENT = "#b0560a"
ACCENT2 = "#2a67ad"
RULE = "#c9c4b8"
PAGE = "#fffffe"
COL = 3.4
CURVE = 1.15
DASH = (0, (3.2, 1.8))


def setup_fonts() -> None:
    plt.rcParams.update({
        "text.usetex": True,
        "text.latex.preamble": r"\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath,amssymb}",
        "font.family": "serif",
        "font.size": 8.5,
        "axes.labelsize": 8.2,
        "axes.titlesize": 8.5,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.6,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "text.color": INK,
        "lines.linewidth": CURVE,
        "lines.scale_dashes": False,
        "path.simplify": False,
        "savefig.transparent": False,
        "savefig.facecolor": PAGE,
    })


def panel_title(ax, text: str) -> None:
    ax.set_title(text, loc="left", fontsize=8.3, color=INK, pad=4.5)


def clean_spines(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


OMC = 1.0 / 36.0


def e_of(r):
    return np.where(r < 1, 1 - r**2, 0.0)


def lap_omega(r):
    return np.where(r < 1, OMC * (1 - r**2) * (42 * r**2 - 18), 0.0)


def omega(r):
    return np.where(r < 1, OMC * (1 - r**2)**3, 0.0)


def mean_potential(r):
    """(Phi + Psi)/2 in units of G e_c R^2/c^2: the potential of the density e."""
    inside = -4 * np.pi * (0.25 - r**2 / 6 + r**4 / 20)
    outside = -4 * np.pi * (2.0 / 15.0) / np.maximum(r, 1e-9)
    return np.where(r < 1, inside, outside)


def make_fig1() -> None:
    r = np.linspace(0, 1.5, 751)
    e = e_of(r)
    lap = lap_omega(r)
    T00 = e + lap
    act = e - lap
    Tkk = -2 * lap
    # radial and tangential stress, for the energy conditions
    pr = np.where(r < 1, 12 * OMC * (1 - r**2)**2, 0.0)
    pt = np.where(r < 1, 12 * OMC * (1 - r**2) * (1 - 3 * r**2), 0.0)
    assert np.allclose(pr + 2 * pt, Tkk, atol=1e-12)
    assert (T00 >= -1e-12).all() and (act >= -1e-12).all()
    assert (np.abs(pr) <= T00 + 1e-12).all() and (np.abs(pt) <= T00 + 1e-12).all()
    W = mean_potential(r)
    Psi = W + 4 * np.pi * omega(r)
    Phi = W - 4 * np.pi * omega(r)

    fig, (a0, a1) = plt.subplots(2, 1, figsize=(COL, 3.30), sharex=True)
    fig.subplots_adjust(left=0.135, right=0.955, top=0.935, bottom=0.115, hspace=0.34)

    for ax in (a0, a1):
        clean_spines(ax)
        ax.axvline(1.0, color=RULE, lw=0.6, zorder=0)
        ax.set_xlim(0, 1.5)
        ax.set_xticks([0, 0.5, 1.0, 1.5])

    # (a) densities
    ins = r <= 1.0
    a0.plot(r[ins], act[ins], color=ACCENT, lw=CURVE)
    a0.plot(r[ins], T00[ins], color=ACCENT2, lw=CURVE)
    a0.plot(r[ins], e[ins], color=INK, lw=CURVE, ls=DASH)
    a0.set_ylim(0, 1.75)
    a0.set_yticks([0, 0.5, 1.0, 1.5])
    a0.set_ylabel(r"density $/\,e_c$")
    panel_title(a0, r"(a) Three densities of one body")
    a0.text(0.16, 1.60, r"$T_{00}+T_{kk}$: clocks", color=ACCENT, fontsize=7.6, va="center")
    a0.text(0.50, 0.98, r"$e$: rays", color=INK, fontsize=7.6, va="center")
    a0.text(0.03, 0.30, r"$T_{00}$: lengths", color=ACCENT2, fontsize=7.6, va="center")
    a0.text(1.02, 1.43, r"surface", color=DIM, fontsize=7.0, va="center")

    # (b) potentials
    out = r >= 1.0
    a1.plot(r[ins], -Phi[ins], color=ACCENT, lw=CURVE)
    a1.plot(r[ins], -Psi[ins], color=ACCENT2, lw=CURVE)
    a1.plot(r[ins], -W[ins], color=INK, lw=CURVE, ls=DASH)
    a1.plot(r[out], -W[out], color=INK, lw=CURVE)
    a1.set_ylim(0.8, 3.8)
    a1.set_yticks([1, 2, 3])
    a1.set_ylabel(r"potential $/\,(-Ge_cR^2/c^2)$")
    a1.set_xlabel(r"radius $r/R$")
    panel_title(a1, r"(b) Its two potentials")
    a1.text(0.16, 3.62, r"$\Phi$: clocks", color=ACCENT, fontsize=7.6, va="center")
    a1.text(0.03, 2.50, r"$\Psi$: lengths", color=ACCENT2, fontsize=7.6, va="center")
    a1.text(0.50, 3.00, r"$\tfrac12(\Phi+\Psi)$: rays", color=INK, fontsize=7.6, va="center")
    a1.text(1.02, 3.20, r"$\Phi=\Psi$", color=DIM, fontsize=7.0, va="center")

    fig.savefig(OUT / "fig1_two_potentials.pdf")
    fig.savefig(OUT / "fig1_two_potentials.png", dpi=400)
    plt.close(fig)
    print("centre: T00 =", float(T00[0]), " T00+Tkk =", float(act[0]), " -Phi, -Psi, -mean =",
          float(-Phi[0]), float(-Psi[0]), float(-W[0]))


if __name__ == "__main__":
    setup_fonts()
    make_fig1()
