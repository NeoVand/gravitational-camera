"""Recover the charged thermal difference independently from retarded shear.

Use two even rates q_v(t)=(exp(-v |t|)-exp(-v T))/v on [-T,T].
The strain need not be one when polarizing work. The slopes on negative
times give our two kernel inputs. The continuum, large-T cross work is
2 C times the overlap of f_ell and f_k. Compare with the separately
computed Euclidean result only at the end. The convergence check is
numerical, not a bound on the continuum discretization error.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from example import forward

def a(u):
    return 1-u**3+0.4*u**4

uh=brentq(a,1,1.5)
ell=0.5*uh**2*(3-1.6*uh)
k=2*ell

def estimate(T,n):
    dt=T/n
    zs=np.linspace(0,T,2*n+1)
    sol=solve_ivp(lambda z,u:a(u),(0,T),[0.],method="DOP853",
                  t_eval=zs,rtol=2.e-13,atol=2.e-14)
    assert sol.success
    u=sol.y[0]
    U=a(u)*u*(-3+1.6*u)
    sources=np.exp(-zs[1::2,None]*np.array([ell,k]))
    fields=forward(U,dt/2)@sources
    W=lambda x:2*dt*(x@x)  # C=1
    x,y=fields.T
    cross=(W(x+y)-W(x)-W(y))/2
    return (k*k-ell*ell)*cross/2


def pairs():
    """A second experiment with two finite unit-integral rates.

    Units of frequency kappa and work C*kappa^3. A transition of energy
    kappa*x has Dirac interband density x² tanh(pi*x/2)/pi. The missing
    thermal part is smooth and cut off exponentially. The vacuum integral
    is evaluated exactly including translations from the endpoint cuts.
    """
    from scipy.integrate import quad
    from scipy.special import expit,zeta
    from math import exp,cos,pi
    from fractions import Fraction as Q
    from math import factorial
    # Analytic margins: exp(12)>162000 and pi>3.14159.
    assert sum(Q(12**j,factorial(j)) for j in range(40))>162000
    assert Q(162001,161999)**4<1+Q(1,20000)
    assert 5*Q(27637,1000)/(2*Q(314159,100000))-22 < -Q(7,1000)
    assert Q(2,15)*Q(7,1000)>Q(5,20000)
    print("Two prescribed pulses. Work in C kappa^3, free Dirac field.")
    def pair(a,b,duration):
        r=exp(-duration)
        def kernel(t):
            return a*a*b*b*(b*exp(-b*abs(t))-a*exp(-a*abs(t)))/(2*(b*b-a*a))
        la,lb=duration/a,duration/b
        vacuum=((1+r*r)**2*kernel(0)-2*r*(1+r*r)*(kernel(la)+kernel(lb))
                +2*r*r*(kernel(la-lb)+kernel(la+lb)))/(1-r)**4
        def factor(x,v):
            return v*v/(v*v+x*x)*(1+r*r-2*r*cos(duration*x/v))/(1-r)**2
        def diff(x):
            return (2/pi)*x*x*expit(-pi*x)*factor(x,a)*factor(x,b)
        thermal=quad(diff,0,24,epsabs=1.e-14,epsrel=1.e-12,limit=150)[0]
        static=72*zeta(3)/(pi*(2*pi)**3)
        return vacuum-thermal+static
    # duration=100 reproduces the untruncated answers to numerical precision.
    w0=[pair(a,a+1,100) for a in (1,2)]
    w=[pair(a,a+1,12) for a in (1,2)]
    r=exp(-12)
    rho=((1+r)/(1-r))**4
    contrast=7.5*(w0[1]-w0[0])-22
    assert abs(contrast+0.068654745677)<2.e-12
    assert all(u<v<rho*u for u,v in zip(w0,w))
    out=w[1]-w[0]/rho
    assert out<44/15
    print("untruncated %.10f %.10f  contrast %.10f"%(*w0,contrast))
    print("truncated   %.10f %.10f  rho %.10f"%(*w,rho))
    print("test %.10f   required above %.10f"%(out,44/15))
    print("PASS finite-duration violation with static term and analytic margins")

if __name__=="__main__":
    print("Charged brane, m=1. Polarized retarded work at k=2 ell.")
    target=1.127372250530  # euclidean/check-output.txt
    for T in (8,16,24):
        v=[]
        for n in (256,512,1024):
            v.append(estimate(T,n))
            print("T=%2d  n=%4d  E=%.10f"%(T,n,v[-1]))
        ratio=(v[0]-v[1])/(v[1]-v[2])
        extrap=(4*v[2]-v[1])/3
        print("ratio %.5f  extrapolation %.10f"%(ratio,extrap))
        assert abs(ratio-4)<.05
    print("independent imaginary-time value %.10f"%target)
    assert abs(extrap-target)<1.e-7
    print("PASS retarded versus Euclidean comparison")
    pairs()
