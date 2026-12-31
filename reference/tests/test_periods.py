"""The periods of a reading (gravcam/periods.py)."""
import math

import numpy as np
import pytest

from gravcam import periods as pr


def _reading(seed=5):
    rng = np.random.default_rng(seed)
    s, t = rng.normal(size=(3, 3)), rng.normal(size=(3, 3))
    W = (s + s.T) + 1j * (t + t.T)
    return W - np.trace(W) / 3 * np.eye(3)


def test_the_periods_of_the_sky_are_those_of_the_eigenvalues_for_every_observer():
    W = _reading()
    basis = pr.periods(W)
    for V in (W, pr.boosted(W, (0.6, 0.0, 0.8), 0.8, (0.3, 0.5, -0.2))):
        for i, j in ((0, 1), (1, 2), (2, 3)):
            c = pr.in_lattice(pr.period_between(V, i, j), basis)
            assert c == pytest.approx(np.round(c), abs=1e-6) and np.any(np.round(c) != 0)


def test_one_mass_gives_keplers_period():
    M, r = 5.97e24, 6.4e6
    w = pr.G * M / r**3
    q = pr.sky_quartic(np.diag([w, w, -2 * w]).astype(complex))
    assert q == pytest.approx([0, 0, -12 * w, 0, 0], abs=1e-18)
    assert pr.short_period(M, r) * 2 * math.sqrt(3) == pytest.approx(pr.kepler_period(M, r), rel=1e-12)
    x = np.linspace(0, 1, 200001)[1:] * r
    fall = np.trapezoid(np.sqrt(np.concatenate([[0.0], x]) / (2 * pr.G * M)), np.concatenate([[0.0], x]))
    assert pr.time_left(M, r) == pytest.approx(fall, rel=1e-6)


def test_a_wave_has_no_period_and_a_split_pair_a_long_one():
    m = np.array([1, 1j, 0])
    assert np.allclose(np.linalg.matrix_power(np.outer(m, m), 2), 0)              # all three eigenvalues vanish
    for e in (1e-2, 1e-4, 1e-6):
        assert pr.tube_length(e) == pytest.approx(math.log(24 / e) / math.pi, rel=1e-5)


def test_kasners_tides():
    for u in (1.0, 1.7, 4.3):
        s = 1 + u + u * u
        assert pr.kasner_tides(u) == pytest.approx(u * (1 + u) / s**2 * np.array([-(1 + u), u, 1]), rel=1e-12)
