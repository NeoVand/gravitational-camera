"""Numerical checks for one fixed potential with two massless scalars.

m=1, s=3 I, k=p^2=1/n^2. Work is per unit calibration C.
A radial trajectory in field space solves the two scalar equations when
the angular profile of the interaction has zero derivative on its ray.
All exponentially large quantities are rescaled before evaluation.
"""
from math import cosh, exp, expm1, log1p, sinh, sqrt, tanh

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

CUT = -expm1(-1.)  # w when t=1
SAMPLES = (5, 10, 20, 50, 100, 300, 1000)
TIMES = (1., 2.)


def integral(f, b):
    return quad(f, 0., b, epsabs=2.e-13, epsrel=2.e-13)[0]


def start(s, k):
    """Flat potential region. Return Y and Y_s without cancellation."""
    root = sqrt(1+3*k)
    rho = 1.5*k/(1+root)
    y = exp(rho*s)*(-expm1(-root*s))/root
    return y, rho*y + exp(-(1+rho)*s)


def time(s, k):
    # The substitution s=q^3 removes the UV singularity in dT/ds.
    return integral(lambda q: q*q/start(q**3,k)[0]**(2/3) if q else 1.,
                    s**(1/3))


def work(t, k):
    s = brentq(lambda s: time(s,k)-t, 0., 9., xtol=1.e-14)
    return 3/(2*s)


def coefficient(w0):
    """First-order fractional reduction in W_* per k at fixed half-time.

    At k=0, d log(Y)/dk = 3(s coth(s/2)-2)/4. Differentiate T(s,k)
    and hold T fixed to obtain d log(s)/dk = -d log(W_*)/dk.
    """
    s = 1.5/w0

    def integrand(q):
        z = q**3
        if not z:
            return 0.
        a = z/tanh(.5*z)-2 if z > .01 else z*z*(1/6-z*z/360+z**4/15120)
        return .5*q*q*a/(-expm1(-z))**(2/3)

    return 3*(-expm1(-s))**(2/3)/s*integral(integrand,s**(1/3))


def taper(w):
    """Return h=phi_w/p and D=d(t step(t))/dt, where w=1-exp(-t)."""
    if w <= 0:
        return 1., 0.
    if w >= CUT:
        return 1., 1.
    t = -log1p(-w)
    a, b = exp(-1/t), exp(-1/(1-t))
    step, complement = a/(a+b), b/(a+b)
    dstep = step*complement*(1/t**2+1/(1-t)**2)
    return exp(t*complement), step+t*dstep


def moment(j):
    return integral(lambda w:taper(w)[0]**j, CUT) + 1-CUT


def layer(n):
    """Integrate the scalar equation, then test the Einstein potential.

    k=p^2. In w, Q=Y_w/k, B=(phi-n)/p, P=exp(-n^2) V/k.
    The static scalar equation V_phi=9 exp(s) Y^2 phi_ss gives P_w.
    In the outer region V=-6, phi_s=p and Y_ss+Y_s=3 k Y/4.
    """
    k = 1/n**2
    y0, dy = start(n*n,k)
    initial = (y0, dy/k, 0., -6*exp(-n*n)/k)

    def rhs(w, state):
        y, q, _, _ = state
        h, d = taper(w)
        return k*q, .75*y*h*h, h, -9*y*y*h*h*d

    result = solve_ivp(rhs, (0.,1.), initial, method="DOP853", dense_output=True,
                       rtol=2.e-13, atol=1.e-14, max_step=.012)
    assert result.success
    for w in np.r_[np.linspace(0.,1.,257),CUT]:
        y, q, b, potential = result.sol(w)
        h, _ = taper(w)
        # Direct Einstein equation. This includes w=1 without taking a limit.
        einstein = -6*(y*q + (1-w)*(k*q*q-.75*y*y*h*h))
        assert abs(potential-einstein) < 2.e-9
        assert q > 0. and h > 0.
    # h=1 for w >= CUT. Exact continuation of the linear ODE across w=1.
    a, b, c, _ = result.sol(CUT)
    mu, delta = sqrt(.75*k), 1-CUT
    ch, sh = cosh(mu*delta), sinh(mu*delta)/mu
    y, q, field, potential = result.sol(1.)
    assert abs(y-(a*ch+k*b*sh)) < 1.e-11
    assert abs(q-(b*ch+.75*a*sh)) < 1.e-11
    assert abs(field-(c+delta)) < 1.e-11
    assert abs(field-moment(1)) < 1.e-11
    assert abs(potential+6*y*q) < 2.e-9
    return y**(-2/3), -potential


