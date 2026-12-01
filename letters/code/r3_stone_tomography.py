"""Round two, leap 7, on the stone itself (the grid model of l1_quantum_stone.py: one particle in a plane, in a
potential with no symmetry).

An unknown state lives in the span of the lowest d energy levels. The observer outside applies tides,
exp(i eps Q_g / hbar) with g harmonic (exact: diagonal on the grid), may wait between them (exact in the energy
basis), and reads only the mean energy at the end. Is the state determined?
  with waiting   : the matrices P U^dagger H U P should span all d^2 Hermitian matrices on the subspace;
  at one instant : tides only, no waiting; they commute, and with the five profiles used here they reach at
                   most 21 operators (the energy, five currents, fifteen moments of the density): enough for a
                   state known to lie in four levels, not for one in eight.
A random mixed state is then recovered from the mean energies alone.
Run: .venv/bin/python letters/code/r3_stone_tomography.py
"""
import numpy as np

from l1_quantum_stone import HARMONIC, M, dense_h

rng = np.random.default_rng(5)
HBAR = 1.0


def real_vec(m):
    iu = np.triu_indices(m.shape[0], 1)
    return np.concatenate([m.diagonal().real, m[iu].real * np.sqrt(2), m[iu].imag * np.sqrt(2)])


if __name__ == "__main__":
    H, X, Y = dense_h(40, 5.0, HBAR)
    E, U = np.linalg.eigh(H)
    profiles = [M * HARMONIC[k][0](X, Y) for k in HARMONIC] + [M * X, M * Y]

    def word(wait, letters=5):
        psi = basis.copy()
        for _ in range(letters):
            g = profiles[rng.integers(len(profiles))]
            psi = np.exp(1j * rng.normal() * 0.06 * g / HBAR)[:, None] * psi   # small enough to stay within the grid's band
            if wait:
                t = abs(rng.normal()) * 2.0
                psi = U @ (np.exp(-1j * E * t / HBAR)[:, None] * (U.T @ psi))
        return psi.conj().T @ (H @ psi)                       # P U^dagger H U P, a d x d matrix

    for DIM, wait, label in ((4, True, "4 levels, tides at several times"), (4, False, "4 levels, tides at one instant  "),
                             (8, True, "8 levels, tides at several times"), (8, False, "8 levels, tides at one instant  ")):
        basis = U[:, :DIM].astype(complex)
        Ms = np.array([real_vec(word(wait)) for _ in range(300)])
        s = np.linalg.svd(Ms, compute_uv=False)
        rank = int(np.sum(s > 1e-9 * s[0]))
        tail = s[21] / s[0] if len(s) > 21 else 0.0
        r = rng.normal(size=(DIM, DIM)) + 1j * rng.normal(size=(DIM, DIM))
        rho = r @ r.conj().T
        rho /= np.trace(rho).real
        energies = Ms @ real_vec(rho.T)                       # Tr(rho M) = sum_ij rho_ji M_ij
        found, *_ = np.linalg.lstsq(Ms, energies, rcond=None)
        err = np.linalg.norm(found - real_vec(rho.T))
        print(f"{label}: rank {rank} of {DIM * DIM}; a random mixed state from 300 mean energies, error {err:.1e}; 22nd singular value / 1st = {tail:.1e}")
