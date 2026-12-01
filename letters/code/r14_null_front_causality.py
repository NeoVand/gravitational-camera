"""Round seven. A null front on a medium that interacts and rings: a test of the paper's Eq. (shock-even).

A line of matter along z, of density mu per length, under tension mu v^2, with transverse displacement y(z, t):
y_tt = v^2 y_zz - W^2 y. A front moving along z at speed c gives the element at z the impulse P(z) at the time
z / c. In the modes phi_k the energy left is (1/2) Sum_k |Integral phi_k P e^{i w_k z / c} dz|^2 / mu: each mode is
weighed with a phase at its own frequency, so this is not a completeness sum.
Expectation. It is NOT the naive sum of kinetic energies (1/2) Integral P^2 / mu (my first argument, which was
wrong: neighbours are kicked a time dz/c apart and the strain between them acts at the front itself). A steady
front gives y_t = P / (mu (1 - v^2/c^2)) behind it, so the energy is the naive one over 1 - v^2/c^2. The paper's
formula says the same: the impulse a gravitational front gives is proportional to T_kk = mu (c^2 - v^2), tension
included, and the energy to T_kk, so energy = impulse^2 / (2 mu (1 - v^2/c^2)). For v > c the line violates the
null energy condition and there is no steady front.
Run: .venv/bin/python letters/code/r14_null_front_causality.py
"""
import numpy as np

L, W, C = 1.0, 40.0, 1.0
z = (np.arange(40000) + 0.5) * L / 40000
dz = z[1] - z[0]
P = np.exp(-((z - 0.5) / 0.12) ** 2) * (1 + 0.6 * np.sin(23 * z))          # a smooth impulse, well inside the line
naive = 0.5 * np.sum(P * P) * dz
k = np.arange(1, 3001)
for v in (0.2, 0.6, 0.95, 1.05, 1.5, 3.0):
    w = np.sqrt((v * k * np.pi / L) ** 2 + W**2)
    tot = 0.0
    for kk, wk in zip(k, w):
        amp = np.sum(np.sqrt(2 / L) * np.sin(kk * np.pi * z / L) * P * np.exp(1j * wk * z / C)) * dz
        tot += 0.5 * abs(amp) ** 2
    pred = f"{1 / (1 - v * v):.8f}" if v < 1 else "none (null energy negative)"
    print(f"v/c = {v:4.2f}: energy left / naive = {tot / naive:.8f};  1 / (1 - v^2/c^2) = {pred}")
