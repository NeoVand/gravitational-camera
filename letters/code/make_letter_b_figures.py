"""Generate both publication figures for the null-front Letter.

Styled in the exact visual language of paper/figures/fig_hole_response.py and
paper/figures/make_figures.py: Latin Modern LaTeX typography, warm burnt-orange
accent (#b0560a) and steel-blue secondary (#2a67ad), quiet thin rules (#c9c4b8),
subtle tinted highlight regions, sentence-case panel titles, and direct colour-matched
curve labels with no legend boxes or cramped insets.

All data are loaded directly from verified outputs/grids on disk in
letters/code/ (never legacy reference/gravcam/bhmodes.py).

Outputs (in letters/code/):
  - fig1_ratios.pdf  (single-column, 3.40 x 3.15 in, two stacked panels (a)-(b))
  - fig2_flyby.pdf   (single-column, 3.40 x 3.10 in, two stacked panels (a)-(b))

Run: .venv/bin/python letters/code/make_letter_b_figures.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import simpson
from scipy.special import kn

OUT = Path(__file__).resolve().parent
SCRIPTS = OUT
sys.path.insert(0, str(OUT.parents[1] / "reference"))
sys.path.insert(0, str(SCRIPTS))
import f2_kerr_axis_front as f2  # noqa: E402
import r22_hole_refined as r22  # noqa: E402

# Palette and line weights from paper/figures/make_figures.py
INK = "#1c1a16"
DIM = "#5d5a52"
FAINT = "#8b877d"
ACCENT = "#b0560a"
ACCENT2 = "#2a67ad"
RULE = "#c9c4b8"
PAGE = "#fffffe"

COL = 3.4
CURVE = 1.15
CURVE2 = 0.80
DASH = (0, (3.2, 1.8))
DOT = (0, (1.1, 1.1))
DASHDOT = (0, (3.5, 1.4, 1.0, 1.4))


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
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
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


def load_f1_surface_r2():
    """Parse R/r_s and R_2 (both parities averaged) directly from f1_output.txt."""
    Rs, R2s = [], []
    text = (SCRIPTS / "f1_output.txt").read_text().splitlines()
    in_table = False
    for line in text:
        if line.startswith("  R/r_s"):
            in_table = True
            continue
        if in_table:
            if "the hole" in line or not line.strip():
                break
            parts = line.replace("|", " ").split()
            Rs.append(float(parts[0]))
            R2s.append(float(parts[7]))
    flat_R = None
    for line in text:
        if line.strip().startswith("R_2..R_5:"):
            parts = line.split(":")[1].split("(")[0].split()
            flat_R = [float(x) for x in parts]
    assert len(Rs) == 9 and flat_R is not None
    return np.array(Rs), np.array(R2s), np.array(flat_R)


def load_f1b_reflect_r2():
    """Parse r_0 = +0.55 and -0.55 R_2 values directly from f1b_output_phase.txt."""
    vals = {}
    for line in (SCRIPTS / "f1b_output_phase.txt").read_text().splitlines():
        s = line.strip()
        if s.startswith("0.55") or s.startswith("-0.55"):
            parts = s.replace("|", " ").split()
            vals[float(parts[0])] = float(parts[7])
    assert 0.55 in vals and -0.55 in vals
    return vals[0.55], vals[-0.55]


def make_fig1() -> None:
    # 1. Schwarzschild ratios from r22_gamma_grids.npz (matches r22_output.txt)
    grids = r22.load()
    N_bh, _ = r22.moments(grids, 7)
    R_bh = np.array(r22.ratios(N_bh))  # k = 1..6

    # 2. Kerr a = 0.99M ratios from f2_kerr_0.99.npz (matches f2_report.py)
    d99 = np.load(SCRIPTS / "f2_kerr_0.99.npz")
    T99 = f2.terms(0.99, {k: d99[k] for k in d99.files})
    N_kerr = f2.moments(T99, "both")
    R_kerr = np.array(r22.ratios(N_kerr))  # k = 1..3

    # 3. Absorbing surfaces, flat-space black sphere, and R=1.05 r_s reflecting surfaces
    surf_R, surf_R2, flat_R = load_f1_surface_r2()  # flat_R is k = 2..5
    r2_plus, r2_minus = load_f1b_reflect_r2()       # 0.963, 1.158 at R = 1.05 r_s

    # 4. Uniform elastic sphere (exact analytical moments for any causal sound speed)
    ks_sph = np.arange(2, 7)
    R_sph = (2.0 * ks_sph * (2.0 * ks_sph + 5.0)) / ((2.0 * ks_sph + 2.0) * (2.0 * ks_sph + 3.0))

    H = 3.22
    fig = plt.figure(figsize=(COL, H))
    # Explicit layout matching fig_hole_response.py precision with generous inter-panel gap
    left, width = 0.165, 0.805
    ax1 = fig.add_axes([left, 0.585, width, 0.345])
    ax2 = fig.add_axes([left, 0.110, width, 0.320])

    # --- Panel (a): Moment ratios R_k across k = 2..6 ---
    ax1.axhline(1.0, color=RULE, lw=0.75, zorder=1)
    # Everything above one is excluded for test matter: tint the half-plane, not the hole's curve
    ks_bh = np.arange(2, 7)
    ax1.axhspan(1.0, 1.335, color=ACCENT, alpha=0.07, lw=0, zorder=0)

    # Flat-space black sphere
    ks_flat = np.arange(2, 6)
    ax1.plot(ks_flat, flat_R, color=DIM, lw=0.85, linestyle=DASH, zorder=2)
    ax1.plot(ks_flat, flat_R, "s", color=DIM, ms=3.0, mfc=PAGE, mec=DIM, mew=0.75, zorder=3)

    # Uniform elastic sphere
    ax1.plot(ks_sph, R_sph, color=DIM, lw=0.85, zorder=2)
    ax1.plot(ks_sph, R_sph, "o", color=DIM, ms=2.4, mew=0, zorder=3)

    # Schwarzschild hole (principal curve)
    ax1.plot(ks_bh, R_bh[1:6], color=ACCENT, lw=CURVE, solid_capstyle="butt", zorder=4)
    ax1.plot(ks_bh, R_bh[1:6], "o", color=ACCENT, ms=3.1, mew=0, zorder=5)

    # Kerr at a = 0.99 GM/c^2: open diamonds set 0.12 to the right of k = 2, 3, so that the hole's points show
    ax1.plot([2.12, 3.12], R_kerr[1:3], "D", color=ACCENT2, ms=3.4, mfc=PAGE, mec=ACCENT2, mew=0.9, zorder=6)

    # Direct colour-matched labels (zero legend box, zero overlaps!)
    ax1.text(3.15, 1.132, r"black sphere, flat space", fontsize=7.0, color=DIM, ha="left", va="bottom")
    ax1.text(6.36, 1.310, r"excluded for test matter", fontsize=6.8, color=DIM, ha="right", va="top")
    ax1.text(6.36, 1.018, r"Schwarzschild", fontsize=7.0, color=ACCENT, ha="right", va="bottom")
    ax1.text(2.20, 0.975, r"Kerr, $a=0.99$", fontsize=6.9, color=ACCENT2, ha="left", va="top")
    ax1.plot([2.13, 2.2], [1.062, 0.979], color=ACCENT2, lw=0.5, zorder=5)
    ax1.text(5.10, 0.922, r"uniform sphere", fontsize=7.0, color=DIM, ha="center", va="top")

    ax1.set_xlim(1.75, 6.45)
    ax1.set_ylim(0.835, 1.335)
    ax1.set_xticks([2, 3, 4, 5, 6])
    ax1.set_yticks([0.9, 1.0, 1.1, 1.2, 1.3])
    ax1.set_yticklabels([r"$0.9$", r"$1.0$", r"$1.1$", r"$1.2$", r"$1.3$"])
    ax1.set_xlabel(r"moment order, $k$", labelpad=2.0)
    ax1.set_ylabel(r"$R_k = N_k^2 / (N_{k-1} N_{k+1})$")
    clean_spines(ax1)
    panel_title(ax1, r"(a) transverse moment ratios across degrees")

    # --- Panel (b): Absorbing and reflecting surfaces at k = 2 vs radius R/r_s ---
    ax2.axhline(1.0, color=RULE, lw=0.75, zorder=1)
    ax2.axhline(flat_R[0], color=DIM, lw=0.70, linestyle=DOT, zorder=1)
    ax2.text(11.2, flat_R[0] + 0.008, rf"flat limit, ${flat_R[0]:.3f}$",
             fontsize=6.8, color=DIM, ha="right", va="bottom")

    ax2.axhspan(1.0, 1.355, color=ACCENT, alpha=0.07, lw=0, zorder=0)
    ax2.plot(surf_R, surf_R2, color=ACCENT, lw=CURVE, solid_capstyle="butt", zorder=3)
    ax2.plot(surf_R, surf_R2, "o", color=ACCENT, ms=2.6, mew=0, zorder=4)
    ax2.text(3.3, 1.165, r"total absorber ($Z=1$)", fontsize=7.0, color=ACCENT, ha="left", va="top")

    # Reflecting surface phase swing at R = 1.05 r_s (odd parity, 70% absorption)
    r_ref = 1.05
    ax2.plot([r_ref, r_ref], [r2_plus, r2_minus], color=ACCENT2, lw=0.85, zorder=4)
    ax2.plot([r_ref, r_ref], [r2_plus, r2_minus], "s", color=ACCENT2, ms=3.0, mfc=PAGE, mec=ACCENT2, mew=0.85, zorder=5)
    ax2.text(1.13, r2_minus + 0.008, r"$r_0 = -0.55$", fontsize=6.7, color=ACCENT2, ha="left", va="center")
    ax2.text(1.13, r2_plus - 0.003, r"$r_0 = +0.55$", fontsize=6.7, color=ACCENT2, ha="left", va="center")

    ax2.set_xscale("log")
    ax2.set_xlim(0.92, 12.0)
    ax2.set_ylim(0.925, 1.355)
    ax2.set_xticks([1, 2, 5, 10])
    ax2.set_xticklabels([r"$1$", r"$2$", r"$5$", r"$10$"])
    ax2.set_yticks([1.0, 1.1, 1.2, 1.3])
    ax2.set_yticklabels([r"$1.0$", r"$1.1$", r"$1.2$", r"$1.3$"])
    ax2.set_xlabel(r"surface radius, $R/r_s$", labelpad=2.0)
    ax2.set_ylabel(r"$R_2$")
    clean_spines(ax2)
    panel_title(ax2, r"(b) absorbing and reflecting surfaces at $k=2$")

    out_path = OUT / "fig1_ratios.pdf"
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Wrote {out_path} ({COL:.2f} x {H:.2f} in, aspect = {COL/H:.3f}, APS equiv = {150/(COL/H)+20:.1f} words)")


def make_fig2() -> None:
    grids = r22.load()
    N_bh, _ = r22.moments(grids, 2)
    N1_inf = N_bh[1]  # 2.8430777 M c^2 r_s^2

    def n1_of_xc(xc: float) -> float:
        def F2(y):
            y = np.asarray(y, dtype=float)
            out = np.ones_like(y)
            nz = y > 1e-6
            yn = y[nz]
            small = yn < 300.0
            vals = np.zeros_like(yn)
            ys = yn[small]
            vals[small] = (0.5 * ys * ys * kn(2, ys)) ** 2
            out[nz] = vals
            return out

        total = 0.0
        for lp in range(2, 51):
            xs, g = grids[lp]
            f2_arr = F2(xs / xc)
            if lp <= 6:
                from gravcam.holeresponse import page_coefficient
                pc = page_coefficient(lp)
                xlo = np.geomspace(min(xs[0] * 1e-3, xc * 1e-3), xs[0], 121)
                glo = pc * xlo ** (2 * lp + 2) * (1.0 + 2.0 * math.pi * xlo)
                low = float(simpson(glo * F2(xlo / xc) * xlo**-3, x=np.log(xlo)))
                mid = float(simpson(g * f2_arr * xs**-3, x=np.log(xs)))
            else:
                low = 0.0
                mid = float(simpson(g * f2_arr * xs**-4, x=xs))
            if xs[-1] / xc < 250.0:
                xhi = np.geomspace(xs[-1], max(xs[-1] * 2.0, 40.0 * xc), 121)
                high = float(simpson(F2(xhi / xc) * xhi**-3, x=np.log(xhi)))
            else:
                high = 0.0
            total += (2 * lp + 1) * (low + mid + high)

        if xc > 0.08:
            x0 = 51.5 / r22.BETA
            xtop = max(x0 * 1.5, 45.0 * xc)
            xt = np.geomspace(x0, xtop, 401)
            weight_l = np.maximum((r22.BETA * xt) ** 2 - 51.0**2, 0.0)
            tail = float(simpson(weight_l * F2(xt / xc) * xt**-3, x=np.log(xt)))
        else:
            tail = 0.0
        return (total + tail) / (8.0 * math.pi)

    # Verify against r23_output.txt
    for xc_chk, ref in ((0.01, 2.7315e-7), (0.1, 9.0828e-3), (1.0, 6.4217e-1), (10.0, 9.5718e-1)):
        got = n1_of_xc(xc_chk) / N1_inf
        assert abs(got / ref - 1.0) < 3e-3, f"Mismatch at xc={xc_chk}: got {got}, ref {ref}"
        print(f"  fig2 check xc={xc_chk:5.2f}: N1(g)/N1(inf) = {got:.5e} vs r23 {ref:.5e} (rel {got/ref-1:+.1e})")

    xcs = np.geomspace(3.0e-3, 35.0, 160)
    full = np.array([n1_of_xc(float(x)) / N1_inf for x in xcs])

    pref = (105.0 * math.pi / 16.0) / (32.0 * N1_inf)
    c1 = 524288.0 / (11025.0 * math.pi)
    for xc_chk, ref_over_lead in ((0.01, 1.2054), (0.1, 40.0812), (1.0, 2.8338)):
        ratio = (n1_of_xc(xc_chk) / N1_inf) / (pref * xc_chk**3)
        assert abs(ratio / ref_over_lead - 1.0) < 1e-3, f"Ratio mismatch at xc={xc_chk}: {ratio} vs {ref_over_lead}"
        print(f"  fig2 ratio xc={xc_chk:4.2f}: over b^-7 = {ratio:.4f} vs r23 {ref_over_lead:.4f}")

    lead = pref * xcs**3
    with_tail = lead * (1.0 + c1 * xcs)
    ratio_full = full / lead
    ratio_tail = 1.0 + c1 * xcs
    ratio_b4 = 1.0 / lead

    H = 2.98
    fig = plt.figure(figsize=(COL, H))
    left, width = 0.165, 0.805
    ax1 = fig.add_axes([left, 0.565, width, 0.360])
    ax2 = fig.add_axes([left, 0.125, width, 0.345], sharex=ax1)

    # --- Panel (a): Absorbed energy normalized to massless limit ---
    ax1.axhline(1.0, color=RULE, lw=0.75, zorder=1)
    ax1.plot(xcs, lead, color=DIM, lw=0.85, linestyle=DASH, zorder=2)
    ok = xcs <= 1.0
    ax1.plot(xcs[ok], with_tail[ok], color=ACCENT2, lw=0.90, linestyle=DASHDOT, zorder=3)
    ax1.plot(xcs, full, color=ACCENT, lw=1.30, solid_capstyle="butt", zorder=4)

    # Direct labels in wide-open regions (zero overlaps!)
    ax1.text(30.0, 1.55, r"$b^{-4}$ limit", fontsize=6.9, color=DIM, ha="right", va="bottom")
    ax1.text(0.068, 0.032, r"full absorption", fontsize=7.0, color=ACCENT, ha="right", va="bottom")
    ax1.text(0.85, 0.014, r"$b^{-7}$ law", fontsize=6.9, color=DIM, ha="left", va="top")
    ax1.text(0.52, 1.60, r"with $G^8$ term", fontsize=6.9, color=ACCENT2, ha="right", va="bottom")

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(3.0e-3, 35.0)
    ax1.set_ylim(2.0e-8, 8.5)
    ax1.set_yticks([1e-6, 1e-4, 1e-2, 1.0])
    ax1.tick_params(labelbottom=False)
    ax1.set_ylabel(r"$\Delta E / \Delta E_\infty$")
    clean_spines(ax1)
    panel_title(ax1, r"(a) energy absorbed, relative to the $b^{-4}$ limit")

    # --- Panel (b): Ratio to the leading b^-7 law ---
    ax2.axhline(1.0, color=RULE, lw=0.75, zorder=1)
    ax2.plot(xcs, ratio_b4, color=DIM, lw=0.80, linestyle=DOT, zorder=2)
    ax2.plot(xcs[ok], ratio_tail[ok], color=ACCENT2, lw=0.95, linestyle=DASHDOT, zorder=3)
    ax2.plot(xcs, ratio_full, color=ACCENT, lw=1.30, solid_capstyle="butt", zorder=4)

    # The greatest excess over the b^-7 law, found on a fine grid about it
    xpk = np.geomspace(0.12, 0.22, 41)
    rpk = np.array([(n1_of_xc(float(x)) / N1_inf) / (pref * x**3) for x in xpk])
    ipk = int(np.argmax(rpk))
    assert abs(xpk[ipk] - 0.16) < 0.01 and abs(rpk[ipk] - 58.7) < 0.3, (xpk[ipk], rpk[ipk])
    print(f"  fig2 peak: ratio {rpk[ipk]:.2f} at xc = {xpk[ipk]:.3f}")
    ax2.plot([xpk[ipk]], [rpk[ipk]], "o", color=ACCENT, ms=2.8, mew=0, zorder=5)

    # The direct calculation (f5_curve.py, f5_points.py): all multipoles computed, gamma = 80
    direct = {}
    for name, ix, ig, isum in (("f5_curve2_output.txt", 0, 1, 2), ("f5_points_output.txt", 0, None, 2)):
        path = SCRIPTS / name
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            parts = line.split("|")
            if len(parts) < 6:
                continue
            head = parts[0].split()
            try:
                xc = float(head[ix])
                if ig is not None and float(head[ig]) != 80.0:
                    continue
                direct[xc] = (float(parts[isum]), float(parts[4]))
            except (ValueError, IndexError):
                continue
    assert {0.1, 0.16, 0.3} <= set(direct), sorted(direct)
    for xc, (val, mod) in sorted(direct.items()):
        here = (n1_of_xc(xc) / N1_inf) / (pref * xc**3)
        assert abs(mod / here - 1) < 2e-3 and abs(val / mod - 1) < 2e-3, (xc, val, mod, here)
        print(f"  fig2 direct point: xc = {xc}: direct {val:.4f}, Eq. (17) {mod:.4f}")
    dx = np.array(sorted(direct))
    dy = np.array([direct[x][0] for x in dx])
    ax2.plot(dx, dy, "o", mfc=PAGE, mec=INK, mew=0.55, ms=3.6, zorder=6)
    ax1.plot(dx, dy * pref * dx**3, "o", mfc=PAGE, mec=INK, mew=0.55, ms=3.6, zorder=6)
    ax2.text(0.088, rpk[ipk] * 1.22, r"$59\times$", fontsize=6.9, color=ACCENT, ha="right", va="center")

    # Direct labels (zero overlaps!)
    ax2.text(0.0042, 0.70, r"$b^{-7}$ law", fontsize=6.8, color=DIM, ha="left", va="top")
    ax2.text(1.15, 17.0, r"$G^8$ term", fontsize=6.9, color=ACCENT2, ha="left", va="center")
    ax2.text(5.2, 0.085, r"$b^{-4}$ limit", fontsize=6.8, color=DIM, ha="left", va="bottom")

    ax2.set_yscale("log")
    ax2.set_ylim(0.03, 120.0)
    ax2.set_xticks([1e-2, 1e-1, 1.0, 10.0])
    ax2.set_yticks([0.1, 1.0, 10.0, 100.0])
    ax2.set_yticklabels([r"$0.1$", r"$1$", r"$10$", r"$100$"])
    ax2.set_xlabel(r"$x_c = \gamma G M / bc^2$", labelpad=2.0)
    ax2.set_ylabel(r"$\Delta E / \Delta E_{b^{-7}}$")
    clean_spines(ax2)
    panel_title(ax2, r"(b) ratio to the leading $b^{-7}$ law")

    out_path = OUT / "fig2_flyby.pdf"
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Wrote {out_path} ({COL:.2f} x {H:.2f} in, aspect = {COL/H:.3f}, APS equiv = {150/(COL/H)+20:.1f} words)")


if __name__ == "__main__":
    setup_fonts()
    make_fig1()
    make_fig2()
