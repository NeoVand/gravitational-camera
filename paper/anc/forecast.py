"""Forecast a third optimized shear measurement, m=1 and all works divided by C.

Only the two anchor readings enter the fit. A uniform half-grid of n bins
estimates them, then three separate wave experiments check the predictions.
The comparison class consists of convex Y with Y >= x. Random polygonal Y
test the functional inequalities, without claiming they are smooth metrics.
"""
from bisect import bisect_right
from math import log1p

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from example import S, analytic, experiment, fit, hinge_time, ref, time, xof

X = (.30, .93)
TEST = (.55, 1., 2.)
BINS = (128, 256, 512, 1024)
SIGNS = np.array([-1., +1., -1.])  # sign of W_Y - W_Z in the smooth example


def work(t, duration):
    # W/C=1/(2I), I= -log(1-x)/3. All three roots lie below .999.
    x = brentq(lambda v:duration(v)-t if v else -t, 0., .999, xtol=2.e-15)
    assert abs(duration(x)-t)<3.e-13
    return -1.5/log1p(-x)


def prediction(c,b,targets=TEST):
    return np.array([work(t,lambda x:hinge_time(x,c,b)) for t in targets])


def triplet(values):
    return " ".join(f"{v:11.8f}" for v in values)


def check_rectangles(times,c,b):
    """Monotonicity in measured x's at fixed T, including an early nonflat case.

    On x>c divide each total-duration Jacobian row by its positive factor.
    The row (-mu,b) then has strictly increasing mu with x. Interpolate the
    two endpoint rows to get the signs for a third row. At x<=c the
    forecast does not change. Check robust directions on a strict rectangle.
    """
    early = .5*(S(c)+times[0])
    targets = (TEST[0],early,*TEST[1:])
    xs,ys = (np.linspace(x-.002,x+.002,7) for x in X)
    forecasts = []
    for x1 in xs:
        row = []
        for x2 in ys:
            c1,b1,_ = fit(x1,x2,*times)
            assert TEST[0]<S(c1)<early<times[0]
            row.append(prediction(c1,b1,targets))
        forecasts.append(row)
    out = np.array(forecasts)
    assert np.ptp(out[:,:,0])<1.e-12
    # Before, between, after. A higher x means a lower measured optimum.
    assert np.all(np.diff(out[:,:,1:],axis=0)*np.array([-1,-1,1])>0)
    assert np.all(np.diff(out[:,:,1:],axis=1)*np.array([1,-1,-1])>0)
    assert out[0,-1,1]==np.max(out[:,:,1])
    assert out[-1,-1,2]==np.min(out[:,:,2])
    assert out[-1,0,3]==np.max(out[:,:,3])
    assert np.max(abs(out[3,3]-prediction(c,b,targets)))<1.e-12
    # At T=S(c) a new fit with c_new>=c has the same forecast. For c_new<c
    # expand the duration integral over [c_new,c]. At fixed T inversion
    # moves the root by b*(c-c_new)^2/(3*c) to leading order. This gives
    # a quadratic change in work despite a first-order change in the knot.
    baseline = -1.5/log1p(-c)
    coefficient = b/(2*c*(1-c)*log1p(-c)**2)
    for j in (10,12,14,16,18):
        for sign in (-1,1):
            cj,bj,_ = fit(X[0]+sign*2.**(-j),X[1],*times)
            diff = baseline-prediction(cj,bj,(S(c),))[0]
            assert sign*(c-cj)>0
            if cj>=c:
                assert abs(diff)<3.e-13
            else:
                ratio = diff/(coefficient*(c-cj)**2)
                assert abs(ratio-1)<2*(c-cj)
    print("PASS three strict rectangle directions and flat-to-quadratic onset at S(c)")


def check_waves():
    # Fit the continuum anchors and evaluate the true work by quadrature.
    times = tuple(time(x,analytic) for x in X)
    c,b,_ = fit(*X,*times)
    assert TEST[0]<S(c)<times[0]<TEST[1]<times[1]<TEST[2]
    wz = prediction(c,b)
    wy = np.array([work(t,lambda x:time(x,analytic)) for t in TEST])
    assert np.all(SIGNS*(wy-wz)>0)
    print("m=1, Y=x+0.8x^3, anchors x=.30,.93 at T=%.9f,%.9f"%times)
    print(f"c={c:.10f}  b={b:.10f}  bc/(1+b)={b*c/(1+b):.10f}  S(c)={S(c):.9f}")
    print("All triples in half-time order T=(0.55, 1.00, 2.00), work divided by C")
    print("Exact forecast Z ",triplet(wz))
    print("Exact optimum  Y ",triplet(wy))

    # The direct wave calculation uses u(z), the retarded kernel and the
    # work Gram matrix. The fixed rate is q=3(1-t^2/T^2)/(4T), even in t.
    # Fitting with finite-grid readings tests convergence, not certification.
    end,sol = ref(.995)
    assert end>TEST[-1]
    print("bins      Z from both binned anchors     |       direct binned optimum Y       |       direct parabolic pulse")
    rows = []
    for n in BINS:
        observed = [xof(experiment(t,sol,n)[0]) for t in times]
        cn,bn,_ = fit(*observed,*times)
        predicted = prediction(cn,bn)
        direct = np.array([experiment(t,sol,n)[:2] for t in TEST])
        optimum, raw = .5/direct.T
        assert np.all(SIGNS*(optimum-predicted)>0)
        assert np.all(raw>optimum) and raw[1]>predicted[1]
        rows.append([predicted,optimum,raw])
        print(f"{n:4d} {triplet(predicted)} | {triplet(optimum)} | {triplet(raw)}")
    forecasts,opta,pulses = np.array(rows).transpose(1,0,2)
    assert np.max(np.abs(forecasts[:,0]-wz[0]))<1.e-12
    # The first forecast is locally independent of both observations.
    for err in (forecasts[:,1:]-wz[1:], opta-wy):
        assert np.max(abs(err[:-1]/err[1:]-4))<.02
    pulse_changes = np.diff(pulses,axis=0)
    assert np.max(abs(pulse_changes[:-1]/pulse_changes[1:]-4))<.02
    extrap = pulses[-1]+pulse_changes[-1]/3
    assert np.all(extrap>wy)
    assert np.all(SIGNS*(extrap-wz)>0)  # observed here, not universal outside
    print("Parabolic pulse, second-order extrapolation ",triplet(extrap))
    # Only the middle lower bound holds for arbitrary unit-strain rates.
    # A shorter parabolic pulse padded with zeros remains admissible and
    # its work is unchanged, exceeding both exterior optimized ceilings.
    padded = .5/experiment(TEST[0]/2,sol,BINS[-1])[1]
    assert padded>max(wz[0],wz[2])
    print(f"PASS second-order mesh checks. Raw padded pulse {padded:.5f} exceeds both outer forecasts.")
    check_rectangles(times,c,b)


