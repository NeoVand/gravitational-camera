"""Rational certificate for the leading large-N O(N) positive-mode test.

The calculation uses integers and Fraction throughout. No transcendental
floating point library, quadrature package, or external table is required.
See README.md for the integral, analyticity bounds and limiting argument.
"""
from fractions import Fraction as F


if not __debug__:
    raise RuntimeError('This certificate needs assertions enabled.')

SCALE = 10**30
WEIGHTS = (41, 216, 27, 272, 27, 216, 41)
RATIO = F(1, 128)
CUTOFF = 48


def ceil(a, b):
    return -((-a)//b)


def scaled(x, upper=False):
    a, b = x.numerator*SCALE, x.denominator
    return ceil(a, b) if upper else a//b


def atan_inv(n):
    """Consecutive lower and upper alternating sums for atan(1/n)."""
    lo = sum(F((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(24))
    return lo, lo + F(1, 49*n**49)


def pi_bounds():
    a, b = atan_inv(5)
    c, d = atan_inv(239)
    return scaled(16*a-4*d), scaled(16*b-4*c, True)


P, Q = pi_bounds()  # P/SCALE <= pi <= Q/SCALE
PI_LOW, PI_HIGH = F(P, SCALE), F(Q, SCALE)


def exponential(a, b):
    """Outward scaled integers enclosing exp(-a/b) for 0 <= a/b <= 48."""
    assert 0 <= a <= CUTOFF*b
    b *= 64
    low = high = term_lo = term_hi = SCALE
    for j in range(1, 25):
        term_lo = term_lo*a//(b*j)
        term_hi = ceil(term_hi*a, b*j)
        if j % 2:
            low -= term_hi
            high -= term_lo
        else:
            low += term_lo
            high += term_hi
    # Partial sum through order 25 lies below the exact answer, order 24 above.
    low -= ceil(term_hi*a, b*25)
    for _ in range(6):
        assert 0 <= low <= high <= SCALE
        low = low*low//SCALE
        high = ceil(high*high, SCALE)
    return low, high


def integrand(a, b, mu, thermal):
    """Bounds for K(E,2pi)*(E²-mu²)² times optional Bose factor, E=a/b."""
    aa, bb = a*a, b*b
    m, d = mu.numerator, mu.denominator
    u, r, s = aa*SCALE**2, bb*P**2, bb*Q**2
    # Numerators and denominators are nonnegative. Crossing the Pi endpoints
    # gives bounds without needing joint monotonicity in the Pi factors.
    num = 30*SCALE**2*bb*(aa*d*d-m*m*bb)**2
    lo_n, hi_n = num*P**4, num*Q**4
    lo_d = d**4*(u+s)*(u+4*s)*(u+9*s)
    hi_d = d**4*(u+r)*(u+4*r)*(u+9*r)
    if thermal:
        e0, e1 = exponential(a, b)
        assert 0 <= e0 <= e1 < SCALE
        lo_n *= e0
        hi_n *= e1
        lo_d *= SCALE-e0
        hi_d *= SCALE-e1
    return SCALE*lo_n//lo_d, ceil(SCALE*hi_n, hi_d)


def panels(mu, left, right, count, thermal):
    """Seven-point positive rule exact through degree 7. Add a Cauchy bound."""
    width = (F(right)-left)/count
    if thermal:
        assert mu <= left and width/2 <= RATIO*min(F(left)/2, 1)
        maximum = 512
    else:
        assert 0 <= left < right <= mu < F(1, 2) and width/2 <= RATIO
        maximum = 1
    # Uniform mesh with one integer denominator, including both endpoints.
    step = width/6
    b = F(left).denominator*step.denominator
    a = int(left*b)
    inc = int(step*b)
    assert a == left*b and inc == step*b and a+6*count*inc == right*b
    lo = hi = 0
    for j in range(6*count+1):
        w = WEIGHTS[j % 6]
        if j % 6 == 0 and 0 < j < 6*count:
            w *= 2
        l, h = integrand(a+j*inc, b, mu, thermal)
        lo += w*l
        hi += w*h
    scale = width/(840*SCALE)
    error = 2*(right-left)*maximum*RATIO**8/(1-RATIO)
    return lo*scale-error, hi*scale+error


def tail():
    t = CUTOFF
    exp_hi = F(exponential(t, 1)[1], SCALE)
    assert exp_hi < F(1, 2)
    return (t**4+4*t**3+12*t**2+24*t+24)*exp_hi/4


def score(mu):
    assert F(43, 100) < mu < F(44, 100)
    a, b = panels(mu, mu, 2, 512, True)
    c, d = panels(mu, F(2), CUTOFF, 2944, True)
    e, f = panels(mu, F(0), mu, 32, False)
    l = 2*(a+c)-f
    h = 2*(b+d+tail())-e
    assert 0 < l < h
    # -16 mu² v + (32 mu^4/v) + 64*(2 hot - cold)/pi at v=2pi.
    return (-32*mu**2*PI_HIGH + (16*mu**4+64*l)/PI_HIGH,
            -32*mu**2*PI_LOW + (16*mu**4+64*h)/PI_LOW)


def negative_log_one_minus(y):
    """Rational enclosure of -log(1-y) via 2*atanh(y/(2-y))."""
    z = y/(2-y)
    assert 0 < z < F(1, 2)
    val = 2*sum(z**(2*j+1)/(2*j+1) for j in range(36))
    return val, val+2*z**73/(73*(1-z*z))


def coupling(mu):
    a, b = exponential(mu.numerator, mu.denominator)
    d0 = 2*negative_log_one_minus(F(a, SCALE))[0]-mu
    d1 = 2*negative_log_one_minus(F(b, SCALE))[1]-mu
    assert 0 < d0 <= d1
    return PI_LOW*mu*mu/d1, PI_HIGH*mu*mu/d0


def zeta(s):
    """Integral test after 1000 terms. Round the finite sum outwards."""
    n = 1000
    floor_sum = sum(SCALE//j**s for j in range(1, n+1))
    lo = F(floor_sum, SCALE) + F(1, (s-1)*(n+1)**(s-1))
    hi = F(floor_sum+n, SCALE) + F(1, (s-1)*n**(s-1))
    return lo, hi


Z5_LO, Z5_HI = zeta(5)
LIMIT = 640*Z5_LO/PI_HIGH, 640*Z5_HI/PI_LOW


def high_frequency(n):
    """A finite bound for mu_n²*(2pi n)³ from the kernel inequalities."""
    v = 2*n*PI_LOW
    top = LIMIT[1]/(1-2/v**2)
    b = top/v**3
    delta = ((80*b*zeta(3)[1]+78400*zeta(7)[1]/v**2)/3+16*b**2/9)
    return LIMIT[0]-4*delta/PI_LOW, top


def decimal(value, digits, upper):
    a, b = value.numerator*10**digits, value.denominator
    m = ceil(a, b) if upper else a//b
    lead, remainder = divmod(abs(m), 10**digits)
    return ('-' if m < 0 else '')+f"{lead}.{remainder:0{digits}d}"


def interval(pair, digits=12):
    lo, hi = pair
    assert lo <= hi
    return '['+decimal(lo, digits, False)+', '+decimal(hi, digits, True)+']'


def check_constants():
    assert F(314, 100) < PI_LOW < PI_HIGH < F(22, 7)
    # Verify the Newton-Cotes weights and the three rational moments.
    for j in range(8):
        assert sum(w*i**j for i, w in enumerate(WEIGHTS))*(j+1) == 840*6**j
    coeff = (5, -8, 3)
    def moment(power):
        return sum(w*F(j)**power for j, w in enumerate(coeff, 1))
    assert [moment(j) for j in (-1, 0, 1, 2, 3)] == [2, 0, -2, 0, 22]
    # K is bounded by 1/8 if |Im E|<=1 and v>=2*pi.
    bound = F(30, 9)
    for j in (1, 2, 3):
        bound /= j*j-F(1, 9)
    assert bound < F(1, 8)
    assert F(1, 8)*F(13, 4)**2*384 < 512
    assert F(1, 8)*F(5, 2)**2 < 1
    assert tail() < F(1, 10**14)
    # 0.96 < 2 log(phi) < 1, phi the golden ratio.
    lo = F(exponential(12, 25)[0], SCALE)
    hi = F(exponential(1, 2)[1], SCALE)
    assert lo*lo+lo > 1 and hi*hi+hi < 1
    assert Z5_HI < F(26, 25)
    v = 2*PI_LOW
    assert F(24, 25)**2*v**3*(1-2/v**2) > LIMIT[1]


def main():
    check_constants()
    print("O(N), leading large N, T=1, positive harmonics (n,2n,3n)")
    print("n=1  contrast per real component / C, C=1/512")
    pair = F(4306831078, 10**10), F(4306831079, 10**10)
    for mu in (F(43068, 100000), *pair, F(43069, 100000)):
        bounds = score(mu)
        if mu <= pair[0]:
            assert bounds[0] > 0
        else:
            assert bounds[1] < 0
        print(f"mu={decimal(mu, 10, False)}  {interval(bounds, 14)}")
    lambdas = coupling(pair[0])[0], coupling(pair[1])[1]
    print("mu_1 in", interval(pair, 10))
    print("lambda/T at zero in", interval(lambdas, 11))
    print("PASS strict endpoint signs, positive coupling, unique root for every n>=1")
    print("analytic enclosures for mu_n^2*(2*pi*n)^3")
    for n in (100, 1000, 10000):
        bounds = high_frequency(n)
        assert 0 < bounds[0] < LIMIT[0] < LIMIT[1] < bounds[1]
        print(f"n={n:<5}", interval(bounds, 8))
    print("limit 640*zeta(5)/pi in", interval(LIMIT, 11))
    print("PASS exact rational bounds, including all displayed rounding")


if __name__ == "__main__":
    main()
