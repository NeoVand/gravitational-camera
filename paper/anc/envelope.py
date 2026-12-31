"""A finite-work stopping certificate for Y=x+(4/5)x^3, m=1.

Only the last cross-checks and the approximate half-times use floating point.
The stopping calculation sees interval data on inverse-work increments, the
two potential bounds and regularity. It does not see Y or horizon data.
"""
from fractions import Fraction as Q
from math import isqrt, log
import numpy as np
from scipy.integrate import quad

A = Q(4, 5)
M, LAM = 6, Q(3, 2)
B, R0 = 4, Q(1, 4)
ALPHA, RHO = Q(1, 16), Q(1, 36)
STEP = 1 << 144


def bracket(x, root=2):
    """Outward rounding of a nonnegative rational square or cube root."""
    z = (x.numerator * STEP**root) // x.denominator
    if root == 2:
        a = isqrt(z)
    else:
        assert root == 3 and z > 0
        a = 1 << ((z.bit_length()+2)//3)
        while (b := (2*a+z//(a*a))//3) < a:
            a = b
    assert a**root <= z < (a+1)**root
    return Q(a, STEP), Q(a+1, STEP)


def exp_upper(x):
    """e^x <= (1-x/2^k)^(-2^k), with upward rounding at each squaring."""
    k = 28
    assert 0 <= x < 2**k
    y = 1/(1-x/Q(2**k))
    for _ in range(k):
        scaled = y*y*STEP
        y = Q(-(-scaled//1), STEP)
    return y


def inverse_area(y):
    return bracket(1/y**2, 3)


def synthetic(x0, x1):
    """Enclose a camera input 3*(T1-T0)/(s1-s0), where s=-log(1-x).

    It is the mean of Y^(-2/3) over a uniform s interval. Repeated
    geometric means of 1-x give 128 equal s bins without evaluating a log.
    Monotonicity encloses the integral between right and left sums.
    """
    assert 0 < x0 < x1 < 1
    grid = [(1-x0, 1-x0), (1-x1, 1-x1)]
    for _ in range(7):
        refined = [grid[0]]
        for (a,b), (c,d) in zip(grid,grid[1:]):
            refined.extend([(bracket(a*c)[0], bracket(b*d)[1]), (c,d)])
        grid = refined
    def reading(d, end):
        x = 1-d
        return inverse_area(x+A*x**3)[end]
    lo = sum(reading(a,0) for a,_ in grid[1:])/(len(grid)-1)
    hi = sum(reading(b,1) for _,b in grid[:-1])/(len(grid)-1)
    assert 0 < lo < hi
    return lo,hi


def bin_value(mean):
    """Input is a duration increment. Output encloses mean^(-3/2)."""
    lo,hi = mean
    return bracket(1/hi**3)[0], bracket(1/lo**3)[1]


def anchor():
    # J=3 on [0,1/2].  Y'(d)-1 <= Y(2d)/d-2.  A bin to the
    # right of 2d bounds Y(2d) from above without a derivative.
    assert 3*ALPHA < R0 and B*ALPHA < Q(1,2)
    for j in range(3,32):
        d = Q(1,2**j)
        upper = bin_value(synthetic(2*d,2*d+d/2**15))[1]
        excess = upper/d - 2
        if excess < 3*ALPHA**2/32:
            return d,excess
    raise AssertionError("No anchor found")


def stop(n, d, readings):
    """Use three adjacent means with target indices n-1 through n+2."""
    first,middle,last = map(bin_value,readings)
    low,high = first[0],middle[1]  # Y(x_n) lies between these
    D = 2**(n+1)*(last[1]-low)
    assert low > 0 and D >= 1
    rmax = D/(2**n*low)
    # Cauchy on [d,x_n], Y>=x and log(x_n/d) <= log(256) < 5.6.
    assert d == Q(1,256)
    field = 3*ALPHA+bracket(Q(4,3)*(D-1)*Q(28,5))[1]
    assert RHO <= 1 and 4*LAM**2*RHO <= Q(1,4)
    delta = M*exp_upper(LAM*field+Q(1,2))/(6*2**n*low**2)
    if rmax+2*delta >= RHO:
        return None
    upper = high*exp_upper(4*delta)
    return inverse_area(upper)[0], inverse_area(low)[1], field, delta


def envelopes():
    # w=phi/sqrt(8)=asinh(sqrt(A)*x). The potential extended to all w is
    # V=-6[1+(4/sqrt(A))*sinh(w)^3+3*sinh(w)^4].
    # With t=exp(-2*abs(w)), exp(-4*abs(w))*|V|/6 is at most
    # t^2 + (1-t)^3*sqrt(t)/(2*sqrt(A)) + 3*(1-t)^4/16 <= 1.
    a = Q(9,8)
    assert a*a*A > 1 and a/2+Q(3,16) < 1 and M == 6 and LAM**2 >= 2
    # |V_phi|/phi^2 <= (9/sqrt(8))*(1/sqrt(A)+sinh|w|)*cosh(|w|)^3.
    # For |phi|<=1/4, |w|<1/11, cosh(w)<=1/(1-w^2/2)<=242/241.
    c = Q(242,241)
    assert R0**2/8 < Q(1,121) and Q(16,5)**2 > Q(81,8)
    assert Q(16,5)*(a+c/11)*c**3 < B
    v = Q(7,10)
    assert 1+v+v*v/2+v**3/6 > 2  # log(256)<5.6


def scalar_check():
    # Check the sign of r_s and the kinetic identity independently.
    a = float(A)
    x = np.linspace(.01,.999,200)
    y = x+a*x**3
    yp = 1+3*a*x*x
    w = np.arcsinh(np.sqrt(a)*x)
    sh = np.sinh(w)
    v = -6*(1+4*sh**3/np.sqrt(a)+3*sh**4)
    r = (1-x)*yp/y
    rs = -r + (1-x)**2*(6*a*x*y-yp**2)/y**2
    phis = (1-x)*np.sqrt(8*a/(1+a*x*x))
    assert np.max(abs(rs-(1-x)*v/(6*y*y))) < 2.e-10
    assert np.max(abs(rs+r+r*r-.75*phis**2)) < 2.e-10


def half_time(n):
    # For display only. Set s=v^3 to remove the integrable singularity.
    def integrand(v):
        x = -np.expm1(-v**3)
        return v*v/(x+float(A)*x**3)**(2/3)
    return quad(integrand,0,(n*log(2))**(1/3),epsabs=1e-12,epsrel=1e-12)[0]


def decimal(x, upward=False, digits=10):
    base = 10**digits
    i = -((-x*base)//1) if upward else (x*base)//1
    return f"{i//base}.{i%base:0{digits}d}"


def main():
    envelopes()
    scalar_check()
    d,excess = anchor()
    print("Y=x+(4/5)x^3, m=1.  M=6, lambda=3/2, B=4, r0=1/4, alpha0=1/16, rho=1/36")
    print(f"Anchor d={d}.  Y'(d)-1 <= {decimal(excess,True)} < {3*ALPHA**2/32}")
    print(" n    T(n+2)~    j     area fraction from interval data   shown width")
    for n in (20,22,26,32,40,48):
        knots = [1-Q(1,2**i) for i in range(n-1,n+3)]
        readings = [synthetic(x,y) for x,y in zip(knots,knots[1:])]
        width = max(b-a for a,b in readings)
        j = (width.denominator//width.numerator).bit_length()-1
        assert width <= Q(1,2**j)
        prefix = f"{n:2d}  {half_time(n+2):10.6f}   {j:2d}"
        result = stop(n,d,readings)
        if result is None:
            assert n == 20
            print(prefix+"   tail test still inconclusive")
            continue
        lo,hi,field,delta = result
        assert lo**3*(1+A)**2 < 1 < hi**3*(1+A)**2
        assert 0 < field < 8 and 0 < delta < RHO/2
        a,b = decimal(lo),decimal(hi,True)
        assert Q(a) <= lo <= hi <= Q(b)
        print(f"{prefix}   [{a}, {b}]    {decimal(Q(b)-Q(a))}")
    assert hi-lo < Q(1,10**9)
    print("Each late mean 3*Delta T/log(2) has input interval width <= 2^(-j).")
    print("Areas rounded outwards. Half-times are approximate, for display only.")


if __name__ == "__main__":
    main()
