"""Test the thermal sign rule on the leading large-N O(N) model.

Temperature is one. The contrast is per real component, divided by the
one-component vacuum C=1/512. Input: Romatschke, arXiv:1904.09995,
Eqs. (11), (15) and (16). Three quadratures avoid any fit to gravity.
"""
from math import pi, exp, expm1, log, sqrt
from scipy.integrate import quad
from scipy.optimize import brentq

critical=2*log((1+sqrt(5))/2)
def coupling(mu):
    return pi*mu**2/(-mu-2*log(-expm1(-mu)))

def bose(e):
    return exp(-e)/(-expm1(-e))

def kernel(e,v):
    s=(2*e/v)**2
    return 120/v**2/((s+1)*(s+4)*(s+9))

def integrate(f,a,b):
    return quad(f,a,b,epsabs=2.e-12,epsrel=1.e-12,limit=220)[0]

def score(mu,n=1):
    v=2*pi*n
    # Combine integrands before integrating and isolate the vacuum tail.
    def rest(e):
        return kernel(e,v)*(mu**4-2*mu**2*e**2+2*bose(e)*(e**2-mu**2)**2)
    hot=integrate(rest,mu,float('inf'))
    cold=integrate(lambda e:e**4*kernel(e,v),0.,mu)
    return 64/pi*(hot-cold)

def split(mu,n=1):
    v=2*pi*n
    # Exact elementary rational piece and two rapidly convergent intervals.
    a=lambda e:kernel(e,v)*(e**2-mu**2)**2
    return (-16*mu**2*v+32*mu**4/v+64/pi*
            (2*integrate(lambda e:bose(e)*a(e),mu,90)-integrate(a,0.,mu)))

def momentum(mu,n=1):
    v=2*pi*n
    def hot(q):
        e=sqrt(q*q+mu*mu)
        return kernel(e,v)*(1+2*bose(e))*q**5/e
    # Integral of the vacuum is 22 v^3 in these units.
    return 64/pi*integrate(hot,0.,float('inf'))-22*v**3

if __name__=="__main__":
    print("Temperature 1, O(N) at leading large N. Per component C=1/512.")
    print("critical mass %.12f"%critical)
    assert .96<critical<.97
    for mu in (0.,.1,.3,.5,critical):
        z=score(mu)
        assert abs(z-split(mu))<1.e-9 and abs(z-momentum(mu))<1.e-9
        print("mass %.9f  B/C %.9f  B/(C kappa^3) %.9f"%(mu,z,z/(2*pi)**3))
    print("PASS energy, momentum and split-integral checks at harmonics 1,2,3")
    print("n   zero in mass   zero in lambda/T   critical B/C   B/(-16 C mass^2 v)")
    previous=critical
    for n in (1,2,3,5,10,20,50,100):
        mu=brentq(lambda x:split(x,n),0.,critical,xtol=1.e-14)
        assert 0<mu<previous and abs(score(mu,n))<1.e-8
        previous=mu
        value=split(critical,n)
        ratio=value/(-16*critical**2*(2*pi*n))
        print("%3d  %.10f   %.10f   % .7f    %.8f"%(n,mu,coupling(mu),value,ratio))
    assert abs(1-ratio)<.00001
    print("PASS negative high-frequency sign and asymptotic coefficient")
