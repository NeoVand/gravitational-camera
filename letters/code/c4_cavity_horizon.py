"""r13 (11 Dec 2026): a hole in the cavity of a stressed shell, and a hole inside a shell of scalar charge.

For the full paper on the undetermined function. G = c = 1, Omega_0 = 1 / (8 pi).

A. Flat space. A static round shell a < r < b with radial pressure p_r = P sin^4(pi (r - a) / (b - a)), tangential
   pressure from equilibrium, and energy density rho = rho_0 sin^2(...). Then Omega(r) = (1/2) int_r^b x p_r dx,
   constant in the cavity. Checked: the cavity value against (3/32) P (b^2 - a^2); Psi - Phi = 8 pi Omega at the
   centre and in the wall, with the potentials from their own Poisson integrals; the energy conditions.

B. Schwarzschild, mass M. Take that Omega as a function of the areal radius, with the wall far from the hole, and the
   metric g1 = (1 - 8 pi eps Omega) g. Checked: the Einstein tensor of g1 is 8 pi eps I[Omega] up to eps^2 (by
   halving eps); the energy of I[Omega] with respect to the Killing field is 4 pi M Omega_cav = kappa * area * Omega_cav;
   the region inside the wall is Schwarzschild of mass M (1 - 4 pi eps Omega_cav), so the area changes by the
   fraction - 8 pi eps Omega_cav, and the surface gravity per unit time at infinity does not change.

C. A scalar field with coupling xi R phi^2 and a shell of scalar charge at r_0: phi = phi_H inside,
   phi_H ln f / ln f(r_0) outside. Omega = - xi phi^2. Checked: box phi = 0 on each side; the energy of I[Omega]
   over the whole exterior, 4 pi M Omega_H, with the wall's jump included.

Run:  python letters/code/c4_cavity_horizon.py
"""
import mpmath as mp

mp.mp.dps = 30
pi = mp.pi


# ---------------------------------------------------------------------------------------------- A. the shell, flat
def shell(a, b, P, rho0):
    w = b - a
    s = lambda r: mp.sin(pi * (r - a) / w)
    inside = lambda r: a < r < b
    pr = lambda r: P * s(r) ** 4 if inside(r) else mp.mpf(0)
    dpr = lambda r: 4 * P * s(r) ** 3 * mp.cos(pi * (r - a) / w) * pi / w if inside(r) else mp.mpf(0)
    pt = lambda r: pr(r) + r * dpr(r) / 2
    rho = lambda r: rho0 * s(r) ** 2 if inside(r) else mp.mpf(0)
    omega = lambda r: mp.quad(lambda x: x * pr(x), [max(r, a), b]) / 2 if r < b else mp.mpf(0)
    return pr, pt, rho, omega


def part_a():
    a, b, P, rho0 = mp.mpf(1), mp.mpf(2), mp.mpf("0.1"), mp.mpf(1)
    pr, pt, rho, omega = shell(a, b, P, rho0)
    print("A. A stressed shell in flat space: a = 1, b = 2, P = 0.1 rho_0.")
    print(f"   Omega in the cavity: {mp.nstr(omega(mp.mpf('0.3')), 15)}   (3/32) P (b^2 - a^2) = {mp.nstr(3 * P * (b * b - a * a) / 32, 15)}")
    tkk = lambda r: pr(r) + 2 * pt(r)
    # potentials of a round source: U(r) = -4 pi [ (1/r) int_0^r s x^2 dx + int_r^inf s x dx ]
    def pot(src, r):
        inner = mp.quad(lambda x: src(x) * x * x, [a, min(max(r, a), b)]) / r if r > a else mp.mpf(0)
        outer = mp.quad(lambda x: src(x) * x, [max(r, a), b]) if r < b else mp.mpf(0)
        return -4 * pi * (inner + outer)
    for r in (mp.mpf("0.3"), mp.mpf("1.2"), mp.mpf("1.5"), mp.mpf("1.8"), mp.mpf("2.5")):
        psi = pot(rho, r)
        phi = pot(lambda x: rho(x) + tkk(x), r)
        print(f"   r = {mp.nstr(r, 3)}: Psi - Phi = {mp.nstr(psi - phi, 12)}   8 pi Omega = {mp.nstr(8 * pi * omega(r), 12)}   Psi = {mp.nstr(psi, 8)}")
    rs = [a + (b - a) * mp.mpf(k) / 400 for k in range(1, 400)]
    print("   energy conditions in the wall, minima over 399 points: "
          f"rho - |p_r| = {mp.nstr(min(rho(r) - abs(pr(r)) for r in rs), 4)}, "
          f"rho - |p_t| = {mp.nstr(min(rho(r) - abs(pt(r)) for r in rs), 4)}, "
          f"rho + p_r + 2 p_t = {mp.nstr(min(rho(r) + tkk(r) for r in rs), 4)}")
    print(f"   von Laue: int (p_r + 2 p_t) r^2 dr = {mp.nstr(mp.quad(lambda x: tkk(x) * x * x, [a, b]), 3)}")
    print(f"   size: 8 pi Omega_cav / (2 |Psi(0)|) = {mp.nstr(8 * pi * omega(mp.mpf('0.3')) / (2 * abs(pot(rho, mp.mpf('0.3')))), 6)}")


