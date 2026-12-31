"""Free 2+1-dimensional Dirac shear, temperature 1, one complex two-component field.

Run `python -B -W error dirac.py`. All enclosures use integers or Fractions.
The final independent quadratures require mpmath and are not certificates.
"""
from fractions import Fraction as Q
from math import factorial


def alternating(term, n):
    """Bracket the limit between even and odd partial sums, positive first."""
    assert n > 0 and n % 2 == 0
    lo = sum(term(j) - term(j+1) for j in range(0, n, 2))
    return lo, lo + term(n)


def constants():
    # Machin formula and alternating Dirichlet eta. Round outwards.
    def atan(a):
        return alternating(lambda j: Q(1, (2*j+1)*a**(2*j+1)), 10)

    x, y = atan(5), atan(239)
    pi = Q("3.14159265358979"), Q("3.14159265358980")
    assert pi[0] < 16*x[0]-4*y[1] < 16*x[1]-4*y[0] < pi[1]
    zeta3 = Q("1.20205690"), Q("1.20205691")
    zlo, zhi = alternating(lambda j: Q(4, 3*(j+1)**3), 800)
    assert zeta3[0] < zlo < zhi < zeta3[1]
    return pi, zeta3


def elementary_test(pi, z):
    # m = P/C, R_entropy^3 = 81 zeta(3) / pi^4.
    a, b = pi
    assert Q("73.46430") < 192*z[0]/b < 192*z[1]/a < Q("73.46431")
    assert Q(".99985460")**3 < 81*z[0]/b**4 < 81*z[1]/a**4 < Q(".99985461")**3
    # Drop the favorable nonzero k correction, f <= exp(-p).
    upper = 2*b + 96*z[1]*5/(144*a**3) + 128*24/(4**4*a**5)
    assert upper < Q("6.451626")
    # Jensen inequality. 15 zeta(5)/zeta(3) < 15 and g(15)>3/5.
    assert (1+15/(4*a*a))*(1+15/(9*a*a)) < Q(5, 3)
    assert 2*b + 4*z[1]/a**3 < Q("6.438259")
    print("Exact rational tests, temperature 1")
    print("73.46430 < P/C < 73.46431,  0.99985460 < R_entropy < 0.99985461")
    print("F(2,3) < 6.451626 from the single exponential bound")
    print("F(2,3) < 6.438259 from Jensen")


def analytic_barrier(pi, z):
    """Check the barrier algebra and both signs, entirely over the rationals.

    After clearing powers of 1+x, each identity below has polynomial degree
    at most five. Six distinct arguments suffice, including for the endpoint
    identities in which x plays the role of w.
    """
    for x in map(Q, range(6)):
        t = 1+x
        d0 = (x**2+3*x/2+Q(3,4))/t**2
        d1 = (x**4/2+2*x**3+7*x**2/2+7*x/2+Q(7,4))/t**2
        p0 = (2*x+Q(3,2))/t**2-2*d0/t
        p1 = (2*x**3+6*x**2+7*x+Q(7,2))/t**2-2*d1/t
        assert p0 == x/(2*t**3)
        assert p0 + x*(1+2*x)/t**2 - 2*x*d0/t == 0
        assert p1 - 2*x*d1/t == -x**2
        assert p1*t**3 == x**4+4*x**3+6*x**2+7*x/2
        assert 16*t**4*(1-x*p0-d0**2) == 8*x**3+28*x**2+28*x+7
        assert t**2*(t**2+1-d1) == (2*x**4+8*x**3+14*x**2+10*x+1)/4
        assert 3*(3+x)**3-4*(4+x)**2-4 == 3*x**3+23*x**2+49*x+13
        gap = (d0-x/t)*t**2
        assert gap == (2*x+3)/4
        assert d1*t**2-x**3*gap == (5*x**3+14*x**2+14*x+7)/4
    diff = Q(3,2)+(Q(3,4)-Q(7,108))/9-Q(3,4)/Q(9,2)**2
    assert diff == Q(374,243)
    assert 108*diff*z[0]/pi[1]**3 > Q("6.444132")
    assert pi[1]**4 < Q("3.142")**4 < 730*Q("1.202")/9 < 730*z[0]/9
    print("Schwarzschild flux difference >= 374/243, required F(2,3) > 6.444132")
    print("PASS exact barrier identities, endpoint signs and analytic separation")


