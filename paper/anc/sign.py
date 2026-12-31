"""Independent thermal sign checks. Finite differences are in frequency squared.

The displayed experiment uses (G_hot-G_vac)/(C*kappa^3), omitting arbitrary
affine contacts. The theory section uses the unscaled contrast divided by C.
"""
from math import pi
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expit
from flux import SCH,RN,flux

class Scalar:
    """Y=x+(1+e)^2 x^3/(x+e)^2, x=r^3, m=1."""
    switch=None
    uh=2**(1/3)
    area=uh**-2
    kappa=1.5/area

    def __init__(self,e):
        self.e=e
        self.name=f"scalar eps={e:g}"

    def fields(self,r):
        x=r**3
        e=self.e
        a=(1+e)**2
        L=(1+a*(x/(x+e))**2)**(1/3)
        return r*L, 1/((1+r+r*r)*L**2), r*(-1+(1-x)*a*x*(x+3*e)/(x+e)**3)/L**2

def delta(g,v):
    return -v*v*(flux(g,v)+v)

def fermion(v):
    return -128/pi*quad(lambda q:q**4*expit(-q)/(4*q*q+v*v),0,np.inf,
                         epsabs=1.e-13,epsrel=2.e-13)[0]

def contrast(d):
    a,b,c=d
    return 5*a-8*b+3*c

def example(name,kappa,fn):
    freq=kappa*np.arange(1.,4.)
    raw=np.array(list(map(fn,freq)))
    obs=raw/kappa**3
    value=contrast(raw)
    print(name,"kappa=%.12f"%kappa)
    print("  (thermal - vacuum)/(C kappa^3):",*(("%.12f"%x) for x in obs))
    print("  contrast/C = %.10f  contrast/(C kappa^3) = %.12f"%(value,contrast(obs)))
    assert abs(contrast(obs+7.12-3.2*np.array([1.,4.,9.]))-contrast(obs))<1.e-12
    return value

def check_levels(g):
    frequencies=np.sqrt(np.arange(1,9)*g.kappa**2)
    S=np.array([delta(g,v)+.75 for v in frequencies])
    Sref=np.array([delta(SCH,v)+.75 for v in frequencies])
    assert (S>=Sref-1.e-10).all() and min(Sref)>0
    mask=[S/frequencies**2]
    if g in (SCH,RN):
        mask.append(S)
    for f in mask:
        for _ in range(4):
            assert min(f)>0
            f=-np.diff(f)

def reference(m,v):
    return m*(delta(SCH,v/m**(1/3))+.75)

if __name__=="__main__":
    print("Positive harmonics 1, 2, 3. Fixed contact convention.")
    for g in (SCH,RN,Scalar(.01)):
        val=example(g.name,g.kappa,lambda v:delta(g,v))
        assert (val>0)==(g in (SCH,RN))
        check_levels(g)
        if g is SCH:
            neutral=val
    ferm=example("free Dirac",2*pi,fermion)
    assert ferm<0
    # Direct quadrature of the already combined expression.
    direct=-3840*pi**3*quad(lambda q:q**4*expit(-q)/
           ((q*q+pi**2)*(q*q+4*pi**2)*(q*q+9*pi**2)),0,np.inf,epsabs=1.e-15)[0]
    assert abs(ferm-direct)<1.e-9
    print("PASS affine shifts, Dirac integral and divided differences through order three")
    print("Smooth scalar limit at H=2:")
    limit=neutral-22*(Scalar.kappa**3-1.5**3)
    error=abs(limit)
    for e in (1.e-2,1.e-4,1.e-6,1.e-8,1.e-10):
        g=Scalar(e)
        value=contrast([delta(g,j*g.kappa) for j in (1,2,3)])
        assert value<0 and abs(value-limit)<error
        error=abs(value-limit)
        print("  eps %.0e   contrast/C %.8f"%(e,value))
    print("  limit %.8f"%limit)
    assert error<1
    print("Threshold mass from high-frequency-subtracted response. True m=1.")
    for g in (SCH,RN):
        for j in (1,2,3):
            v=j*g.kappa
            target=delta(g,v)+.75
            upper=brentq(lambda m:reference(m,v)-target,.1,250.)
            assert upper>=1-1.e-10 and (g is not SCH or abs(upper-1)<1.e-10)
            print(" ",g.name,j,"S/C %.9f  m_max %.8f"%(target,upper))
