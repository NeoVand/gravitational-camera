"""Euclidean homogeneous shear at m=1.

t = -log(1-r) is an integration coordinate, not a time on the boundary.
r = u/u_h in the charged example, r = x^(1/3) in the cubic example.
"""
from math import comb, expm1, log1p
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import betainc


class Geometry:
    switch = None

    def __init__(self, name, *, charge2=0., cubic=0., mass=1.):
        assert min(charge2,cubic)>=0 and not charge2*cubic
        assert mass>0 and (mass==1 or not (charge2 or cubic))
        self.name,self.q2,self.lam,self.mass = name,charge2,cubic,mass
        self.uh = ((1+cubic)**(1/3) if cubic else mass**(-1/3))
        if charge2:
            self.uh = brentq(lambda u:1-u**3+charge2*u**4,.9,1.5,xtol=1.e-15)
        self.area = self.uh**-2
        self.kappa = (1.5*mass-2*charge2*self.uh)/self.area
        uh,J,_ = self.fields(1.)
        assert abs(self.uh-uh)<2.e-15 and abs(2*self.kappa*J-1)<2.e-14

    def fields(self,r):
        """Return u, J=dz/dt, Q=(u_z-1)/u², with removable limits taken."""
        if self.lam:
            B = (1+self.lam*r**6)**(1/3)
            return (r*B, 1/((1+r+r*r)*B**2),
                    r*(-1+3*self.lam*r**3*(1-r**3))/B**2)
        u = self.uh*r
        return u,self.uh/(1+r+r*r-self.q2*self.uh**4*r**3),u*(self.q2*u-self.mass)

    def gradient(self,r,u):
        if self.lam:
            return (1-r**3)*(1+3*self.lam*r**6)
        return 1-self.mass*u**3+self.q2*u**4


class Tangents:
    """The lower comparison for G(y), giving an upper limit on F."""
    lam,q2,mass = 0.,0.,1.

    def __init__(self,R,kappa):
        self.area,self.kappa = R,kappa
        self.uh,self.H = R**(-.5),R**(-1.5)
        self.beta = 2*kappa*R/3
        self.d = (1-self.beta*self.H)/(1-self.beta)
        assert 0<self.d<1<self.H
        self.rc = (self.d/self.H)**(1/3)
        self.switch = -log1p(-self.rc)
        assert abs(1-self.d-self.beta*(self.H-self.d))<1.e-14

    def fields(self,r):
        u = r*self.uh
        if r<self.rc:
            return u,self.uh*(1-r)/(1-u**3),-u
        J = self.uh/(self.beta*self.H*(1+r+r*r))
        Q = (self.beta*self.H-1)/u**2-self.beta*u
        return u,J,Q

    def gradient(self,r,u):
        return max(1-u**3,self.beta*(self.H-u**3))


class Polynomial(Tangents):
    """Smooth chi=0 witnesses in the Bernstein basis on x=y/H."""
    def __init__(self,R,kappa,N,mix):
        super().__init__(R,kappa)
        self.switch = None
        H,beta = self.H,self.beta
        self.rho = self.d/H
        self.m = int(N*self.rho)
        self.N,self.mix = N,mix
        a = self.mid = (N/H-1-beta)/(N-2)
        assert 7<self.m<N-2 and beta<a<1

        # Control polygons have identical first and last segments.
        j = self.indices = np.arange(N+1)
        y = j*H/N
        tangents = np.maximum(1-y,beta*(H-y))
        chord = 1-H/N-a*(y-H/N)
        chord[0],chord[-1] = 1.,0.
        controls = (1-mix)*chord+mix*tangents
        p = -np.diff(controls)*N/H
        assert abs(p[0]-1)<1.e-12 and abs(p[-1]-beta)<1.e-12
        assert np.max(np.diff(p))<1.e-11
        self.binomial = controls*np.array([float(comb(N,i)) for i in range(N+1)])

    def fields(self,r):
        # Evaluate the Bernstein sums by binomial tails with stable endpoints.
        H,beta,N,m,rho = self.H,self.beta,self.N,self.m,self.rho
        x,z = r**3,(1-r)*(1+r+r*r)
        u,a,mix = r*self.uh,self.mid,self.mix
        if x<=.5:
            tail = x*betainc(m,N-m,x)-rho*betainc(m+1,N-m,x)
            tangent = -H*x+H*(1-beta)*tail  # G - 1
            chord = -H*a*x+H*((1-a)*expm1(N*log1p(-x))+(a-beta)*x**N)/N
            delta = chord*(1-mix)+tangent*mix
            G = 1+delta
        else:
            tail = rho*betainc(N-m,m+1,z)-x*betainc(N-m,m,z)
            tangent = H*beta*z+H*(1-beta)*tail  # G
            chord = H*a*z+H*((1-a)*z**N+(a-beta)*expm1(N*log1p(-z)))/N
            G = chord*(1-mix)+tangent*mix
            delta = G-1
        J = self.uh*(1-r)/G if r<1 else .5/self.kappa
        return u,J,delta/u**2 if u>0 else 0.

    def gradient(self,r,u):
        # Independent binomial expansion for the wave check.
        x,z = r**3,(1-r)*(1+r+r*r)
        v = self.indices
        return self.binomial@(x**v*z**(self.N-v))


