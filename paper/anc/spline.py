"""Independent tests of the finite-record theorem, m=1. All data are synthetic."""
import numpy as np
from scipy.optimize import least_squares
from scipy.integrate import quad
from example import S, fit


def parameters(x):
    # The jump weight at zero (odd n) is placed after the other weights.
    n = len(x)
    i = np.arange(n%2, n-1, 2)
    lo = np.r_[0., x][np.maximum(0,i-1)]
    hi = x[i]
    return lo, hi


def unpack(x, p):
    r = len(x)//2
    return p[:r], p[-r:] if r else p[:0], p[r] if len(x)%2 else 0.


def trace(t, x, p):
    # Compute scaled durations by the affine primitive on each piece.
    b,d,a = unpack(x,p)
    y = np.array(t, dtype=float)
    result = 0*y
    slope, offset, start = 1+a,0.,0.
    for end,jump in zip(np.r_[d,1.], np.r_[b,0.]):
        h = slope-offset
        z = np.clip(y,start,end)
        result += (S((slope*z-offset)/h)-S((slope*start-offset)/h))/h**(2/3)
        slope,offset,start = slope+jump, offset+jump*end,end
    return result


def solve(x, tau, init=None):
    n = len(x)
    lo,hi = parameters(x)
    if init is None:
        init = np.r_[1.6*np.diff(np.r_[0.,hi**2]),
                     [.02] if n%2 else [], (hi+lo)*.5]
    resid = lambda p: np.diff(np.r_[0., trace(x,x,p)-tau])/np.diff(np.r_[0.,tau])
    sol = least_squares(resid, init, bounds=(np.r_[np.zeros((n+1)//2),lo],
                                              np.r_[np.full((n+1)//2,np.inf),hi]),
                        jac='3-point', x_scale='jac', ftol=1e-14, gtol=1e-14,
                        xtol=1e-14, max_nfev=600)
    assert np.max(abs(sol.fun))<1e-9, (n,x,sol.x,sol.fun)
    b,d,a = unpack(x,sol.x)
    assert np.all(b>0) and np.all(d>lo) and np.all(d<hi) and (n%2==0 or a>0)
    return sol.x


def endpoint(x,p):
    b,d,a = unpack(x,p)
    return 1+a+b@(1-d)


def true_time(x,c):
    return quad(lambda v: (1+c*v**6)**(-2/3)/(1-v**3),0.,x**(1/3),
                epsabs=3e-13,epsrel=3e-13)[0]


def attack(points,c,show):
    previous, grid = 1., np.linspace(.002,.992,199)
    actual = np.array([true_time(t,c) for t in grid])
    true_area = (1+c)**(-2/3)
    for n in range(1,len(points)+1):
        x = points[:n]
        tau = np.array([true_time(t,c) for t in x])
        p = solve(x,tau)
        area = endpoint(x,p)**(-2/3)
        assert true_area < area < previous+2e-11
        previous = area
        r = trace(x,x,p)-tau
        assert np.max(abs(r)) < 2e-11
        signs = (-1.)**(n-np.searchsorted(x,grid))
        assert np.min((trace(grid,x,p)-actual)*signs)>-1e-11
        if n==2:
            d,b,cap = fit(*x,*tau)
            assert np.max(abs(np.array([b,d,cap])-np.r_[p,area]))<1e-9
            assert abs(12*endpoint(x,p)*(1+b)-27.915122182935)<1e-8 or c!=.8
        # Exercise the corner rule on both sides of every coordinate.
        probes = (np.r_[0.,x]+np.r_[x,1.])/2
        for j in range(n):
            step = np.zeros(n)
            step[j] = 1e-7
            X1,X2 = x+step,x-step
            f,g = solve(X1,tau,p), solve(X2,tau,p)
            hdiff = endpoint(X1,f)-endpoint(X2,g)
            assert (-1)**(n-j-1)*hdiff > -3e-10
            changes = trace(probes,X1,f)-trace(probes,X2,g)
            crossings = np.abs(np.arange(n+1)-j)-(np.arange(n+1)>j)
            assert np.all((-1.)**(crossings+1)*changes > -3e-10)
        if show:
            count = n//2
            floor = 'yes' if n%2 else ' no'
            print(f'{n:2}  {x[-1]:.3f}      {count:2}        {floor}          {area:.9f}')
    return true_area


if __name__ == '__main__':
    print('Y=x+0.8x^3, m=1. Additional readings at increasing depth.')
    print(' n   last x   interior    jump at zero    area ceiling')
    a = attack(np.array([.30,.93,.95,.97,.98,.988]),.8,True)
    print('True area',f'{a:.9f}')
    for c in [.15,.65,2.]:
        attack(np.linspace(.12,.95,8),c,False)
    print('PASS data recovery, alternation, two-point fit, area and all corner directions')
    print('Four nested synthetic records, 30 prefixes through eight observations')