# -------------------------------------------------------------------------------------- B. the same Omega on a hole
def einstein_mixed(alpha, beta, R, r):
    """G^t_t, G^r_r, G^th_th of ds^2 = -e^{2 alpha} dt^2 + e^{2 beta} dr^2 + R^2 dOmega^2."""
    d = lambda fn, n=1: mp.diff(fn, r, n)
    al1, al2, be1 = d(alpha), d(alpha, 2), d(beta)
    R0, R1, R2 = R(r), d(R), d(R, 2)
    e = mp.e ** (-2 * beta(r))
    gtt = -(1 / R0**2 - e * (2 * R2 / R0 - 2 * be1 * R1 / R0 + R1**2 / R0**2))
    grr = -1 / R0**2 + e * (R1**2 / R0**2 + 2 * al1 * R1 / R0)
    gthth = e * (al2 + al1**2 - al1 * be1 + R2 / R0 + al1 * R1 / R0 - be1 * R1 / R0)
    return gtt, grr, gthth


def i_mixed(om, M, r, d1=None, d2=None):
    """I^t_t, I^r_r, I^th_th of (nabla nabla - g box) Omega for a static Omega(r) on Schwarzschild."""
    f, f1 = 1 - 2 * M / r, 2 * M / r**2
    o1 = d1(r) if d1 else mp.diff(om, r)
    o2 = d2(r) if d2 else mp.diff(om, r, 2)
    box = f * o2 + f1 * o1 + 2 * f * o1 / r
    return -(box - f1 * o1 / 2), -(f1 / 2) * o1 - 2 * f * o1 / r, -f * o2 - f1 * o1 - f * o1 / r


def part_b():
    M, a, b, P = mp.mpf(1), mp.mpf(10), mp.mpf(20), mp.mpf(1)
    _, _, _, omega = shell(a, b, P, mp.mpf(1))
    # a closed form for the same Omega, so that it can be differentiated to high order
    w = b - a
    def om(r):
        if r >= b:
            return mp.mpf(0)
        x0 = max(r, a)
        F = lambda x: (3 * x * x / 16
                       - (w / (2 * pi)) * (x * mp.sin(2 * pi * (x - a) / w) / 2 + w * mp.cos(2 * pi * (x - a) / w) / (4 * pi))
                       + (w / (4 * pi)) * (x * mp.sin(4 * pi * (x - a) / w) / 8 + w * mp.cos(4 * pi * (x - a) / w) / (32 * pi)))
        return P * (F(b) - F(x0)) / 2
    oc = om(mp.mpf(5))
    print("\nB. The same function on a Schwarzschild hole, M = 1, wall from r = 10 to 20, P = 1.")
    print(f"   closed form against quadrature at r = 5, 13, 17: " + ", ".join(mp.nstr(om(mp.mpf(r)) - omega(mp.mpf(r)), 3) for r in (5, 13, 17)))
    print(f"   Omega in the cavity: {mp.nstr(oc, 15)}")
    f = lambda r: 1 - 2 * M / r
    for eps in (mp.mpf("1e-4"), mp.mpf("5e-5")):
        c = lambda r: 1 - 8 * pi * eps * om(r)
        alpha = lambda r: mp.log(c(r) * f(r)) / 2
        beta = lambda r: mp.log(c(r) / f(r)) / 2
        R = lambda r: r * mp.sqrt(c(r))
        worst = 0
        for r in (mp.mpf(11), mp.mpf(13), mp.mpf("15.5"), mp.mpf(18), mp.mpf("19.5")):
            G = einstein_mixed(alpha, beta, R, r)
            I = i_mixed(om, M, r)
            worst = max(worst, max(abs(g - 8 * pi * eps * i) for g, i in zip(G, I)) / (8 * pi * eps * max(abs(i) for i in I)))
        print(f"   eps = {mp.nstr(eps, 3)}: largest |G - 8 pi eps I| / |8 pi eps I| at five radii in the wall: {mp.nstr(worst, 4)}")
    E = 4 * pi * mp.quad(lambda r: -i_mixed(om, M, r)[0] * r * r, mp.linspace(a, b, 21))
    kappa, area = 1 / (4 * M), 16 * pi * M * M
    print(f"   energy of I[Omega] over the exterior: {mp.nstr(E, 15)}   4 pi M Omega_cav = {mp.nstr(4 * pi * M * oc, 15)}"
          f"   kappa * area * Omega_cav = {mp.nstr(kappa * area * oc, 15)}")
    eps = mp.mpf("1e-6")
    cc = 1 - 8 * pi * eps * oc
    m_in = M * mp.sqrt(cc)                      # (cc) Schw(M) in r~ = sqrt(cc) r, t~ = sqrt(cc) t is Schw(m_in)
    print(f"   inside the wall, eps = 1e-6: mass parameter / M - 1 = {mp.nstr(m_in / M - 1, 8)}   -4 pi eps Omega_cav = {mp.nstr(-4 * pi * eps * oc, 8)}")
    print(f"   area / (16 pi M^2) - 1 = {mp.nstr(m_in**2 / M**2 - 1, 8)}   -8 pi eps Omega_cav = {mp.nstr(-8 * pi * eps * oc, 8)}")
    print(f"   surface gravity per unit time at infinity, times 4M, minus 1: {mp.nstr(mp.sqrt(cc) / (4 * m_in) * 4 * M - 1, 3)}")


