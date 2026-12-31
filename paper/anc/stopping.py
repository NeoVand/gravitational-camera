"""Independent checks of the stopping bounds and the finite-prefix construction."""
import math
from scipy.integrate import quad

ln2 = math.log(2)


def g(t):
    return math.exp(2*(1-1/t)) if t > 0 else 0.


def profile(s, increments):
    # Use the log coordinate even for very late, extremely narrow layers.
    x = -math.expm1(-s)
    return x+x**3+sum(d*g(-math.expm1(3*j-s)) for j,d in increments if 3*j<s)


def records(stream):
    m = 0
    out = []
    for j, a in enumerate(stream, 1):
        if a > m:
            out.append((j, (2.**-m-2.**-a)/2))
            m = a
    return out


def mean(y, n):
    return (quad(lambda s:y(s)**(-2/3), n*ln2,(n+1)*ln2,
                 epsabs=2e-13,epsrel=2e-13)[0]/ln2)**(-1.5)


def time(s, y):
    return quad(lambda w:w*w/y(w**3)**(2/3), 0., s**(1/3),
                epsabs=1.e-12,epsrel=1.e-12)[0]


def check(y, h, beta, lh, k):
    b = [0.]+[mean(y, i) for i in range(1,32)]
    for n in range(2,31):
        assert y(n*ln2) <= b[n]+1.e-14 <= y((n+1)*ln2)+2.e-14
        t = 2**(-n*beta)
        assert b[n] <= h+1.e-14
        assert h*(h-b[n]) <= lh*t/(3*beta**2)+1.e-13
        upper = b[n-1]+2*(b[n+1]-b[n-1])/beta+k*t/(6*beta**2*b[n-1])
        assert b[n+1] <= h+1.e-14 and h <= upper+1.e-13


# Nonconstant transverse P: chi=0 and alpha=(1+exp(-s))/2.
# Then a=exp(-s/2-(1-exp(-s))/2) and Y_dot=a.
# Write w=exp(-s/2). The simple horizon is w=0, a is analytic
# in w with a simple zero. Y and a have the required UV expansion.
def transverse(s):
    return 2*quad(lambda w:math.exp((w*w-1)/2),math.exp(-s/2),1.)[0]


h = transverse(math.inf)
check(transverse,h,.5,3*h/2,0.)
print(f"PASS nonconstant P, beta=1/2 H={h:.9f}, 29 pairs of intervals")
check(lambda s:profile(s,[]),2.,1.,24.,72.)
for j in (1,2,3,4,6):
    y = lambda s:profile(s,[(j,2.)])
    a = time(3*j,y)
    assert a == time(3*j,lambda s:profile(s,[]))
    assert a >= j/2**(2/3)
    assert y(3*j+1)>profile(3*j+1,[])
    # Horizon slope 4+4 exp(3j). On (0,1], g''<=4 exp(2) sup w^4 exp(-2w)<9.
    # Thus N=6Y(1-x)Y'' <=24*(6+18 exp(3j)) on the layer.
    check(y,4.,1.,48*(1+math.exp(3*j)),24*(6+18*math.exp(3*j)))
    print(f"delay {j} agreement through T={a:.8f}  area {2**(-2/3):.8f} vs {4**(-2/3):.8f}")
print("PASS scalar baseline and five delays, 174 pairs of intervals")

count = 0
for a in range(5):
    for b in range(5):
        for c in range(5):
            stream = [a,0,b,a,c,0,0]
            inc = records(stream)
            h = profile(math.inf,inc)
            assert -1-math.log2(2.5-h) == max(stream)
            assert h**(2/3)<2
            for n in range(1,len(stream)):
                short = records(stream[:n])
                for t in (0,1.27*n,3*n):
                    assert profile(t,short)==profile(t,inc)
            count += 1
print(f"PASS {count} streams, prefix agreement and exact maximum decoding")
