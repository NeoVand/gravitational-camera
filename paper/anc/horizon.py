"""Finite sharp area intervals for a horizon curvature bound or reading.
The nonlinear solver is a floating-point cross-check, not interval arithmetic.
"""
import numpy as np
from scipy.optimize import least_squares
from scipy.integrate import quad
from spline import true_time, trace, solve, endpoint, unpack, parameters


def slope(nodes,p):
    b,d,a=unpack(nodes,p)
    return 1+a+sum(b)


def conditioned(x,tau,value,curvature,init=None):
    # One last constraint, either H or H times the terminal slope.
    z=np.r_[x,1.]
    n=len(z)
    lo,hi=parameters(z)
    if init is None:
        init=np.r_[1.6*np.diff(np.r_[0.,hi**2]),[.02] if n%2 else [], (lo+hi)/2]
    def residual(p):
        s=slope(z,p) if curvature else 1.
        return np.r_[np.diff(np.r_[0.,trace(x,z,p)-tau])/np.diff(np.r_[0.,tau]),
                     np.log(endpoint(z,p)*s/value)]
    sol=least_squares(residual,init,bounds=(np.r_[np.zeros((n+1)//2),lo],
                                           np.r_[np.full((n+1)//2,np.inf),hi]),
                      jac='3-point', x_scale='jac', ftol=1e-14, gtol=1e-14,
                      xtol=1e-14,max_nfev=800)
    assert np.max(abs(sol.fun))<1e-10, (n,sol.fun,sol.x,value)
    b,d,a=unpack(z,sol.x)
    assert (b>0).all() and (lo<d).all() and (d<hi).all() and (a>0 or n%2==0)
    return sol.x


def independent(x,tau,p):
    z=np.r_[x,1.]
    b,d,a=unpack(z,p)
    for t,expected in zip(x,tau):
        def f(v):
            x=v**3
            return (1+a+b@np.maximum(0,1-d/x))**(-2/3)/(1-x)
        got=quad(f,0,t**(1/3),points=d[d<t]**(1/3),epsabs=1e-12,epsrel=1e-12)[0]
        assert abs(expected-got)<3e-11


def demo():
    print('Y=x+0.8x^3   H=1.8   terminal slope 3.4   Q=6.12   -Scal_h=73.44')
    nodes=np.array([.30,.93,.95,.97,.98,.988])
    print(' n     H_min       H_max     area_inf    area_sup       Q_min       M(1.8)')
    upper,lower,qmin,last_m=1.,0.,0.,0.
    for n in range(1,len(nodes)+1):
        x=nodes[:n]
        z=np.r_[x,1.]
        tau=np.array([true_time(v,.8) for v in x])
        p=solve(x,tau)
        hmin=endpoint(x,p)
        q=hmin*slope(x,p)
        high=conditioned(x,tau,6.12,True)
        independent(x,tau,high)
        hmax=endpoint(z,high)
        curve=conditioned(x,tau,1.8,False,high)
        independent(x,tau,curve)
        M=slope(z,curve)
        assert hmin<1.8<hmax and last_m-1e-9<M<3.4
        assert qmin-1e-10<q<6.12 and M>slope(x,p)
        assert lower-1e-10 < hmax**(-2/3)<hmin**(-2/3)<upper+1e-10
        lower,upper,qmin,last_m=hmax**(-2/3),hmin**(-2/3),q,M
        print(f'{n:2}  {hmin:.8f}  {hmax:.8f}  {lower:.8f}  {upper:.8f}  {q:.8f}  {M:.8f}')
        # Check dM/dH >= 1 on both sides of the test point. Also verify
        # the terminal mass and first moment of an added thin layer.
        for delta in (1e-5,-1e-5):
            inner=conditioned(x,tau,1.8-delta,False,curve)
            s=slope(z,inner)
            assert (M-s)/delta>1-1e-5
            if delta>0:
                weight=3.4-s
                center=1-delta/weight
                assert x[-1]<center<1
                assert abs(endpoint(z,inner)+weight*(1-center)-1.8)<1e-10
                assert abs(s+weight-3.4)<1e-10
    print('PASS independent integrals, derivative direction, horizon matching, nested area bounds')


if __name__=='__main__':
    demo()