# ---------------------------------------------------------------------------------------------- C. the scalar shell
def part_c():
    M, r0, xi, phiH = mp.mpf(1), mp.mpf(6), mp.mpf(1) / 6, mp.mpf(1)
    f = lambda r: 1 - 2 * M / r
    phi_out = lambda r: phiH * mp.log(f(r)) / mp.log(f(r0))
    box = lambda fn, r: mp.diff(lambda x: x * x * f(x) * mp.diff(fn, x), r) / r**2
    print("\nC. A scalar with xi = 1/6 and a shell of scalar charge at r_0 = 6 M, phi_H = 1.")
    print(f"   box phi outside the shell at r = 8, 20: {mp.nstr(box(phi_out, mp.mpf(8)), 3)}, {mp.nstr(box(phi_out, mp.mpf(20)), 3)}")
    q = -8 * pi * M * phiH / mp.log(f(r0))
    print(f"   scalar charge of the shell: q = {mp.nstr(q, 10)};  M -> 0 form 4 pi r_0 phi_H = {mp.nstr(4 * pi * r0 * phiH, 10)}")
    om_out = lambda r: -xi * phi_out(r) ** 2
    omH = -xi * phiH**2
    cph = phiH / mp.log(f(r0))
    dphi = lambda r: cph * 2 * M / (r * r - 2 * M * r)
    d2phi = lambda r: -cph * 2 * M * (2 * r - 2 * M) / (r * r - 2 * M * r) ** 2
    d1 = lambda r: -2 * xi * phi_out(r) * dphi(r)
    d2 = lambda r: -2 * xi * (dphi(r) ** 2 + phi_out(r) * d2phi(r))
    # energy of I[Omega] over r > r_0, plus the wall's jump: with -I^t_t r^2 = (r^2 f Omega')' - M Omega',
    # the layer at r_0 contributes r_0^2 f(r_0) [Omega'] and nothing from the continuous Omega.
    E_out = 4 * pi * mp.quad(lambda r: -i_mixed(om_out, M, r, d1, d2)[0] * r * r, [r0, 2 * r0, 10 * r0, 100 * r0, mp.inf])
    jump = 4 * pi * r0**2 * f(r0) * d1(r0)
    print(f"   energy of I[Omega]: beyond the shell {mp.nstr(E_out, 12)}, on the shell {mp.nstr(jump, 12)}, sum {mp.nstr(E_out + jump, 12)}")
    print(f"   4 pi M Omega_H = {mp.nstr(4 * pi * M * omH, 12)}")
    print(f"   change of area at fixed mass: - Omega_H / Omega_0 = 8 pi xi phi_H^2 = {mp.nstr(8 * pi * xi * phiH**2, 10)} (in units where it is small for small phi_H)")


if __name__ == "__main__":
    part_a()
    part_b()
    part_c()
