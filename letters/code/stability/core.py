"""Core of the paired-tides count. Units: body radius a = 1, camera sphere R_c = e^Lam, t = 1/R_c.

Data model (both protocols): the density in sector (L, M) is f(r) Y_LM, f in L^2([0,1], r^2 dr) (density unknown at
every point alike).  The data are linear in the radial moments q_j = int_0^1 f r^(L+2j) r^2 dr, with weights W_Lj, in
channels with white noise.  Sector operator F_L = W M; squared singular values = eig(W Gin W), Gin_jk = 1/(2L+2j+2k+3).
A rung is counted if sigma > sigma_top / SNR.
"""
import math
import numpy as np
from scipy.special import gammaln

LAM3 = math.log(3.0)


def h(p):
    return 0.0 if p <= 0 or p >= 1 else -p * math.log(p) - (1 - p) * math.log(1 - p)


# ---------------------------------------------------------------- inside residual (pivot of r^(L+2j) in L^2(r^2 dr))
def log_piv_in(L, j):
    """ln of the absolute pivot beta_Lj of r^(L+2j) (as u^(e), e = L+2j+1, in L^2(du)) against the lower rungs,
    times sqrt(3) so that beta_00 = 1.  Closed form of Cauchy's determinant ratio."""
    j = np.asarray(j, dtype=float)
    e = L + 2 * j + 1
    return gammaln(j + 1) + gammaln(L + j + 1.5) - gammaln(L + 2 * j + 1.5) - 0.5 * np.log(2 * e + 1) + 0.5 * math.log(3)


def log_piv_out(L, j):
    """Outside residual of the single-mass protocol: u^(L+2j+2) in L^2(du) (held positions uniform in volume)."""
    j = np.asarray(j, dtype=float)
    e = L + 2 * j + 2
    return gammaln(j + 1) + gammaln(L + j + 2.5) - gammaln(L + 2 * j + 2.5) - 0.5 * np.log(2 * e + 1) + 0.5 * math.log(5)


# ---------------------------------------------------------------- single mass: Gegenbauer weights
def log_alpha(L, j):
    """Coefficient of P_L in C^(2)_(L+2j), divided by (2L+1): (2)_(L+j)(3/2)_j/((3/2)_(L+j) j!)  (=1 at L=j=0)."""
    j = np.asarray(j, dtype=float)
    return gammaln(L + j + 2) + gammaln(j + 1.5) - gammaln(L + j + 1.5) - gammaln(j + 1)


def log_w_single(L, j, Lam):
    return -(L + 2 * np.asarray(j, float)) * Lam + log_alpha(L, j)


# ---------------------------------------------------------------- pairs: Clebsch-Gordan weights
def log_cg000(l1, l2, L):
    """ln |<l1 0 l2 0 | L 0>|, l1+l2+L even, triangle."""
    g2 = l1 + l2 + L
    g = g2 // 2
    v = 0.5 * math.log(2 * L + 1)
    v += 0.5 * (math.lgamma(2 * g - 2 * l1 + 1) + math.lgamma(2 * g - 2 * l2 + 1) + math.lgamma(2 * g - 2 * L + 1)
                - math.lgamma(2 * g + 2))
    v += math.lgamma(g + 1) - math.lgamma(g - l1 + 1) - math.lgamma(g - l2 + 1) - math.lgamma(g - L + 1)
    return v


def log_chan(l1, l2, L, tides="points"):
    """ln of the weight (without t^N) of channel (l1, l2) -> sector L, N = l1 + l2, rung j = (N-2-L)/2.
    tides = 'points': point masses on the sphere R_c, white noise over (y, y') on S^2 x S^2.
    tides = 'harmonic': orthonormal harmonic tides (r/R_c)^l Y_lm, white noise on each B(e_i, e_k).
    tides = 'volume': point masses, each uniform in volume outside R_c (the single-mass model's measure)."""
    N = l1 + l2
    v = math.log(0.5 * (N - L) * (N + L + 1))
    v += 0.5 * (math.log(2 * l1 + 1) + math.log(2 * l2 + 1) - math.log(4 * math.pi) - math.log(2 * L + 1))
    v += log_cg000(l1, l2, L)
    if tides == "points":
        v += 2 * math.log(4 * math.pi) - math.log(2 * l1 + 1) - math.log(2 * l2 + 1)
    return v


_cache = {}


