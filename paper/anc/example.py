"""Two sharp bounds and a direct shear simulation. All lengths in m=1 units."""
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.linalg import solve_triangular

def integrate(f,a,b):
    return quad(f,a,b,epsabs=5.e-13,epsrel=5.e-13)[0]

def S(x):
    v=x**(1/3)
    return np.log1p(v+v*v)/6-np.log1p(-v)/3+np.arctan2(np.sqrt(3)*v,2+v)/np.sqrt(3)

def xof(i):
    return -np.expm1(-3*i)

def time(x,Y):
    return integrate(lambda v:(v**3/Y(v**3))**(2/3)/(1-v**3),0,x**(1/3))

def hinge_time(x,c,b):
    # Y(t)=t+b*(t-c)_+. After the break use v=Y^(1/3).
    if x<=c:
        return S(x)
    H=1+b*(1-c)
    return S(c)+(S((x+b*(x-c))/H)-S(c/H))/H**(2/3)

def fit(x1,x2,t1,t2):
    """Return knot c, jump b and limiting sharp area from two data."""
    s1,s2=S(x1),S(x2)
    assert 0<t1<s1 and 0<(t2-t1)/(s2-s1)<t1/s1
    # With b as outer variable, enforcing t1 gives c between 0 and x1.
    b0=(s1/t1)**1.5-1
    def knot(b):
        if b<=b0:
            return 0.
        return brentq(lambda c:hinge_time(x1,c,b)-t1,0,x1,xtol=2.e-15)
    def diff(b):
        return hinge_time(x2,knot(b),b)-t2
    top=1+b0
    while diff(top)>0:
        top*=2
        assert top<1e5
    b=brentq(diff,b0,top,xtol=1.e-13)
    c=knot(b)
    return c,b,(1+b*(1-c))**(-2/3)

def analytic(x,l=.8):
    return x+l*x**3

def ref(x,l=.8):
    # Independent integration in travel time via inv. radius u and integrated work I.
    def rhs(z,state):
        u,i=state
        a=np.exp(-3*i)
        return a*(1+3*l*(1-a)**2),u*u
    t=time(x,lambda v:analytic(v,l))
    solution=solve_ivp(rhs,[0,t],[0,0],method='DOP853',rtol=1.e-13,atol=1.e-15,dense_output=True)
    u,i=solution.y[:,-1]
    assert abs(xof(i)-x)<1e-12 and abs(u**3-analytic(x,l))<2e-12
    return t,solution.sol

def potential(sol,z,l=.8):
    u,i=sol(z)
    x=xof(i)
    return 3*u*(1-x)*(6*l*x*(1-x)-1-3*l*x*x)

def forward(V,h):
    # Retarded front kernel K. Trapezoidal rectangle recursion in characteristic
    # coordinates. Neither Y nor the area enters here.
    n=(len(V)-1)//2
    front=np.zeros((2*n+1,n+1))
    front[1:,0]=-h/4*np.cumsum(V[:-1]+V[1:])
    p=h*h*V/4
    for j in range(1,n):
        i=np.arange(j+1,2*n-j+1)
        d=i-j
        src=(1-p[d+1])*front[i,j-1]-(1+p[d])*front[i-1,j-1]
        pref=np.cumprod((1-p[d-1])/(1+p[d]))
        front[i,j]=pref*np.cumsum(src/(pref*(1+p[d])))
    A=np.eye(n)
    u,v=np.triu_indices(n)
    A[u,v]+=np.where(u==v,h,2*h)*front[u+v+1,v-u]
    return A

def experiment(t,sol,n):
    dt=t/n
    A=forward(potential(sol,np.linspace(0,t,2*n+1)),dt/2)
    # Emulate readings of individual sources and pairwise sums in this discretization.
    D=(A*A).sum(0)
    sums=D[:,None]+D[None,:]+2*(A.T@A)
    G=(sums-D[:,None]-D[None,:])/2
    L=np.linalg.cholesky(G)
    c=(np.arange(n)+.5)*dt
    v=solve_triangular(L,c,lower=True)
    i=dt*(v@v)
    b=solve_triangular(L.T,v,lower=False)/(2*i)
    assert abs(2*dt*(b@c)-1)<2e-12
    assert abs(4*i*dt*(b@G@b)-1)<2e-12
    # The parabolic rate corresponds to b proportional to time.
    fixed=c/(2*dt*(c@c))
    pulse_i=1/(4*dt*(fixed@G@fixed))
    assert pulse_i<=i+1e-12
    return i,pulse_i,b