def checks():
    # q=1,2,... selects N=N0+q-1 at stationary angles.
    for q in range(1,997):
        n=4+q
        zeta=1/sqrt(q)
        xi=sqrt(1-zeta*zeta)
        arg=(xi*xi+zeta*zeta)/(zeta*zeta)
        angle=2*np.pi*arg
        assert abs(4+arg-np.sin(angle)/(2*np.pi)-n)<1.e-11
        assert abs(1-np.cos(angle))<1.e-12
        assert 6*exp(-n*n)+27*exp(2.5)/n**2<40
        assert start(n*n,1/n**2)[0]>exp(3/8)
    # Test the flat V=-6 directly at moderate s, before cancellation dominates.
    for n in SAMPLES:
        k = 1/n**2
        assert time(9., k)>max(TIMES)
        for s in np.linspace(0.,9.,33):
            y, dy = start(s,k)
            assert abs(exp(s)*(dy*dy+y*dy-.75*k*y*y)-1) < 1.e-10
    base = np.array([work(t,0.) for t in TIMES])
    # Cross-check the baseline by the Schwarzschild time integral over u.
    for t,w0 in zip(TIMES,base):
        u = (-expm1(-1.5/w0))**(1/3)
        assert abs(integral(lambda x:1/(1-x**3),u)-t) < 3.e-13
    coeff = np.array([coefficient(w0) for w0 in base])
    area_limit = exp(-.5)
    # Y(0 in w)=exp(3/4)*(1-33 k/16+O(k^2)), Q(0) -> (3/4)exp(3/4).
    weighted = integral(lambda w:(1-w)*taper(w)[0]**2,CUT) + .5*(1-CUT)**2
    area_coeff = 2/3*(33/16-.75*(1+weighted))
    v_limit = 4.5*exp(1.5)*(1+moment(2))
    onset_limit = 2/3*(1-area_limit)
    print("m=1, W=W_*/C, D(T)=n^2 [1-W_n(T)/W_Schwarzschild(T)]")
    print("P_h=-n^2 exp(-n^2) V_h, T_c=half-time when s=n^2")
    print(f"Schwarzschild  W(1)={base[0]:.10f}  W(2)={base[1]:.10f}  area=1")
    print("   n        W(1)        W(2)       D(1)       D(2)       area       P_h    T_c/n^2")
    for n in SAMPLES:
        k = 1/n**2
        w = np.array([work(t,k) for t in TIMES])
        d = (1-w/base)/k
        area, v = layer(n)
        onset = k*time(n*n,k)
        assert np.all(d>0.) and np.max(abs(d-coeff)) < .06*k+2.e-9
        # Before the change Y_0 <= Y_n <= exp(rho s) Y_0.
        # T_0(s_n)-T <= (exp(2 rho s_n/3)-1) T and ds_0/dT <= 3.
        # Thus D <= (3/2) sqrt(e) T whenever n^2 > 3 sqrt(e) T.
        for t, value in zip(TIMES,d):
            if 3*exp(.5)*t < n*n:
                assert value <= 1.5*exp(.5)*t
        assert abs((area/area_limit-1)/k-area_coeff) < 2*k+2.e-9
        assert abs(v-v_limit) < 150*k
        assert abs(onset-onset_limit) < 1.3*k
        print(f"{n:4d} {w[0]:11.8f} {w[1]:11.8f} {d[0]:10.7f} {d[1]:10.7f}"
              f" {area:10.7f} {v:9.5f} {onset:10.7f}")
    print(f"limits{'':22}{coeff[0]:10.7f} {coeff[1]:10.7f} {area_limit:10.7f}"
          f" {v_limit:9.5f} {onset_limit:10.7f}")
    print(f"n^2 [area / exp(-1/2) - 1] -> {area_coeff:.8f}")
    print(f"n [phi_h - n] = {moment(1):.8f}")
    print("PASS outer V=-6, scaled Einstein vs scalar potential within 2e-9, analytic horizon tail")
    print("PASS finite-work, area, horizon potential and onset scalings on the sample")


if __name__ == "__main__":
    checks()