SCH = Geometry("Schwarzschild")
RN = Geometry("charged",charge2=.4)
CUBIC = Geometry("cubic",cubic=.8)


def inward(g,fun,state,T,end,tol):
    # Split at the corner of the continuous tangent comparison, if present.
    if g.switch is not None:
        assert end<g.switch<T
    for stop in ([end] if g.switch is None else [g.switch,end]):
        sol = solve_ivp(fun,(T,stop),state,method="DOP853",rtol=tol,atol=tol*.1)
        assert sol.success
        state,T = sol.y[:,-1],stop
    return state


def flux(g,omega,T=29.,tol=6.e-14):
    """Solve for B=-h_z/(omega² u² h)-1/u. This includes no UV cutoff."""
    def rhs(t,y):
        u,J,Q = g.fields(-expm1(-t))
        return [J*(Q+omega**2*(1+u*y[0])**2)]
    B_h = g.area/omega-1/g.uh
    return inward(g,rhs,[B_h],T,0.,tol)[0]


def F(g,ell,k,**opts):
    assert 0<ell<k
    return flux(g,ell,**opts)-flux(g,k,**opts)


def g_series(g,N):
    """Coefficients of du/dz in u. For the cubic example invert u³=x+lambda*x³."""
    prod = lambda p,q:np.convolve(p,q)[:N+1]
    e = np.zeros(N+1)
    e[0] = 1.
    v = np.zeros_like(e)
    v[3] = 1.
    if g.lam:
        x = v.copy()
        for _ in range(N//6+1):
            x = v-g.lam*prod(x,prod(x,x))
        return prod(e-x,e+3*g.lam*prod(x,x))
    G = e-g.mass*v
    G[4] = g.q2
    if isinstance(g,Polynomial):
        for j in range(2,N//3+1):
            G[3*j] = ((1-g.mix)*(1-g.mid)*(-1)**j*comb(g.N,j)
                      /(g.N*g.H**(j-1)))
    return G


def uv_match(G,w,u,h,h_u):
    """Fit h(u) to source and u^3 solutions of the unrenormalized ODE.

    Use M=G². The equation is M h_uu+(M'/2-2M/u)h_u=w²h.
    The two free boundary coefficients are the constant and u³ terms.
    """
    n = len(G)
    M = np.convolve(G,G)[:n]
    c = np.zeros((n,2))
    c[0,0],c[3,1] = 1.,1.
    for j in range(2,n):
        if j==3:
            continue
        r = np.arange(1,j)
        scale = (j-r)*(j-r-3+r/2)*M[r]
        c[j] = (w*w*c[j-2]-scale@c[j-r])/(j*(j-3))
    powers = u**np.arange(n)
    mat = np.array([powers@c, (np.arange(n)*powers/u)@c])
    a,d = np.linalg.solve(mat,[h,h_u])
    assert a>0
    return a,c[:,0]+(d/a)*c[:,1]


def uv_integral(G,u,P):
    """Integrate P(u)/(u²G(u)) from zero to the matching point."""
    assert P[0]==0 and P[1]==0
    d = P.copy()
    for j in range(2,len(G)):
        d[j] -= G[1:j+1]@d[j-1::-1]
    r = np.arange(1,len(G)-1)
    return d[2:]@(u**r/r)


def direct(g,ell,k,T=29.,r0=.04,N=18,tol=6.e-14):
    """Independent inward integration of h and h_z with three quadratures.

    H_i(T)=1, H_i,z(T)=-omega_i up to O(exp(-T)) in the ratio.
    Include the leading exponential tail of each integral at T.
    """
    def rhs(t,y):
        r = -expm1(-t)
        u,J,_ = g.fields(r)
        G = g.gradient(r,u)
        p,v,q,w = y[:4]
        L = J/u**2
        return [J*v, J*(ell*ell*p+2*G*v/u), J*w, J*(k*k*q+2*G*w/u),
                -L*p,-L*q,-L*p*q]

    initial = [1.,-ell,1.,-k,g.area/ell,g.area/k,g.area/(ell+k)]
    p,v,q,w,i,j,P = inward(g,rhs,initial,T,-log1p(-r0),tol)
    assert min(p,q,i,j,P)>0 and max(v,w)<0
    u,_,_ = g.fields(r0)
    G = g_series(g,N)
    gu = np.polynomial.polynomial.polyval(u,G)
    assert abs(gu-g.gradient(r0,u))<2.e-14
    a,x = uv_match(G,ell,u,p,v/gu)
    b,y = uv_match(G,k,u,q,w/gu)
    xy = np.convolve(x,y)[:len(G)]
    i,j,P = i/a,j/b,P/(a*b)
    # D_l/l²-D_k/k², computed from the normalizable coefficients and
    # independently from the subtracted Wronskian integrals.
    return np.array([-3*(x[3]/ell**2-y[3]/k**2),
                     (i-j)+uv_integral(G,u,x-y),
                     (1-ell**2/k**2)*((i-P)+uv_integral(G,u,x-xy)),
                     (k**2/ell**2-1)*((j-P)+uv_integral(G,u,y-xy))])


def verify(g,ell,k,ref):
    """Test a flux from its UV coefficient and all three wave integrals."""
    values = direct(g,ell,k)
    assert max(abs(values-ref))<2.e-11, (values,ref)
    # Move the horizon cutoff and UV matching point, change series and tolerances.
    changed = direct(g,ell,k,T=25.,r0=.056,N=20,tol=2.e-13)
    assert max(abs(changed-ref))<2.e-10
    assert abs(F(g,ell,k,T=25.,tol=2.e-13)-ref)<2.e-11
    return values


def monotone_root(curve,target,left,right):
    xx = np.linspace(left,right,9)
    yy = [curve(x) for x in xx]
    assert min(np.diff(yy))>0 and yy[0]<target<yy[-1]
    r = brentq(lambda x:curve(x)-target,left,right,xtol=1.e-14)
    assert abs(curve(r)-target)<1.e-12
    return r


def example(g):
    ell,k = g.kappa,2*g.kappa
    R = g.area
    bl,bk = flux(g,ell),flux(g,k)
    ref = bl-bk
    assert ref>0
    wave = verify(g,ell,k,ref)

    def lower(r):
        return r*r*F(SCH,r*ell,r*k)

    # Restrict numerical search to the examples' range, without using true area.
    ceiling = monotone_root(lower,ref,.5,1.)
    assert R<ceiling<1 and lower(R)<ref<lower(1.)
    for r in R,ceiling,1.:
        verify(SCH,r*ell,r*k,lower(r)/r**2)
    print(g.name,"m=1, ell=kappa, k=2 kappa")
    print(f"u_h={g.uh:.12f}  kappa={ell:.12f}  true R={R:.12f}  3/(2 kappa)={1.5/ell:.12f}")
    print(f"B_ell={bl:.12f}  B_k={bk:.12f}  F={ref:.12f}")
    print("UV coefficient, difference integral, two product integrals")
    print("  ".join(f"{v:.12f}" for v in wave))
    print(f"general lower at true R={lower(R):.12f}  F_S={lower(1.):.12f}  R_max={ceiling:.12f}")
    if g is RN:
        constant_lapse(ell,k,ref,R,ceiling)
        witnesses(ell,k,ref)


def constant_lapse(ell,k,ref,R,ceiling):
    kap = RN.kappa
    floor = (2*kap/3)**2

    def chord(r):
        s = r**.5
        return s*F(SCH,ell/s,k/s)

    def tangents(r):
        if r==floor or r==1:
            return chord(r)
        return F(Tangents(r,kap),ell,k)

    lo = monotone_root(tangents,ref,floor,1.)
    hi = monotone_root(chord,ref,floor,1.)
    assert floor<lo<R<hi<ceiling and chord(R)<ref<tangents(R)
    for r in lo,R,hi:
        # Check the scaled chord response directly as a different mass.
        verify(Geometry("chord",mass=r**1.5),ell,k,chord(r))
        g = Tangents(r,kap)
        verify(g,ell,k,tangents(r))
        q = np.linspace(0.,g.H,1001)
        poly = np.maximum(1-q,g.beta*(g.H-q))
        assert min(1-q/g.H-poly)>-2.e-15
        if r==R:
            exact = 1-q+RN.q2*q**(4/3)
            assert min(exact-poly)>-2.e-15 and min(1-q/g.H-exact)>-2.e-15

    g = Tangents(R,kap)
    print("charged with chi=0 and known kappa")
    print(f"beta={g.beta:.12f}  H={g.H:.12f}  d={g.d:.12f}  (2 kappa/3)^2={floor:.12f}")
    print(f"chord F={chord(R):.12f}  tangents F={tangents(R):.12f}  at true R")
    print(f"R_min={lo:.12f}  R_max={hi:.12f}  (limiting endpoints)")


def witnesses(ell,k,ref):
    print("smooth chi=0 witnesses, degree 128, same m, kappa and F")
    for R in .53,.70:
        def g(q):
            return Polynomial(R,ell,128,q)
        def f(q):
            return F(g(q),ell,k)
        mix = monotone_root(f,ref,0.,1.)
        model = g(mix)
        for r in np.linspace(.001,.999,97):
            u,J,Q = model.fields(r)
            G = model.gradient(r,u)
            assert abs(G-(1+u*u*Q))<2.e-13
            assert abs(G*J-model.uh*(1-r))<2.e-13
            assert model.gradient(r,u)<=1-r**3+2.e-13
        verify(model,ell,k,ref)
        print(f"R={R:.2f}  F(0)={f(0.):.10f}  F(1)={f(1.):.10f}  mix={mix:.10f}  F={f(mix):.10f}")


if __name__=="__main__":
    example(RN)
    example(CUBIC)
    print("PASS maxima and minima bracketed, comparison geometry and response checks")
    print("PASS UV match and three integrals within 2e-11 of Riccati flux differences")
    print("PASS varied cutoff, UV radius, series order and solver tolerances within 2e-10")