def rn(Q2=.4):
    # Independent charge example, f(u)=1-u^3+Q^2 u^4
    f=lambda u:1-u**3+Q2*u**4
    uh=brentq(f,1.,1.5)
    def rhs(t,u):
        return f(u[0]),u[0]**2
    ts=np.array([.85,1.6,2.5])
    sol=solve_ivp(rhs,[0,ts[-1]],[0,0],t_eval=ts,rtol=1.e-13,atol=1.e-15,method='DOP853')
    us,is_=sol.y
    slopes=np.diff(np.r_[0.,ts])/np.diff(np.r_[0.,S(xof(is_))])
    assert np.all(np.diff(slopes)<0) and slopes[-1]>uh**-2
    # Y'(x)=f/(1-x), logarithmic derivative w.r.t. I is 4 Q² u.
    assert np.all(np.diff(f(us)*np.exp(3*is_))>0)
    print("Charged example Q^2=.4  area %.8f  chords"%uh**-2,*(f"{v:.8f}" for v in slopes))

if __name__=="__main__":
    x1,x2=.30,.93
    ta,sa=ref(x1)
    tb,sb=ref(x2)
    exact=(1+.8)**(-2/3)
    c,b,best=fit(x1,x2,ta,tb)
    sec=(tb-ta)/(S(x2)-S(x1))
    assert exact<best<sec<tb/S(x2)<ta/S(x1)<1
    print("Y=x+0.8x^3  horizon area fraction %.10f"%exact)
    print(" x         I           S            T        Wmin/C      one cap")
    for x,t in ((x1,ta),(x2,tb)):
        i=-np.log1p(-x)/3
        print(f"{x:.2f}  {i:11.8f}  {S(x):11.8f}  {t:11.8f}  {1/(2*i):11.8f}  {t/S(x):11.8f}")
    print("chord %.10f  sharp %.10f  knot %.10f  jump %.10f"%(sec,best,c,b))
    print(" bins     abs err I1   abs err I2  sharp estimate  fixed pulse at T2")
    estimates=[]
    for n in (32,64,128,256,512,1024):
        va=experiment(ta,sa,n)[0]
        vb,ip,_=experiment(tb,sb,n)
        a=fit(xof(va),xof(vb),ta,tb)[2]
        estimates.append(a)
        print(f"{n:5d} {abs(va+np.log1p(-x1)/3):13.4g} {abs(vb+np.log1p(-x2)/3):12.4g} {a:15.9f} {tb/S(xof(ip)):16.9f}")
    errors=np.abs(np.array(estimates)-best)
    assert errors[-1]<6.e-8 and np.all(np.abs(errors[:-1]/errors[1:]-4)<.025)
    # The explicit triangle recurrence must agree for non-constant potentials.
    n=21
    V=potential(sb,np.linspace(0,tb,2*n+1))
    h=tb/(2*n)
    p=h*h*V/4
    k=np.zeros((2*n+1,n+1))
    k[1:,0]=-h/4*np.cumsum(V[:-1]+V[1:])
    for j in range(1,n):
        for i in range(j+1,2*n-j+1):
            d=i-j
            k[i,j]=((1-p[d-1])*k[i-1,j]+(1-p[d+1])*k[i,j-1]-
                    (1+p[d])*k[i-1,j-1])/(1+p[d])
    A=forward(V,h)
    for i in range(n):
        for j in range(i,n):
            assert abs(A[i,j]-(i==j)-h*(1+(i<j))*k[i+j+1,j-i])<1e-14
    print('Direct characteristic recurrence and second-order convergence passed')
    rn()
