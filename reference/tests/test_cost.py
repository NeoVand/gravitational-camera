"""What a reading costs (gravcam/cost.py): the law for any camera, one look at three bodies, and the ceilings."""
import math

import numpy as np
import pytest

from gravcam import capacity, cost, hair, readings
from gravcam.constants import G
from gravcam.constants import c as C
from gravcam.constants import hbar as HBAR


def test_the_energy_left_by_any_camera():
    for seed in (11, 12, 13):
        e = cost.snapshot_energy(seed=seed)
        assert e["linear"] + e["impulse"] + e["reading"] == pytest.approx(e["direct"], rel=1e-10)
        assert e["reading"] > 0 and e["record_share"] <= 1 + 1e-9        # no record holds more than the camera does


def test_the_least_for_a_given_error_is_a_gaussian_pointer():
    slope, product = cost.pointer_energy(0.7)
    assert product == pytest.approx(1.0, rel=1e-6) and slope == pytest.approx(1 / (4 * 0.7**2), rel=1e-6)
    assert cost.pointer_energy(0.7, "sech")[1] > 1.05


def test_one_look_tells_three_bodies_apart():
    for a in (0.3, 1.0):
        for y in (1.2, 1.5, 3.0):
            assert cost.look([(1.0, a)], y) == pytest.approx(cost.look_by_quadrature(a, y), rel=1e-10)
    ball = readings.uniform_layer(1.0, 0.0, 1.0, n=40)
    assert [round(cost.look(b, 1.5), 3) for b in ([(1.0, 0.0)], ball, [(1.0, 1.0)])] == [0.198, 0.395, 0.640]


def test_a_front_leaves_the_same_form_at_any_speed():
    """The mean of the exact gain over a front of random Gaussian strength is <eps^2> / 8 int |grad H|^2 N."""
    rng = np.random.default_rng(3)
    m, p, x = rng.uniform(0, 1, 40), 2 * rng.normal(size=(40, 3)), rng.normal(size=(40, 2))
    w = x[:, 0] + 1j * x[:, 1]
    f = 0.3 * w + 0.1j * w**2                                                       # H = Re of its integral
    grad = np.stack([f.real, -f.imag], axis=1)
    t, wt = np.polynomial.hermite_e.hermegauss(12)
    mean = sum(k * readings.shock_energy_gain(m, p[:, :2], p[:, 2], 0.7 * s * grad).sum() for s, k in zip(t, wt)) / wt.sum()
    q = np.sqrt(m**2 + (p**2).sum(1)) - p[:, 2]
    assert mean == pytest.approx(0.7**2 / 8 * (q * (grad**2).sum(1)).sum(), rel=1e-10)


def test_the_array():
    """The information a flat array holds about a point's place, by its integral over wave numbers."""
    k, w = np.polynomial.legendre.leggauss(400)
    k, w = 30 * (k + 1), 30 * w
    trace = np.sum(w * k**5 * np.exp(-2 * k)) * 2 * (2 * math.pi) ** 2 / (2 * math.pi)   # (G m)^2 / (N_0 z^6)
    assert trace == pytest.approx(15 * math.pi / 2, rel=1e-10)
    snr, m, z = 1e6, 70.0, 1.0
    N0 = (2 * G * m / (z**2 * snr)) ** 2
    assert HBAR**2 / (8 * m) * trace * (G * m) ** 2 / (N0 * z**6) == pytest.approx(cost.array_energy(snr, m, z), rel=1e-9)
    assert cost.array_snr(cost.array_energy(snr, m, z), m, z) == pytest.approx(snr, rel=1e-12)


def test_the_numbers_of_the_text():
    m, z = 70.0, 1.0
    for energy, snr, blur in ((m * C**2, 2.3e44, 2.35), (m * 3500.0, 4.6e37, 2.75)):
        s = cost.array_snr(energy, m, z)
        assert s == pytest.approx(snr, rel=0.01)
        assert math.degrees(4.43 / capacity.cutoff(s)) == pytest.approx(blur, abs=0.006)
    top = cost.array_snr(m * C**2, m, z)
    assert capacity.near_field(top) == pytest.approx(4.8e4, rel=0.02)
    assert hair.hair_bits(top, 3.0) == pytest.approx(4.32e5, rel=0.01)


def test_the_ray_and_bekensteins_number():
    E, b, dl = 3.0e17, 2.0, 1e-40
    delay = 4 * G * E / C**4
    snr = delay / dl
    assert math.sqrt(8) * E * b / (HBAR * C) * math.sqrt(cost.ray_share(b, dl)) == pytest.approx(snr, rel=1e-12)
    assert snr == pytest.approx(math.sqrt(2) / math.pi * cost.bekenstein(E, b) * math.sqrt(cost.ray_share(b, dl)), rel=1e-12)


def test_the_finest_skin():
    for mca in (1e6, 1e9, 1e12):
        assert cost.finest_cells(mca) ** 3 == pytest.approx(2 * mca, rel=0.02 if mca < 1e7 else 0.002)
    # as compact as a hole, 2 M c r_s / hbar = r_s^2 / l_P^2
    M = 1.989e30
    rs = hair.schwarzschild_radius(M)
    assert 2 * M * C * rs / HBAR == pytest.approx(rs**2 / (G * HBAR / C**3), rel=1e-12)
    # one harmonic of a shell: its moment for a displacement s, and the energy of reading it
    l, a, s = 5, 1.3, 0.01
    W = l * (2 * l + 1) / (4 * math.pi) * a ** (2 * l - 2)                       # int rho |grad h|^2 of unit mass, mean over m
    dq = l * a ** (l - 1) * s / math.sqrt(4 * math.pi)
    assert W / dq**2 == pytest.approx((2 * l + 1) / l / s**2, rel=1e-12)


def test_a_potential_that_has_a_value():
    for u in (0.0, 0.3, 0.6):
        assert cost.exterior_information_gradient(u, 400) == pytest.approx(cost.exterior_information_gradient(u), rel=1e-12)
    t, w = np.polynomial.legendre.leggauss(80)
    for a in (0.1, 0.5, 0.9):
        u = a * (t + 1) / 2
        ball = sum(a / 2 * w * 3 * u**2 / a**3 * np.array([cost.exterior_information_gradient(v) for v in u]))
        assert cost.classical_heating(a) == pytest.approx(ball, rel=1e-10) and cost.classical_heating(a, True) > ball