class Polygon:
    """Y=x+sum_j weight_j (x-knot_j)_+, with all weights positive.

    Each segment is a*x-d. Independent duration quadrature breaks at each
    knot and uses x=v^3, including the regular UV limit. At a knot use the
    right slope. Adjacent segment checks cover both one-sided values.
    """
    def __init__(self,knots,weights):
        assert len(knots)==len(weights)>0 and min(weights)>0
        assert 0<knots[0] and knots[-1]<1 and np.all(np.diff(knots)>0)
        self.left = [0.,*knots]
        self.lines = [(1.,0.)]
        self.prefix = [0.]
        for j,(x,w) in enumerate(zip(knots,weights)):
            self.prefix.append(self.prefix[-1]+self.integral(j,x))
            a,d = self.lines[-1]
            self.lines.append((a+w,d+w*x))

    def index(self,x):
        return bisect_right(self.left,x)-1

    def integral(self,j,x):
        a,d = self.lines[j]
        if x==self.left[j]:
            return 0.
        def integrand(v):
            return (v*v/(a*v**3-d)**(2/3))/(1-v**3) if v else 1.
        return quad(integrand,self.left[j]**(1/3),x**(1/3),
                    epsabs=5.e-13,epsrel=5.e-13)[0]

    def duration(self,x):
        j = self.index(x)
        return self.prefix[j]+self.integral(j,x)

    def __call__(self,x):
        a,d = self.lines[self.index(x)]
        return a*x-d


def verify(Y,x1,x2):
    c,b,_ = fit(x1,x2,Y.duration(x1),Y.duration(x2))
    assert 0<c<x1 and b>0
    def difference(x):
        return Y(x)-x-b*max(0.,x-c)

    # On each common cell D=Y-Z is linear. The duration difference has
    # derivative of the opposite sign, so test its extrema, the shared
    # knots, and interior probes. At x=1 only test D, as each time diverges.
    edges = sorted({*Y.left,c,x1,x2,1.})
    probes = set(edges[:-1])
    for a,d in zip(edges[:-1],edges[1:]):
        probes.add((a+d)/2)
        da,dd = difference(a),difference(d)
        if da*dd<0:
            r = a+(d-a)*da/(da-dd)
            if 0<r<1:
                probes.add(r)
        if a>=x2:
            assert min(da,dd)>-2.e-11
            # x-Y/Y' is constant on a linear segment. Its post-anchor
            # lower bound is the intercept of the extrapolated tangent.
            x = (a+d)/2
            slope,intercept = Y.lines[Y.index(x)]
            h = x-Y(x)/slope
            assert abs(h-intercept/slope)<2.e-14
            assert h>=b*c/(1+b)-2.e-11
    probes.update(np.linspace(.001,.995,57))
    signs = []
    for x in sorted(probes):
        delta = Y.duration(x)-hinge_time(x,c,b)
        if x in (x1,x2):
            assert abs(delta)<3.e-12
        else:
            sign = 1 if x1<x<x2 else -1
            assert sign*delta>=-2.e-11,(x1,x2,x,delta)
            if abs(delta)>2.e-10:
                signs.append(sign)
    return len(probes),set(signs)


def check_polygons():
    rng = np.random.default_rng(814027)
    probes = 0
    for _ in range(50):
        x1,x2 = rng.uniform(.19,.49),rng.uniform(.67,.94)
        # At least one new slope in each of the three test intervals.
        fixed = [rng.uniform(.025,x1-.01),rng.uniform(x1+.01,x2-.01),
                 rng.uniform(x2+.01,.975)]
        knots = sorted(fixed+list(rng.uniform(.02,.975,rng.integers(0,8))))
        weights = np.exp(rng.uniform(-3.5,.2,len(knots)))
        count,signs = verify(Polygon(knots,weights),x1,x2)
        assert signs=={-1,1}
        probes += count
    # Equality can persist on a whole interval when the profiles coincide.
    for knots,weights in (([.17],[.8]),([.17,.96],[.8,.2])):
        verify(Polygon(knots,weights),*X)
    print(f"PASS 50 convex polygons, {probes} duration probes including extrema, all late intercepts")
    print("PASS identical hinge and late extra bend")


if __name__=="__main__":
    check_waves()
    check_polygons()