def pressure_only(pi, z, measured):
    """Harmonics 1 and 2. A separate upper barrier needs no area input."""
    # w^3 = pi^4 / (24 zeta(3)); 3/2 < w < 1.501.
    wlo, whi = Q(3,2), Q("1.501")
    assert wlo**3 < pi[0]**4/(24*z[1]) < pi[1]**4/(24*z[0]) < whi**3
    assert 192*z[1]/pi[0] < Q("4.189")**3
    c, gamma = Q(16,25), Q(3,25)
    assert whi/(1+whi) < c and c*c/whi**3 > gamma
    # Replace x^3 by its tangent at x=3/4. Check the quadratic majorant.
    t = Q(3,4)
    p = 1-2*c+2*t**3*gamma
    q = 2-2*c-(1+3*t**2)*gamma
    r = -2*gamma
    assert (p,q,r) == (Q("-.17875"),Q(".3975"),Q("-.24"))
    assert q*q < 4*p*r
    low2 = Q(3,4)-Q(7,108)
    cap = 2*pi[1]+Q("4.189")*(c-low2/4)/wlo**2
    assert cap < Q("7.156") < Q("7.16416") < measured[0]
    print("PASS F(1,2) > 7.16416, equal-mass upper bound < 7.156 without entropy")


def nonzero_modes(pi, bounds):
    """Eliminate the static mode and every affine contact simultaneously."""
    coeff = Q(27,5)
    for x in (0, 1, 2):
        # Quadratic numerator identity after combining the three fractions.
        assert 5*(x+4)*(x+9)-8*(x+1)*(x+9)+3*(x+1)*(x+4) == 120
    e4_upper = sum(Q(4**j, factorial(j)) for j in range(9))+Q(5*4**9,3*factorial(9))
    assert e4_upper < 55 and 3 < pi[0] < pi[1] < Q("3.142")
    assert pi[1]**2 < 10
    direct = -Q(44,5)*Q("3.142")+Q(192*3*(4**5-2**5), 5*56*26*56*106)
    required = Q("7.156")-coeff*Q("6.444132")
    cells = bounds[1,2][0]-coeff*bounds[2,3][1]
    assert required < Q("-27.642") < Q("-27.637") < direct < Q("-27.56162") < cells
    print("PASS nonzero modes alone, Dirac > -27.637, required < -27.642")


def enclose(i, j, pi, z, steps=128, cutoff=32):
    """Integrate p^2 times the decreasing f(p)g(p^2) on rational cells."""
    scale = 10**22

    def down(x):
        return (x.numerator*scale)//x.denominator

    def up(x):
        return -down(-x)

    # e^{-h} and the endpoint powers e^{-m h} rounded out on a fixed grid.
    h = Q(1, steps)
    a, b = alternating(lambda n: h**n/factorial(n), 10)
    a, b = down(a), up(b)

    def factor(p, e, t):
        return Q(e, scale+e) / ((1+(p/(i*t))**2)*(1+(p/(j*t))**2))

    low = high = 0
    elo = ehi = scale
    left = Q(0)
    upper_left = Q(1, 2)
    for k in range(1, cutoff*steps+1):
        right = k*h
        elo = elo*a // scale
        ehi = (ehi*b + scale-1)//scale
        weight = (right**3-left**3)/3
        low += down(weight*factor(right, elo, pi[0]))
        high += up(weight*upper_left)
        upper_left = factor(right, ehi, pi[1])
        left = right
    high += (cutoff**2+2*cutoff+2)*ehi  # integral of p^2 exp(-p)
    lo, hi = Q(low, scale), Q(high, scale)
    assert 0 < lo < hi and 2*hi < 9*z[0]
    c = 4*(Q(1, i*i)-Q(1, j*j))
    return (2*pi[0]*(j-i) + c*(9*z[0]-2*hi)/pi[1]**3,
            2*pi[1]*(j-i) + c*(9*z[1]-2*lo)/pi[0]**3)


