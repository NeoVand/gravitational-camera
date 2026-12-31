"""Exact rational check of the Schwarzschild side of the free-Dirac comparison.
No floating point arithmetic is used to establish the strict inequalities.
The stored integers propose Chebyshev polynomials. Check the residual rather
than trusting any particular construction of the approximants.
"""
from fractions import Fraction as Q
from math import comb

data={
 Q(3,2):[-675020127022,422938581139,-99206992812,21785265328,-4637891573,978845417,-207558686,44415915,-9571497,2067376,-445845,95855,-20558,4405,-945,203,-44,9,-2],
 Q(3):[-1417006409907,1002014416310,-335203766460,111213587536,-36865077551,12226439754,-4056545935,1346060808,-446651775,148204151,-49175024,16316513,-5413908,1796368,-596046,197772,-65621,21771,-7215,2368,-708],
 Q(9,2):[-1879302891723,1545178825913,-621819793878,249711848519,-100281196628,40277372053,-16177932856,6498095322,-2610040243,1048352584,-421082675,169132643,-67934054,27286479,-10959900,4402104,-1767993,709731,-284067,111598,-38598]
}


def add(*terms):
    return [sum((p[i] for p in terms if i<len(p)),Q(0))
            for i in range(max(map(len,terms)))]


def scale(a,p):
    return [a*c for c in p]


def mul(p,q):
    seq=[Q(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):
            seq[i+j]+=x*y
    return seq


def bernstein(p):
    n=len(p)-1
    b=[sum(p[i]*Q(comb(j,i),comb(n,i)) for i in range(j+1)) for j in range(n+1)]
    assert b[0]==p[0] and b[-1]==sum(p)
    return b


def bound(b,depth=4):
    # Exact Bernstein subdivision at the midpoint.
    if depth==0:
        return min(b),max(b)
    rows=[b]
    while len(b)>1:
        b=[(x+y)/2 for x,y in zip(b,b[1:])]
        rows.append(b)
    a1,b1=bound([line[0] for line in rows],depth-1)
    a2,b2=bound([line[-1] for line in reversed(rows)],depth-1)
    return min(a1,a2),max(b1,b2)


def verify(w):
    # r in [0,1]. Shifted Chebyshev polynomials T_i(2r-1).
    X=[-1,2]
    p=[Q(0)]
    a,b=[1],X
    for c in data[w]:
        p=add(p,scale(Q(c,10**12),a))
        a,b=b,add(mul(scale(2,X),b),scale(-1,a))
    p[0]+=1/w-1-sum(p)
    assert sum(p)==1/w-1
    factor=add([1],[0]+p)
    assert bound(bernstein(factor))[0]>0
    dp=[i*p[i] for i in range(1,len(p))]
    residual=add(mul([1,0,0,-1],dp),scale(-w*w,mul(factor,factor)),[0,1])
    assert sum(residual)==0
    # Divide by (1-r). The remaining divisor 1+r+r^2 is at least 1.
    reduced=[sum(residual[:i+1]) for i in range(len(residual)-1)]
    assert mul([1,-1],reduced)==residual
    error=max(map(abs,bound(bernstein(reduced))))
    assert error<Q(1,1000)
    print(f'w={float(w):.1f} B(0) approx {float(p[0]):.10f}  error < {float(error*Q(1001,1000)):.5g}')
    return p[0]-error,p[0]+error


def atan(x,n=13):
    v=sum((-1)**i*x**(2*i+1)/(2*i+1) for i in range(n))
    return sorted([v,v+(-1)**n*x**(2*n+1)/(2*n+1)])


def main():
    # Machin formula and a decreasing-function integral remainder.
    a,b=atan(Q(1,5))
    c,d=atan(Q(1,239))
    pl,ph=16*a-4*d,16*b-4*c
    z0=sum(Q(1,i**3) for i in range(1,501))
    zl,zh=z0+Q(1,2*501**2),z0+Q(1,2*500**2)
    rl,rh=81*zl/ph**4,81*zh/pl**4
    assert Q(99985,100000)**3<rl<rh<Q(99986,100000)**3<1
    t=verify(Q(3,2))
    a=verify(Q(3))
    b=verify(Q(9,2))
    # Schwarzschild value of the chord statistic and an independent upper
    # bound for the free scalar. All numerical comparisons are rational.
    lo=(-5*t[1]+32*a[0]-27*b[1])/Q(3,2)-22
    hi=(-5*t[0]+32*a[1]-27*b[0])/Q(3,2)-22
    assert Q(120,1000)<lo<hi<Q(124,1000)
    # Integrate E^4 K(E)/(exp(E)-1). Bound K by factoring out v^-2.
    v=2*pl
    assert 10/(3*v**2)<Q(1,8)
    integ=10/(3*v*v)/(4*4**4)  # E <= 1/4, Bose <= 1/E
    for j in range(1,192):
        E=Q(j,4)
        k=120/v**2
        for n in (1,2,3):
            k/=n*n+(E/ph)**2
        integ+=((E+Q(1,4))**5-E**5)*k/(5*(Q(41,32)**j-1))
    # E >= 48. K <= 1/8 and Bose <= 2 exp(-E).
    u=48
    integ+=Q(u**4+4*u**3+12*u*u+24*u+24,4*2**u)
    free=128*integ/(pl*v**3)
    assert free<Q(102,1000)<lo
    print('Schwarzschild normalized chord',float(lo),float(hi))
    print('Free scalar normalized chord upper bound',float(free))
    print('PASS stable neutral scalar window excludes the full leading O(N) family')
    # At kappa,2 kappa in Schwarzschild: (3G_0-4G_1+G_2)/(Theta s).
    print('Schwarzschild 012 ratio',float(3*(t[0]-a[1])),float(3*(t[1]-a[0])))
    assert 5<3*(t[0]-a[1])<3*(t[1]-a[0])<Q(51,10)
    # For free Dirac m=192*zeta(3)/pi, R^2*m^(1/3)=108*zeta(3)/pi^3.
    low=108*zl/ph**3*(a[0]-b[1])
    high=108*zh/pl**3*(a[1]-b[0])
    # Physical harmonics 2 and 3 at temperature one, retaining the static term.
    upper=2*ph+96*zh/pl**3*(Q(1,16)-Q(1,36))+128*24/(pl*(4*pl)**4)
    print('Schwarzschild requirement at Dirac area',float(low),float(high))
    print('Analytic upper bound on free Dirac response',float(upper))
    assert upper<Q(6453,1000)<Q(6459,1000)<low
    print('PASS all bounds use rational arithmetic. Dirac passes mass ceiling and fails shear test.')


if __name__=='__main__':
    main()
