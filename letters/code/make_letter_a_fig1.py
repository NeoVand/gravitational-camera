"""Figure 1 of the shell-theorem Letter, drawn in vector with the letter's typography.

(a) The two bodies seen along the path of the probe, which crosses the page at b = 1.5 R: body A, a thin shell of
    mass M at R / sqrt 2, and body B, M / 2 at the centre of a shell of mass M / 2 at R. The arrows are the
    velocities given to twelve points of each shell less the recoil of the centre of mass,
    C (b - s) / |b - s|^2 - C b / b^2, exact in direction and in length, on one scale for both bodies; orange where
    they point away from the centre, blue where toward it.
(b) The heat left in each body, Delta E - M C^2 / 2 b^2, in units of M C^2 / 2 R^2, against b / R, from the exact
    formula for shells, arcsin(r / b) / (r sqrt(b^2 - r^2)); the common asymptote (R / b)^4 / 3.
(c) Their relative difference, with its asymptote (2 / 5) (R / b)^2.
Every number drawn is asserted against the values printed in the letter.

Run: .venv/bin/python letters/code/make_letter_a_fig1.py
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, PathPatch, Polygon, Wedge
from matplotlib.path import Path as MplPath

import make_letter_a_figures as base
from make_letter_a_figures import ACCENT, ACCENT2, COL, DIM, DOT, FAINT, INK, PAGE, RULE

OUT = Path(__file__).resolve().parent
STONE = "#e6cfae"          # the cut face of the shells
B_PASS = 1.5
A_SHELLS = ((1.0, 1 / math.sqrt(2)),)
B_SHELLS = ((0.5, 0.0), (0.5, 1.0))


def total(shells, b):
    """2 Delta E / (M C^2), in units of 1 / R^2."""
    return sum(m / b**2 if r == 0 else m * np.arcsin(r / b) / (r * np.sqrt(b * b - r * r)) for m, r in shells)


def heat(shells, b):
    return total(shells, b) - 1 / b**2


def kick(r, phi, b=B_PASS):
    """Velocity given to the point (r cos phi, r sin phi), less the recoil, in units of C / R."""
    dx, dy = b - r * math.cos(phi), -r * math.sin(phi)
    d2 = dx * dx + dy * dy
    return dx / d2 - 1 / b, dy / d2


def arrow(ax, pts_per_unit, x0, y0, vx, vy, color):
    L = math.hypot(vx, vy)
    Lp = L * pts_per_unit
    if Lp < 0.9:
        return
    ux, uy = vx / L, vy / L
    nx, ny = -uy, ux
    w = 0.85 * min(1.0, Lp / 6.5) ** 0.4 / pts_per_unit            # shaft width
    h = min(3.6, 0.4 * Lp) / pts_per_unit                          # head length: at most two fifths of the arrow
    s = (0.80 * min(3.6, 0.4 * Lp) + 0.5 * 0.85) / pts_per_unit    # head width
    xb, yb = x0 + ux * (L - h), y0 + uy * (L - h)
    poly = [(x0 + nx * w / 2, y0 + ny * w / 2), (xb + nx * w / 2, yb + ny * w / 2), (xb + nx * s / 2, yb + ny * s / 2),
            (x0 + vx, y0 + vy), (xb - nx * s / 2, yb - ny * s / 2), (xb - nx * w / 2, yb - ny * w / 2), (x0 - nx * w / 2, y0 - ny * w / 2)]
    ax.add_patch(Polygon(poly, closed=True, fc=color, ec="none", lw=0, zorder=6))


def radial_angles(r):
    """The four places on a shell of radius r where the relative velocity lies along the radius."""
    from scipy.optimize import brentq
    tang = lambda phi: -kick(r, phi)[0] * math.sin(phi) + kick(r, phi)[1] * math.cos(phi)
    mid = brentq(tang, 0.2, math.pi - 0.2)
    return [0.0, mid, math.pi, 2 * math.pi - mid]


def body(ax, ppu, yc, radius, scale, centre_mass):
    skin = 0.07
    # the shell a short time later, each point moved by its velocity less the recoil (magnified): tinted where the
    # shell has moved outward (orange) and inward (blue)
    phis = np.linspace(0, 2 * math.pi, 721)
    moved = np.array([(radius * math.cos(p) + scale * kick(radius, p)[0], yc + radius * math.sin(p) + scale * kick(radius, p)[1]) for p in phis])
    circ = np.array([(radius * math.cos(p), yc + radius * math.sin(p)) for p in phis])
    both = MplPath(np.vstack([moved, circ[::-1]]), [MplPath.MOVETO] + [MplPath.LINETO] * (len(moved) - 1) + [MplPath.MOVETO] + [MplPath.LINETO] * (len(circ) - 1))
    out_clip = Polygon(moved, closed=True, transform=ax.transData)
    in_clip = Circle((0, yc), radius, transform=ax.transData)
    for colour, clip in ((ACCENT, out_clip), (ACCENT2, in_clip)):
        patch = PathPatch(both, fc=colour, ec="none", alpha=0.20, lw=0, zorder=2)
        patch.get_path().should_simplify = False
        ax.add_patch(patch)
        patch.set_clip_path(clip)
    radial = np.array([kick(radius, p)[0] * math.cos(p) + kick(radius, p)[1] * math.sin(p) for p in phis])
    for sign, colour in ((1, ACCENT), (-1, ACCENT2)):
        seg = np.where(sign * radial > 0, 1.0, np.nan)
        ax.plot(moved[:, 0] * seg, moved[:, 1] * seg, color=colour, lw=0.6, zorder=5, solid_capstyle="round")
    ax.add_patch(Wedge((0, yc), radius + skin / 2, 0, 360, width=skin, fc=STONE, ec=INK, lw=0.5, zorder=3))
    if centre_mass:
        ax.add_patch(Circle((0, yc), 0.095, fc="#4a463f", ec=INK, lw=0.5, zorder=4))
    else:
        ax.plot([-0.05, 0.05], [yc, yc], color=DIM, lw=0.5, zorder=4)
        ax.plot([0, 0], [yc - 0.05, yc + 0.05], color=DIM, lw=0.5, zorder=4)
    for phi in radial_angles(radius):
        vx, vy = kick(radius, phi)
        rad = vx * math.cos(phi) + vy * math.sin(phi)
        assert abs(-vx * math.sin(phi) + vy * math.cos(phi)) < 1e-9
        arrow(ax, ppu, radius * math.cos(phi), yc + radius * math.sin(phi), scale * vx, scale * vy, ACCENT if rad > 0 else ACCENT2)
    # the path of the probe, into the page
    ax.add_patch(Circle((B_PASS, yc), 0.075, fc=PAGE, ec=INK, lw=0.6, zorder=7))
    c = 0.075 / math.sqrt(2)
    ax.plot([B_PASS - c, B_PASS + c], [yc - c, yc + c], color=INK, lw=0.6, zorder=8, solid_capstyle="butt")
    ax.plot([B_PASS - c, B_PASS + c], [yc + c, yc - c], color=INK, lw=0.6, zorder=8, solid_capstyle="butt")


def make_fig1() -> None:
    base.setup_fonts()
    # the numbers of the letter
    assert abs(heat(A_SHELLS, 1.5) - 0.0803) < 5e-5 and abs(heat(B_SHELLS, 1.5) - 0.1041) < 5e-5
    assert abs(heat(B_SHELLS, 1.5) / heat(A_SHELLS, 1.5) - 1 - 0.296) < 5e-4
    for bb in (30.0, 60.0):
        assert abs((heat(B_SHELLS, bb) - heat(A_SHELLS, bb)) * bb**6 - 2 / 15) < 2e-3
        assert abs(heat(A_SHELLS, bb) * bb**4 - 1 / 3) < 2e-3

    H = 2.80
    fig = plt.figure(figsize=(COL, H))

    # ---- (a) the two bodies, seen along the path ----
    xl, xr, yb_, yt = -1.22, 1.78, -2.42, 2.52
    aw = 0.455
    ah = aw * COL * (yt - yb_) / (xr - xl) / H
    ax = fig.add_axes([0.012, 0.925 - ah, aw, ah])
    ax.set_xlim(xl, xr)
    ax.set_ylim(yb_, yt)
    ax.set_aspect("equal")
    ax.axis("off")
    ppu = aw * COL * 72 / (xr - xl)
    YA, YB = 1.36, -1.30
    SCALE = 0.24
    rA = A_SHELLS[0][1]
    # body A, with the sphere of radius R dotted
    ax.add_patch(Circle((0, YA), 1.0, fc="none", ec=FAINT, lw=0.55, ls=DOT, zorder=2))
    for yc in (YA, YB):
        ax.plot([-1.12, B_PASS - 0.075], [yc, yc], color=RULE, lw=0.5, zorder=1)
    body(ax, ppu, YA, rA, SCALE, False)
    body(ax, ppu, YB, 1.0, SCALE, True)
    # radii
    ang = math.radians(128)
    for yc, r, lab, off in ((YA, rA, r"$R/\!\sqrt2$", (0.05, 0.02)), (YB, 1.0, r"$R$", (0.06, 0.02))):
        ax.plot([0, (r - 0.04) * math.cos(ang)], [yc, yc + (r - 0.04) * math.sin(ang)], color=DIM, lw=0.5, zorder=2)
        ax.text(0.5 * r * math.cos(ang) + off[0], yc + 0.5 * r * math.sin(ang) + off[1], lab, fontsize=6.6, color=DIM, ha="left", va="bottom")
    ax.text(1.0 * math.cos(math.radians(52)) + 0.04, YA + 1.0 * math.sin(math.radians(52)) + 0.03, r"$R$", fontsize=6.6, color=FAINT, ha="left", va="bottom")
    # labels
    ax.text(-1.20, YA + 1.02, r"\textbf{A}", fontsize=8.2, color=INK, ha="left", va="center")
    ax.text(-1.20, YB + 1.02, r"\textbf{B}", fontsize=8.2, color=INK, ha="left", va="center")
    ax.text(B_PASS, YA - 0.17, r"$b$", fontsize=7.4, color=INK, ha="center", va="top")
    ax.text(B_PASS, YB - 0.17, r"$b$", fontsize=7.4, color=INK, ha="center", va="top")
    ax.text(B_PASS + 0.02, YA + 0.16, r"path", fontsize=6.6, color=DIM, ha="center", va="bottom")
    ax.text(0.0, YB - 0.16, r"$M/2$", fontsize=6.6, color=DIM, ha="center", va="top")
    ang2 = math.radians(232)
    ax.text(0.875 * math.cos(math.radians(252)), YA + 0.875 * math.sin(math.radians(252)), r"$M$", fontsize=6.6, color=DIM, ha="center", va="center")
    ax.text(1.10 * math.cos(ang2), YB + 1.10 * math.sin(ang2), r"$M/2$", fontsize=6.6, color=DIM, ha="right", va="top")
    fig.text(0.012, 0.945, r"(a) seen along the path", fontsize=7.6, color=INK, ha="left", va="bottom")

    # ---- (b) the heat left, (c) the relative difference ----
    left, width = 0.640, 0.345
    axb = fig.add_axes([left, 0.520, width, 0.395])
    axc = fig.add_axes([left, 0.120, width, 0.270], sharex=axb)
    bs = np.geomspace(1.045, 4.0, 400)
    hA, hB = heat(A_SHELLS, bs), heat(B_SHELLS, bs)
    axb.plot(bs, hA, color=DIM, lw=1.0, zorder=3, solid_capstyle="butt")
    axb.plot(bs, hB, color=INK, lw=1.15, zorder=4, solid_capstyle="butt")
    axb.plot([1.5, 1.5], [heat(A_SHELLS, 1.5), heat(B_SHELLS, 1.5)], "o", color=ACCENT, ms=2.9, mew=0, zorder=5)
    axb.text(1.26, 0.60, r"B", fontsize=7.4, color=INK, ha="left", va="center")
    axb.text(1.20, 0.105, r"A", fontsize=7.4, color=DIM, ha="right", va="center")
    axb.set_xscale("log")
    axb.set_yscale("log")
    axb.set_xlim(1.0, 4.0)
    axb.set_ylim(1.0e-3, 1.6)
    axb.set_yticks([1e-3, 1e-2, 1e-1, 1.0])
    axb.set_yticklabels([r"$0.001$", r"$0.01$", r"$0.1$", r"$1$"])
    axb.tick_params(labelbottom=False)
    axb.set_ylabel(r"heat $/\,(MC^2/2R^2)$", labelpad=1.5, fontsize=7.6)
    rel = hB / hA - 1
    axc.plot(bs, 0.4 * bs**-2, color=FAINT, lw=0.7, ls=DOT, zorder=1)
    axc.plot(bs, rel, color=INK, lw=1.15, zorder=3, solid_capstyle="butt")
    axc.plot([1.5], [heat(B_SHELLS, 1.5) / heat(A_SHELLS, 1.5) - 1], "o", color=ACCENT, ms=2.9, mew=0, zorder=5)
    axc.text(1.60, 0.36, r"$30\%$", fontsize=6.8, color=ACCENT, ha="left", va="bottom")
    axc.text(1.15, 0.030, r"$\tfrac25(R/b)^2$", fontsize=6.8, color=DIM, ha="left", va="bottom")
    axc.set_yscale("log")
    axc.set_ylim(0.02, 2.0)
    axc.set_yticks([0.1, 1.0])
    axc.set_yticklabels([r"$0.1$", r"$1$"])
    axc.set_xticks([1, 1.5, 2, 3, 4])
    axc.set_xticklabels([r"$1$", r"$1.5$", r"$2$", r"$3$", r"$4$"])
    axc.xaxis.set_minor_formatter(plt.NullFormatter())
    axc.xaxis.set_minor_locator(plt.NullLocator())
    axc.set_xlabel(r"$b/R$", labelpad=1.5)
    axc.set_ylabel(r"B$/$A $-\,1$", labelpad=1.5, fontsize=7.6)
    for a in (axb, axc):
        a.spines["top"].set_visible(False)
        a.spines["right"].set_visible(False)
    fig.text(left - 0.125, 0.945, r"(b) heat left in each body", fontsize=7.6, color=INK, ha="left", va="bottom")
    fig.text(left - 0.125, 0.415, r"(c) relative difference", fontsize=7.6, color=INK, ha="left", va="bottom")

    out = OUT / "fig1_passing.pdf"
    fig.savefig(out)
    plt.close(fig)
    print(f"Wrote {out} ({COL:.2f} x {H:.2f} in, aspect {COL / H:.3f}, APS words {150 / (COL / H) + 20:.1f})")


if __name__ == "__main__":
    make_fig1()
