"""Round two, leap 6. The exterior charges under Dirac's algebra.

Charges: G[N] = int T^00 N dV (a lapse N) and P[v] = int T^0k v_k dV (a shift v), with
    {G[N], G[M]} = P[N grad M - M grad N] / c^2,     {P[v], G[N]} = G[v . grad N],     {P[v], P[w]} = P[[v, w]].
G[N] is a surface integral of the exterior field exactly when N is harmonic (Green's identity). Three steps:
  step 1  harmonic lapses        ->  shifts N grad M - M grad N: every polynomial shift of zero divergence (l3_algebra.py);
  step 2  those shifts on harmonic lapses  ->  lapses v . grad N: tested here against every polynomial;
  step 3  arbitrary lapses       ->  shifts N grad M - M grad N: tested here against every polynomial vector field.
Then, in a plane with the origin removed (a ring of matter, or a body seen with tides from inside and outside),
the harmonic functions are z^a for every integer a, and
    zbar^b grad z^a - z^a grad zbar^b  is the field with Hamiltonian  -i z^a zbar^b   (any integers a, b);
with a + b = 2 the Hamiltonians are psi_n = r^2 e^(i n phi), n = a - b even, and {psi_n, psi_m} = 2i (n - m) psi_(n+m):
the algebra of Witt (Virasoro without a centre), with psi_0 = r^2 the angular momentum.
Run: .venv/bin/python letters/code/r1_dirac_closure.py
"""
from math import comb

import numpy as np

from l3_algebra import (divergence, from_vec, grad, harmonic_basis, monomials, padd, pmul, reduce, to_vec)


def poly_vec(p, n, d):
    return np.array([p.get(e, 0.0) for e in monomials(n, d)])


def divergence_free_basis(n, k):
    """All polynomial fields of degree k with zero divergence, as coefficient vectors (null space of div)."""
    mons, low = monomials(n, k), (monomials(n, k - 1) if k >= 1 else [])
    m = len(mons)
    if not low:
        return [np.eye(n * m)[i] for i in range(n * m)]
    A = np.zeros((len(low), n * m))
    for i in range(n):
        for j, e in enumerate(mons):
            if e[i]:
                f = list(e)
                f[i] -= 1
                A[low.index(tuple(f)), i * m + j] = e[i]
    _, s, vt = np.linalg.svd(A)
    return list(vt[np.sum(s > 1e-10):])


def step2(n, K):
    out = {}
    for deg in range(0, K + 1):                       # degree of the lapse reached
        vs = []
        for k in range(0, deg + 1):                   # shift of degree k, harmonic lapse of degree deg - k + 1
            d = deg - k + 1
            for v in divergence_free_basis(n, k):
                vf = from_vec(v, n, k)
                for h in harmonic_basis(n, d):
                    gh = grad(h, n)
                    acc = {}
                    for i in range(n):
                        acc = padd(acc, pmul(vf[i], gh[i]))
                    vs.append(poly_vec(acc, n, deg))
        out[deg] = (len(reduce(vs)), comb(deg + n - 1, n - 1))
    return out


def step3(n, K):
    out = {}
    for deg in range(0, K + 1):                       # degree of the shift reached
        vs = []
        for a in range(0, deg + 2):
            b = deg + 1 - a
            if b < a:
                continue
            for ea in monomials(n, a):
                for eb in monomials(n, b):
                    N, M = {ea: 1.0}, {eb: 1.0}
                    gN, gM = grad(N, n), grad(M, n)
                    f = [padd(pmul(N, gM[i]), pmul(M, gN[i]), -1.0) for i in range(n)]
                    vs.append(to_vec(f, n, deg))
        out[deg] = (len(reduce(vs)), n * comb(deg + n - 1, n - 1))
    return out


def ring_checks(rng):
    worst_field = worst_witt = 0.0
    for _ in range(200):
        z = complex(rng.normal(), rng.normal()) + 2.0
        a, b = int(rng.integers(-4, 5)), int(rng.integers(-4, 5))
        # grad of f(z) = f'(z) (1, i); grad of f(zbar) = f'(zbar) (1, -i)
        gza = a * z ** (a - 1) * np.array([1, 1j])
        gzb = b * z.conjugate() ** (b - 1) * np.array([1, -1j])
        field = z.conjugate() ** b * gza - z**a * gzb
        # Hamiltonian psi = -i z^a zbar^b: X = (d psi/dy, -d psi/dx)
        dpsi_dx = -1j * (a * z ** (a - 1) * z.conjugate() ** b + b * z**a * z.conjugate() ** (b - 1))
        dpsi_dy = -1j * (1j * a * z ** (a - 1) * z.conjugate() ** b - 1j * b * z**a * z.conjugate() ** (b - 1))
        worst_field = max(worst_field, np.max(np.abs(field - np.array([dpsi_dy, -dpsi_dx]))) / (1 + np.max(np.abs(field))))
        n, m = int(rng.integers(-5, 6)), int(rng.integers(-5, 6))
        r, phi = abs(z), np.angle(z)

        def grad_psi(k):                                # psi_k = r^2 e^(i k phi), gradient in (x, y)
            psi = r * r * np.exp(1j * k * phi)
            dr, dphi = 2 * psi / r, 1j * k * psi
            return np.array([dr * np.cos(phi) - dphi * np.sin(phi) / r, dr * np.sin(phi) + dphi * np.cos(phi) / r])

        gn, gm = grad_psi(n), grad_psi(m)
        pb = gn[0] * gm[1] - gn[1] * gm[0]              # {f, g} = f_x g_y - f_y g_x
        # with this sign of the bracket the structure constant is -2i (n - m); the algebra is Witt's either way
        target = -2j * (n - m) * r * r * np.exp(1j * (n + m) * phi)
        worst_witt = max(worst_witt, abs(pb - target) / (1 + abs(target)))
    return worst_field, worst_witt


if __name__ == "__main__":
    for n, K in ((3, 4), (2, 6)):
        s2, s3 = step2(n, K), step3(n, K)
        print(f"R^{n}: degree, [step 2: lapses reached, all polynomials], [step 3: shifts reached, all polynomial fields]")
        for d in range(K + 1):
            print(f"   {d}: {s2[d][0]:3d} {s2[d][1]:3d}    {s3[d][0]:3d} {s3[d][1]:3d}")
    f, w = ring_checks(np.random.default_rng(3))
    print(f"ring: zbar^b grad z^a - z^a grad zbar^b against the field of -i z^a zbar^b, integers of either sign: worst {f:.1e}")
    print(f"ring: {{psi_n, psi_m}} against -2i (n - m) psi_(n+m): worst {w:.1e}")
