"""Independent numerical attacks on the sharp area claim. Requires example.py."""
import numpy as np
from math import erf, exp, pi, sqrt
from scipy.integrate import quad
from scipy.optimize import root
from example import S, fit, time, hinge_time, analytic

def rounded(x,c,b,e):
    z,w=(x-c)/e,-c/e
    A,B=exp(-z*z),exp(-w*w)
    m0=(erf(z)-erf(w))/2
    m1=(B-A)/(2*sqrt(pi))
    m2=m0/2+(w*B-z*A)/(2*sqrt(pi))
    return x + b*((x-c)*m0+e*(x-2*c)/c*m1-e*e/c*m2)+e*e*x**3

def smooth(x,c,b,e):
    # Integrate on both sides of the narrow layer and in its interior.
    knots=[v**(1/3) for v in [c-7*e,c,c+7*e] if 0<v<x]
    def func(t):
        if t**3 < c-9*e:
            return (1+e*e*t**6)**(-2/3)/(1-t**3)
        return (t**3/rounded(t**3,c,b,e))**(2/3)/(1-t**3)
    return quad(func,0,x**(1/3),points=knots,epsabs=3e-13,epsrel=3e-13)[0]

def rounded_fit(e,x1=.30,x2=.93):
    t1,t2=[time(x,analytic) for x in (x1,x2)]
    c,b,cap=fit(x1,x2,t1,t2)
    def residual(v):
        return np.array([smooth(x,*v,e)-t for x,t in [(x1,t1),(x2,t2)]])
    sol=root(residual,[c,b],tol=3e-12)
    err=np.linalg.norm(residual(sol.x))
    assert err<2e-11
    c,b=sol.x
    area=rounded(1,c,b,e)**(-2/3)
    assert cap>area and b>0 and 0<c<x1
    return c,b,area,cap-area

def random_stress():
    rng=np.random.default_rng(20261214)
    for _ in range(125):
        knots=np.sort(rng.uniform(.015,.985,7))
        jumps=rng.uniform(.05,.9,7)
        x1,x2=rng.uniform(.33,.6),rng.uniform(.75,.98)
        knots[0]=min(knots[0],x1*.5)
        def y(x):
            return x+jumps@np.maximum(0.,x-knots)
        def duration(x):
            def h(v):
                return (v**3/y(v**3))**(2/3)/(1-v**3)
            return quad(h,0,x**(1/3),points=[t**(1/3) for t in knots if t<x],
                        epsabs=2e-12,epsrel=2e-12)[0]
        t1,t2=duration(x1),duration(x2)
        c,b,cap=fit(x1,x2,t1,t2)
        assert abs(hinge_time(x2,c,b)-t2)<1e-11
        assert abs(hinge_time(x1,c,b)-t1)<1e-11
        assert y(1)**(-2/3)-1e-10<cap<(t2-t1)/(S(x2)-S(x1))+1e-10
        # Adversary trying to beat the hinge by shifting early curvature.
        for t in np.linspace(x1,x2,50):
            assert y(t) <= t+b*(t-c)+1.e-10 or y(1)>1+b*(1-c)
    print("125 random convex competitors with 7 slope changes each passed")

def same_end():
    # At equal final area, adjust c for fixed tau1 and test the sign pointwise.
    from scipy.optimize import brentq
    x1=.3
    t1=time(x1,analytic)
    b=lambda c:.8/(1-c)
    c=brentq(lambda c:hinge_time(x1,c,b(c))-t1,0,x1)
    xs=np.linspace(x1,1,1001)
    assert np.max(analytic(xs)-xs-b(c)*(xs-c))<1e-13
    assert hinge_time(.93,c,b(c))<time(.93,analytic)
    print("Equal final area comparison, matching first duration: PASS")

def scalar():
    # Dimensionless Einstein equations for Y=x+0.8 x^3.
    # Use coordinate r=1/u. The independent angular equation must also hold.
    def geometry(x):
        y=analytic(x)
        d=1+2.4*x*x
        r=y**(-1/3)
        F=r*r*(1-x)*d*d
        chi=np.log(d)
        return np.array([r,F,chi])
    def deriv(x,h):
        a,b,c,d,e=[geometry(x+j*h) for j in (-2,-1,0,1,2)]
        s=(a-8*b+8*d-e)/(12*h)
        q=(-a+16*b-30*c+16*d-e)/(12*h*h)
        return c,s/s[0],q/s[0]**2-s*q[0]/s[0]**3
    for x in np.linspace(.03,.98,80):
        (r,F,l),(_,Fp,lp),(_,Fpp,lpp)=deriv(x,.0001)
        Gt=Fp/r+F/r**2
        Gx=Fpp/2+Fp/r-1.5*Fp*lp+F*(lp*lp-lpp-lp/r)
        assert abs(Gt-Gx)<5e-6 and lp<0 and F>0
    print("80 scalar geometry samples, angular Einstein equation and radial sign passed")

if __name__=="__main__":
    random_stress()
    same_end()
    scalar()
    print("   width          knot          jump          area     deficit")
    for eps in (.04,.02,.01,.005,.0025,.001):
        c,b,a,d=rounded_fit(eps)
        print(f"{eps:8.4f}  {c:12.8f}  {b:12.8f}  {a:12.8f}  {d:10.3g}")
    assert d<1e-5