def log_chan_vec(l1, l2, L, tides="points"):
    """Vectorised log_chan over arrays l1, l2 (same N)."""
    l1 = np.asarray(l1, float); l2 = np.asarray(l2, float)
    N = l1 + l2
    g = (l1 + l2 + L) / 2
    cg = 0.5 * math.log(2 * L + 1) + 0.5 * (gammaln(2 * g - 2 * l1 + 1) + gammaln(2 * g - 2 * l2 + 1)
                                           + gammaln(2 * g - 2 * L + 1) - gammaln(2 * g + 2)) \
        + gammaln(g + 1) - gammaln(g - l1 + 1) - gammaln(g - l2 + 1) - gammaln(g - L + 1)
    v = np.log(0.5 * (N - L) * (N + L + 1)) + 0.5 * (np.log(2 * l1 + 1) + np.log(2 * l2 + 1) - math.log(4 * math.pi)
                                                    - math.log(2 * L + 1)) + cg
    if tides in ("points", "volume"):
        v = v + 2 * math.log(4 * math.pi) - np.log(2 * l1 + 1) - np.log(2 * l2 + 1)
    if tides == "volume":     # each mass uniform in volume outside R_c: radial norm 1/sqrt(2l-1) per mass
        v = v - 0.5 * np.log(2 * l1 - 1) - 0.5 * np.log(2 * l2 - 1)
    return v


def log_w_pair(L, j, Lam, tides="points", ordered=True):
    """ln W_Lj = ln( t^N * sqrt(sum over channels of weight^2) ), N = L + 2j + 2.  ordered=True counts (l1,l2) and
    (l2,l1) as separate data (white noise on S^2 x S^2)."""
    key = (L, int(j), tides, ordered)
    if key not in _cache:
        N = L + 2 * int(j) + 2
        l1 = np.arange(1, N)
        l2 = N - l1
        ok = np.abs(l1 - l2) <= L
        if not ordered:
            ok &= l1 <= l2
        x = 2 * log_chan_vec(l1[ok], l2[ok], L, tides)
        m = x.max()
        _cache[key] = 0.5 * (m + math.log(np.exp(x - m).sum()))
    return -(L + 2 * int(j) + 2) * Lam + _cache[key]


# ---------------------------------------------------------------- pivot counts
def count_pivot(Lsnr, Lam=LAM3, protocol="single", tides="points", ordered=True, weights=True, ref=None,
                return_ref=False):
    """Count rungs (times 2L+1) whose pivot amplitude exceeds the reference amplitude / SNR, ln SNR = Lsnr.
    The reference is the (L=0, j=0) pivot, which is the top singular value to within a few per cent."""
    tot = 0
    nmax = int(Lsnr / Lam) + 40
    if ref is None:
        ref = amp(0, 0, Lam, protocol, tides, ordered, weights)
    for L in range(nmax + 1):
        if -L * Lam + 40 < -Lsnr:
            break
        cnt = 0
        for j in range(nmax // 2 + 2):
            a = amp(L, j, Lam, protocol, tides, ordered, weights)
            if a - ref + Lsnr > 0:
                cnt += 1
            elif j > 3 and a - ref + Lsnr < -30:
                break
        tot += (2 * L + 1) * cnt
    return (tot, ref) if return_ref else tot


def amp(L, j, Lam, protocol, tides="points", ordered=True, weights=True):
    if protocol == "single":
        w = log_w_single(L, j, Lam) if weights else -(L + 2 * j) * Lam
        return float(w + log_piv_in(L, j) + log_piv_out(L, j))
    if protocol == "pair":
        w = log_w_pair(L, j, Lam, tides, ordered) if weights else -(L + 2 * j) * Lam
        return float(w + log_piv_in(L, j))
    if protocol == "pair_residual_only":     # threshold n(Lam + h) with exact Cauchy residual, no weights
        return float(-(L + 2 * j) * Lam + log_piv_in(L, j))
    raise ValueError(protocol)


def N1(Lsnr, Lam=LAM3):
    return (math.floor(Lsnr / Lam) + 1) ** 2


def kappa_int(Lam, c):
    from scipy.integrate import quad
    return Lam ** 3 * quad(lambda p: (2 / 3) * (1 - 2 * p) / (Lam + c * h(p)) ** 3, 0, 0.5, epsrel=1e-12, limit=200)[0]
