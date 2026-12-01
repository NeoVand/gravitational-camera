"""Figure 2 of the shell-theorem Letter: the mean energy gained and the probability of the ground state after one
push, against hbar, from l1_quantum_stone.py. (Figure 1 is drawn by make_letter_a_fig1.py.)

Run: .venv/bin/python letters/code/make_letter_a_figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
SCRIPTS = OUT
sys.path.insert(0, str(SCRIPTS))
import l1_quantum_stone as l1  # noqa: E402

# Palette and styling from paper/figures/make_figures.py
INK = "#1c1a16"
DIM = "#5d5a52"
FAINT = "#8b877d"
ACCENT = "#b0560a"
ACCENT2 = "#2a67ad"
RULE = "#c9c4b8"
PAGE = "#fffffe"

COL = 3.4
DASH = (0, (3.2, 1.8))
DOT = (0, (1.1, 1.1))


def setup_fonts() -> None:
    plt.rcParams.update({
        "text.usetex": True,
        "text.latex.preamble": r"\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath,amssymb}",
        "font.family": "serif",
        "font.size": 8.5,
        "axes.labelsize": 8.5,
        "axes.titlesize": 8.5,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.2,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.6,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "text.color": INK,
        "lines.linewidth": 1.15,
        "lines.scale_dashes": False,
        "path.simplify": False,
        "legend.frameon": False,
        "savefig.transparent": False,
        "savefig.facecolor": PAGE,
    })


def eval_point(hbar: float, eps: float = 0.3) -> tuple[float, float, float]:
    """Return (P_0, gaussian_approx, dE) from l1_quantum_stone at given hbar."""
    # Choose grid resolution and domain scaled cleanly for accuracy at small hbar
    if hbar >= 0.5:
        n, L = 56, 4.5
    elif hbar >= 0.2:
        n, L = 84, 4.0
    elif hbar >= 0.1:
        n, L = 128, 3.6
    else:
        n, L = 160, 3.0
    E0, psi, X, Y, apply = l1.ground_state(n, L, hbar)
    Qg = l1.M * ((X - 1.0) ** 2 - Y**2)
    kicked = np.exp(1j * eps * Qg / hbar) * psi
    p0 = float(abs(np.vdot(psi, kicked)) ** 2)
    dE = float((np.vdot(kicked, apply(kicked.real) + 1j * apply(kicked.imag))).real - E0)
    classical_formula = float(0.5 * eps**2 * l1.M * np.sum(psi**2 * 4.0 * ((X - 1.0) ** 2 + Y**2)))
    assert abs(dE - classical_formula) < 1e-11, f"Identity mismatch at hbar={hbar}: {dE} vs {classical_formula}"
    var = float(np.sum(psi**2 * Qg**2) - np.sum(psi**2 * Qg) ** 2)
    gauss = float(np.exp(-(eps**2) * var / (hbar**2)))
    return p0, gauss, dE


def make_fig2() -> None:
    eps = 0.3
    # Classical hbar -> 0 limit at minimum (0, 0) of V(x,y): |grad g(0,0)|^2 = 4, dE_cl = 0.5 * eps^2 * M * 4 = 0.234
    dE_cl = 0.5 * eps**2 * l1.M * 4.0

    # Verify the four headline benchmarks of l1_quantum_stone.py
    bench_hbars = np.array([1.0, 0.5, 0.25, 0.125])
    bench_refs = [
        (0.7260, 0.434310),
        (0.5613, 0.343017),
        (0.3440, 0.291582),
        (0.1321, 0.263731),
    ]
    bench_p0, bench_dE = [], []
    for hb, (ref_p0, ref_dE) in zip(bench_hbars, bench_refs):
        p0, g0, dE = eval_point(float(hb), eps)
        assert abs(p0 - ref_p0) < 5e-4, f"P0 mismatch at hbar={hb}: {p0} vs {ref_p0}"
        assert abs(dE - ref_dE) < 5e-5, f"dE mismatch at hbar={hb}: {dE} vs {ref_dE}"
        bench_p0.append(p0)
        bench_dE.append(dE)
        print(f"  fig2 bench hbar={hb:6.3f}: P0={p0:.4f} (gauss {g0:.4f}), dE={dE:.6f}, dE/dE_cl={dE/dE_cl:.4f}")

    hbars = np.geomspace(0.055, 1.15, 22)
    p0s, g0s, dEs = [], [], []
    for hb in hbars:
        p0, g0, dE = eval_point(float(hb), eps)
        p0s.append(p0)
        g0s.append(g0)
        dEs.append(dE)
    p0s = np.array(p0s)
    g0s = np.array(g0s)
    dE_norm = np.array(dEs) / dE_cl
    bench_dE_norm = np.array(bench_dE) / dE_cl

    fig, ax = plt.subplots(figsize=(COL, 2.38))
    fig.subplots_adjust(left=0.165, right=0.975, top=0.945, bottom=0.175)

    # Quiet classical-limit rule at 1 and subtle warm tint above it
    ax.axhline(1.0, color=RULE, lw=0.75, zorder=1)
    ax.fill_between(hbars, 1.0, dE_norm, color=ACCENT, alpha=0.12, lw=0, zorder=1)

    # Mean energy gained (normalized to classical limit)
    ax.plot(hbars, dE_norm, color=ACCENT, lw=1.25, solid_capstyle="butt", zorder=4)
    ax.plot(bench_hbars, bench_dE_norm, "o", color=ACCENT, ms=3.2, mew=0, zorder=5)

    # Ground-state probability P_0 and Gaussian estimate
    ax.plot(hbars, g0s, color=DIM, lw=0.85, linestyle=DASH, zorder=2)
    ax.plot(hbars, p0s, color=ACCENT2, lw=1.25, solid_capstyle="butt", zorder=3)
    ax.plot(bench_hbars, bench_p0, "s", color=ACCENT2, ms=3.2, mfc=PAGE, mec=ACCENT2, mew=0.85, zorder=5)

    # Direct colour-matched labels (zero legend box, matching paper/figures/ house style!)
    ax.text(0.115, 1.48, r"mean energy, $\Delta E / \Delta E_{\mathrm{cl}}$",
            fontsize=7.0, color=ACCENT, ha="left", va="bottom")
    ax.text(0.060, 0.87, r"classical limit", fontsize=6.8, color=DIM, ha="left", va="top")
    ax.text(0.072, 0.25, "ground-state\n" + r"probability, $P_0$",
            fontsize=7.0, color=ACCENT2, ha="left", va="bottom")
    ax.text(0.28, 0.145, r"$\exp(-\epsilon^2\,\mathrm{Var}\,Q_g/\hbar^2)$",
            fontsize=6.9, color=DIM, ha="left", va="top")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.055, 1.15)
    ax.set_ylim(5.5e-3, 2.75)
    ax.set_xticks([0.0625, 0.125, 0.25, 0.5, 1.0])
    ax.set_xticklabels([r"$1/16$", r"$1/8$", r"$1/4$", r"$1/2$", r"$1$"])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_yticks([1e-2, 1e-1, 1.0])
    ax.set_yticklabels([r"$0.01$", r"$0.1$", r"$1$"])
    ax.set_xlabel(r"$\hbar$", labelpad=2.0)
    ax.set_ylabel(r"$\Delta E / \Delta E_{\mathrm{cl}}$ and $P_0$")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    out_path = OUT / "fig2_quantum_stone.pdf"
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Wrote {out_path} ({COL:.2f} x 2.38 in, aspect = {COL / 2.38:.3f}, APS equiv = {150/(COL/2.38)+20:.1f} words)")


if __name__ == "__main__":
    setup_fonts()
    make_fig2()
