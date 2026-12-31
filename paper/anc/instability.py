"""Radial stability test using the constrained quadratic form and a shear trial."""
from math import exp, sqrt, log
import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh
from rays import start


def integrate(f):
    return quad(f, 0., 1., epsabs=1.e-11, epsrel=1.e-11)[0]


def cubic(c):
    # m=1. Use the action's scalar Hessian and the solved metric constraint.
    # Test with x^i sqrt(a) (-R phi_R) and x^j sqrt(a) (-R phi_R).
    def integrand(v, k, norm):
        x=v**3
        y, yp, ypp=x+c*x**3, 1+3*c*x*x, 6*c*x
        phi_x=sqrt(8*c/(1+c*x*x))
        slope=-c*x/(1+c*x*x)
        vx=-72*c*x*x*(1+c*x)
        vxx=-72*c*x*(2+3*c*x)
        hessian=(vxx-vx*slope)/phi_x**2
        q=3*y*phi_x/yp
        l=q*(yp/y+slope-ypp/yp)
        psi=sqrt(1-x)*q*x**k
        psi_x=sqrt(1-x)*(l+q*(k/x-.5/(1-x)))*x**k
        if norm:
            return 3*v*v*psi**2/(3*(1-x)*y**(4/3))
        kinetic=3*(1-x)*psi_x**2
        scalar=hessian*psi**2/(3*y*y)
        constraint=9*y*(1-x)*phi_x**2/yp*psi*psi_x
        return 3*v*v*(kinetic+scalar+constraint)
    def entry(i,j,norm):
        if i==j:
            return integrate(lambda v:integrand(v,i,norm))
        # Express bilinear form via the quadratic value for the midpoint
        # polynomial power. The derivative product adds -(i-j)^2/(4x^2).
        k=(i+j)/2
        base=integrate(lambda v:integrand(v,k,norm))
        if norm:
            return base
        def diff(v):
            x=v**3
            y,yp=x+c*x**3, 1+3*c*x*x
            phi_x=sqrt(8*c/(1+c*x*x))
            q=3*y*phi_x/yp
            return 9*v*v*(1-x)**2*q*q*x**(i+j-2)*(i-j)**2/4
        return base-integrate(diff)
    l,w=[np.array([[entry(i,j,flag) for i in range(4)] for j in range(4)])
           for flag in (False,True)]
    # Separate computation with no potential, derivatives of the trial or operator.
    mu=lambda x:6*c*x/(1+3*c*x*x)**2
    y=lambda x:x+c*x**3
    weight=integrate(lambda x:y(x)**(-1/3)*mu(x))
    numerator=integrate(lambda x:y(x)*mu(x))
    assert abs(w[0,0]-4*weight)<2.e-10
    assert abs(l[0,0]+9*numerator)<2.e-10
    assert abs(numerator-1+y(1)/(1+3*c))<1.e-12
    lower=sqrt(-l[0,0]/w[0,0])
    better=sqrt(-eigh(l,w,eigvals_only=True)[0])
    kappa=1.5*y(1)**(2/3)
    assert 0<lower<better<kappa
    print(f"{c:5.2f} {lower:13.8f} {better:13.8f} {kappa:13.8f}")


def ray(n):
    # Use only the constant-potential segment. Adding weight deeper increases
    # the quotient, which is an average of the increasing function Y^(4/3).
    end=4*log(n)
    assert end < n*n
    def measure(s, power):
        y,dy=start(s,1/n**2)
        return .75*y**(1+power)*exp(-s)/(n*dy)**2
    def partial(power):
        return quad(lambda s:measure(s,power),0,end,epsabs=1.e-11,
                    epsrel=1.e-11,points=[2*log(n)])[0]
    a,b=partial(1),partial(-1/3)
    m=partial(0)
    y,dy=start(end,1/n**2)
    assert abs(1-m-exp(-end)/dy)<1.e-11
    assert abs(a-1+exp(-end)*(1+y/dy))<1.e-10
    omega=1.5*sqrt(a/b)
    assert abs(omega-1.5)<10*log(n)/n**2
    print(f"{n:5d} {m:13.8f} {omega:13.8f}")


print("m=1. Growth lower bounds from the shear curve and four radial test functions")
print("    c  shear formula  four vectors         kappa")
for c in (.05,.2,.8,2.,4.):
    cubic(c)
print("Fixed potential. Partial integral up to s=4 log N, omitting deeper weight")
print("    N    weight mass  growth bound")
for n in (5,10,20,50,100,500,1000):
    ray(n)
print("PASS scalar Hessian, gravitational constraint, shear quotient and ray limit")


def finite():
    # The only inputs to this calculation are the bounds from three
    # mean durations and the common near-vacuum interaction constants.
    from envelope import Q, ALPHA, B, R0, bin_value, synthetic, bracket, decimal
    d=Q(1,256)
    assert 3*ALPHA < R0 and B*ALPHA < Q(1,2)
    e=bin_value(synthetic(2*d,2*d+d/2**15))[1]/d-2
    assert 0 < e < 3*ALPHA**2/32
    b,x=Q(9,10),Q(93,100)
    gap=Q(1,2**15)
    ub=bin_value(synthetic(b,b+gap))[1]
    lx=bin_value(synthetic(x-gap,x))[0]
    assert lx/x > ub/b
    num=x-lx*(x-b)/(lx-ub)
    den=bracket(1/d,3)[1]*(1+Q(216,5)*e*bracket((1+e)**2,3)[1])
    lower=bracket(Q(9,4)*num/den)[0]
    assert Q(1,3)<lower<Q(1,2)
    print("Three mean durations, m=1, Y=x+0.8x^3, same local potential bounds")
    print("Anchor d=1/256, b=0.90, x=0.93.  Upper Y(b)", decimal(ub,True),
          "lower Y(x)",decimal(lx))
    print("Numerator >=",decimal(num),"denominator <=",decimal(den,True))
    print("Growth rate >=",decimal(lower))
    print("PASS rational data and outward rounding")


finite()
