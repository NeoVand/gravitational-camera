"""Exact checks of the tilted probes. Standard library, no external data."""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement

PRIME = 1009
ROWS = [(0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
ETA = [[-1, 0, 0], [0, 1, 0], [0, 0, 1]]


def transpose(a):
    return list(map(list, zip(*a, strict=True)))


def matmul(a, b):
    cols = transpose(b)
    return [[sum(x*y for x, y in zip(v, col, strict=True)) for col in cols] for v in a]


def add(*args):
    return [[sum(vals) for vals in zip(*rows, strict=True)] for rows in zip(*args, strict=True)]


def scale(c, a):
    return [[c*x for x in row] for row in a]


def rank_det_mod(matrix):
    """Output rank and determinant (None for rectangular) modulo PRIME."""
    a = [[int(x) % PRIME for x in row] for row in matrix]
    rows, cols = len(a), len(a[0])
    rank, det = 0, 1
    for j in range(cols):
        pivot = next((i for i in range(rank, rows) if a[i][j]), None)
        if pivot is None:
            continue
        if rank != pivot:
            a[rank], a[pivot] = a[pivot], a[rank]
            det = -det
        top = a[rank]
        det = det * top[j] % PRIME
        inv = pow(top[j], -1, PRIME)
        for i in range(rank+1, rows):
            mul = a[i][j] * inv % PRIME
            if mul:
                a[i] = [(x - mul*y) % PRIME for x, y in zip(a[i], top, strict=True)]
        rank += 1
    return rank, (None if rows != cols else (det if rank == rows else 0))


def inverse_and_det(a):
    n = len(a)
    b = [list(map(Q, row)) + [Q(i == j) for j in range(n)] for i, row in enumerate(a)]
    det = Q(1)
    for j in range(n):
        pivot = next(i for i in range(j, n) if b[i][j])
        if pivot != j:
            b[j], b[pivot] = b[pivot], b[j]
            det = -det
        divisor = b[j][j]
        det *= divisor
        top = b[j] = [x/divisor for x in b[j]]
        for i in range(n):
            if i != j and b[i][j]:
                mul = b[i][j]
                b[i] = [x-mul*y for x, y in zip(b[i], top, strict=True)]
    return [row[n:] for row in b], det


def chi(x):
    assert 0 < x < PRIME
    return 1 if pow(x, (PRIME - 1)//2, PRIME) == 1 else -1


def probes():
    return [[[chi(1 + 24*i + 8*a + j) for j in range(8)] for a in range(3)]
            for i in range(12)]


def entry(p, a, b):
    linear = [p[a][j]*(i == b) + p[b][j]*(i == a) for i in range(3) for j in range(8)]
    quad = [p[a][i]*p[b][j] + (i != j)*p[a][j]*p[b][i]
            for i, j in combinations_with_replacement(range(8), 2)]
    return linear + quad


def system(ps, gs, baseline=ETA):
    out, rhs = [], []
    for p, g in zip(ps, gs, strict=True):
        t = entry(p, 0, 0)
        for a, b in ROWS:
            out.append([g[0][0]*x - g[a][b]*y
                        for x, y in zip(entry(p, a, b), t, strict=True)])
            rhs.append([g[a][b]*baseline[0][0] - g[0][0]*baseline[a][b]])
    return out, rhs


def witness():
    ps = probes()
    assert all(rank_det_mod(p)[0] == 3 for p in ps)
    print('All twelve 3 x 8 probes have rank three modulo', PRIME)
    q0, _ = system(ps, [ETA]*12)
    # Trace-free projection in the metric ETA, independently of the 00 chart.
    tf = []
    third = pow(3, -1, PRIME)
    for p in ps:
        trace = [-a+b+c for a, b, c in zip(*(entry(p, j, j) for j in range(3)), strict=True)]
        for a, b in ROWS:
            tf.append([z - third*ETA[a][b]*t for z, t in zip(entry(p, a, b), trace, strict=True)])
    assert rank_det_mod(tf) == (60, 876)
    assert rank_det_mod(q0) == (60, 815)
    print('60 x 60 trace-free rank, determinant modulo 1009:', rank_det_mod(tf))
    print('60 x 60 00-chart rank, determinant modulo 1009:', rank_det_mod(q0))
    inv, determinant = inverse_and_det(q0)
    norm = max(sum(map(abs, row)) for row in inv)
    assert determinant.denominator == 1 and int(determinant) % PRIME == 815
    assert int(determinant) * pow(3, -12, PRIME) % PRIME == 876
    print('00-chart determinant over integers:', determinant)
    print('00-chart infinity norm of inverse:', norm)
    print('strict integer upper bound:', int(norm)+1)
    # Perturb just the first measured g_01 at the free, untilted law y = 0.
    eps = Q(1, 10**6)
    measured = [[row[:] for row in ETA] for p in ps]
    measured[0][0][1] = measured[0][1][0] = eps
    lhs, rhs = system(ps, measured)
    hinv, _ = inverse_and_det(lhs)
    yhat = matmul(hinv, rhs)
    assert matmul(lhs, yhat) == rhs
    assert max(sum(abs(x-y) for x,y in zip(a,b,strict=True))
               for a,b in zip(lhs,q0,strict=True)) == 80*eps
    assert max(abs(z) for (z,) in rhs) == eps
    knorm = max(sum(map(abs, row)) for row in hinv)
    assert 80*eps*knorm < 1
    err = max(abs(z) for (z,) in yhat)
    bound = knorm*eps*(1+80*err)/(1-80*knorm*eps)
    assert 0 < err <= bound < Q(1,1000)
    print('PASS perturbed normalized g_01 at epsilon=1/1000000, exact error <= bound < 1/1000')


def finite():
    # Variable a denotes Z = eta H. D positive or negative definite, or zero. h=1/1024.
    # Generate unnormalized integer multiples of the actual finite metrics.
    k = 1024
    a = [[(3*i+2*j) % 5 - 2 for j in range(8)] for i in range(3)]
    ps = probes()
    for sign in [1, -1, 0]:
        d = [[sign*(i+1)*(i == j) for j in range(8)] for i in range(8)]
        w = add(matmul(transpose(a), matmul(ETA, a)), d)
        # ||P||_F < 5, ||A||_F < 10, ||W||_2 < 108.
        assert sum(x*x for row in a for x in row) < 100
        assert 2*5*10*k + 25*108 < k*k
        gs = []
        for p in ps:
            r = matmul(p, transpose(a))
            gs.append(add(scale(k*k, ETA), scale(k, add(r, transpose(r))),
                          matmul(matmul(p, w), transpose(p))))
        lhs, rhs = system(ps, gs)
        rank, det = rank_det_mod(lhs)
        assert rank == 60
        actual = [[k*x] for row in a for x in row]
        actual += [[w[i][j]] for i, j in combinations_with_replacement(range(8), 2)]
        assert matmul(lhs, actual) == scale(k*k, rhs)
        print(f'finite h=1/{k}, sign(D)={sign:+d}: full rank, exact residual zero, scaled det mod 1009 = {det}')
        # Repeat in a nondiagonal Lorentzian frame.
        frame = [[1, 0, 0], [1, 1, 0], [0, -1, 1]]

        def congruence(g):
            return matmul(matmul(frame, g), transpose(frame))

        system2, rhs2 = system([matmul(frame, p) for p in ps], list(map(congruence, gs)),
                               congruence(ETA))
        actual2 = [[k*x] for row in matmul(frame, a) for x in row] + actual[24:]
        assert rank_det_mod(system2)[0] == 60
        assert matmul(system2, actual2) == scale(k*k, rhs2)
    print('PASS repeated finite tests in a nondiagonal Lorentzian frame')


def rank_one(d, m, fixed):
    # Unknowns Z (d x m), then upper triangle W. Data 2Zv + X(v^T Wv).
    vec = [[int(i == j) for j in range(m)] for i in range(m)]
    e0 = [1]+[0]*(d-1)
    xs = [e0 if fixed else [m+1, i+1]+[0]*(d-2) for i in range(m)]
    cases = [(xs[i], vec[i]) for i in range(m)]
    if fixed:
        cases += [(e0, [-t for t in v]) for v in vec]
    elif d == m == 2:
        cases.append((xs[1], vec[0]))
    for i, j in combinations(range(m), 2):
        v = [x+y for x, y in zip(vec[i], vec[j], strict=True)]
        if fixed:
            x = e0
        elif d >= 3:
            x = [2, 0, 1]+[0]*(d-3)
        elif i == 0 and j == m-1 and m > 2:
            x = xs[j]
        else:
            x = xs[i]
        cases.append((x, v))
    lhs = []
    for x, v in cases:
        assert x[0]**2 > sum(y*y for y in x[1:])
        for a in range(d):
            row = [2*(a == i)*v[j] for i in range(d) for j in range(m)]
            row += [x[a]*(1 + (i != j))*v[i]*v[j]
                    for i, j in combinations_with_replacement(range(m), 2)]
            lhs.append(row)
    s = m*(m+1)//2
    assert len(cases) == (s+m if fixed else max(s, m+(s+d-1)//d))
    assert rank_det_mod(lhs)[0] == d*m+s
    return len(cases)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    witness()
    finite()
    print('Timelike rank-one probes at full column rank')
    print(' d  m   fixed-axis   variable-axis')
    for dims in [(2, 2), (2, 3), (2, 8), (3, 2), (3, 8), (4, 4)]:
        print('%2d %2d %12d %15d' % (*dims, rank_one(*dims, True), rank_one(*dims, False)))