def quadrature(bounds):
    """Numerical controls from the band sum and the subtracted correlators."""
    import mpmath as mp
    mp.mp.dps = 40
    pi, z = mp.pi, mp.zeta(3)
    C = mp.mpf(1)/256
    CT = 3/(16*pi**2)
    assert mp.almosteq(C, pi**2*CT/48)
    integ = lambda fun: mp.quad(fun, [0, 1, 8, mp.inf])
    f = lambda p: 1/(1+mp.exp(p))
    P = integ(lambda p: p*mp.log1p(mp.exp(-p)))/pi
    assert mp.almosteq(P, 3*z/(4*pi))
    m = P/C
    R = 3*mp.cbrt(m)/(4*pi)
    nu = lambda n: 2*pi*n
    static = 32/pi*integ(lambda p: p**3*f(p)*(1-f(p)))
    assert mp.almosteq(static, 144*z/pi)
    G = {n: nu(n)**3 - 128/pi*integ(lambda p: p**4*f(p)/(4*p*p+nu(n)**2))
         for n in range(4)}
    G[0] += static
    assert mp.almosteq(G[0], m/2)
    fmt = lambda x: mp.nstr(x, 15)
    print("Numerical controls from two quadratures")
    print("C, C_T, P, m, R_entropy:", *(fmt(t) for t in (C, CT, P, m, R)))
    print("G_n/C, n=0..3, with vacuum term |nu|^3:", *(fmt(G[n]) for n in range(4)))
    print("i j    interband       diagonal         full F")
    for (i,j), (lo,hi) in bounds.items():
        l, k = nu(i), nu(j)
        cont = 16/pi*integ(lambda p: p**2*mp.tanh(p/2)*(k*k-l*l)
                           / ((4*p*p+l*l)*(4*p*p+k*k)))
        diag = static*(l**-2-k**-2)
        F = (G[0]-G[i])/l**2-(G[0]-G[j])/k**2
        assert mp.almosteq(F, cont + diag)
        assert mp.mpf(lo.numerator)/lo.denominator < F < mp.mpf(hi.numerator)/hi.denominator
        print(i, j, *(fmt(t) for t in (cont, diag, F)))
    combo = (-5*G[1]+8*G[2]-3*G[3])/(20*pi**2)
    direct = -44*pi/5+192*pi*integ(lambda p: p**4*f(p)/mp.fprod(
        p*p+(n*pi)**2 for n in (1,2,3)))
    assert mp.almosteq(combo, direct)
    print("Nonzero-mode combination:", fmt(combo))


def mass_and_density():
    """The sign test for a field of any mass and chemical potential, B/C at temperature 1 with C v^3 subtracted."""
    for q2 in map(Q, range(1, 5)):
        for m2 in map(Q, range(4)):
            e2 = q2+m2                       # angular mean of (q_X q_Y)^2 is q^4/8
            assert q2/4-q2*q2/(8*e2) == q2*(e2+m2)/(8*e2)
    import mpmath as mp
    mp.mp.dps = 25
    k = 2*mp.pi
    print("Sign test with mass and chemical potential, B/(C kappa^3)")
    for m, mu in ((0, 0), (1, 0), (0, 3), (1, 3), (5, 10)):
        occ = lambda e: 1/(1+mp.exp(e-mu)) + 1/(1+mp.exp(e+mu))
        cuts = sorted({mp.mpf(m), mp.mpf(max(m, mu)), mp.mpf(max(m, mu)+5), mp.mpf(max(m, mu)+15)}) + [mp.inf]
        K = lambda e: 1/mp.fprod(4*e*e+(j*k)**2 for j in (1, 2, 3))
        low = (lambda g: mp.quad(g, [0, m])) if m else (lambda g: mp.mpf(0))
        total = (mp.quad(lambda e: (e**4-m**4)*occ(e)*K(e), cuts) + low(lambda e: e**4*K(e))
                 + m**4*mp.quad(K, [m, m+5, mp.inf]))
        closed = -30*k**4/mp.pi*total*256
        # directly, frequency by frequency; the vacuum integral of m^4/(4e^2+v^2) is elementary
        direct = mp.mpf(0)
        for w, j in ((5, 1), (-8, 2), (3, 3)):
            v = j*k
            part = (mp.quad(lambda e: (e**4-m**4)*occ(e)/(4*e*e+v*v), cuts)
                    + low(lambda e: e**4/(4*e*e+v*v)) + m**4*mp.atan2(v, 2*m)/(2*v))
            direct -= w*part/(4*mp.pi)*256
        assert mp.almosteq(closed, direct, 1e-12) and closed < 0
        print(m, mu, mp.nstr(closed/k**3, 10))


def main():
    pi, z = constants()
    elementary_test(pi, z)
    analytic_barrier(pi, z)
    bounds = {}
    for i, j in [(1,2), (2,3)]:
        lo, hi = bounds[i,j] = enclose(i,j,pi,z)
        left = lo*10**5//1
        right = -((-hi)*10**5//1)
        print(f"{left//10**5}.{left%10**5:05d} < F({i},{j}) < "
              f"{right//10**5}.{right%10**5:05d} by monotone cells")
    assert Q('6.43030') < bounds[2,3][0] < bounds[2,3][1] < Q('6.43070')
    pressure_only(pi, z, bounds[1,2])
    nonzero_modes(pi, bounds)
    quadrature(bounds)
    mass_and_density()


if __name__ == "__main__":
    main()
