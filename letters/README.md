# Programs behind two Letters

This folder holds the programs that produced the numerical results of two Letters by Mostafa 'Neo' Mohsenvand,
with the outputs they printed:

- **"Absorption of impulsive gravitational fronts by matter and by black holes"** (the null-front Letter);
- **"Newton's shell theorem hides the interior of a body only at first order"** (the shell-theorem Letter).

Both draw on the paper in `paper/` and on the reference implementation in `reference/`.

The null-front Letter has since grown into a full paper of the same title. It rests on the same programs, and
one of them, marked below, was added for it.

## Running them

Install the reference implementation and its dependencies from the root of the repository, then run any
program from the root:

```bash
python -m pip install -e reference
python -m pip install mpmath matplotlib
python letters/code/f4_ray_absorber.py
```

Each program states in its first lines what it checks and how to run it, and prints its result. The programs in
`code/stability/` are run from that folder. The output of
the run used in the Letters is beside it, in a file whose name starts with the same letters and ends in
`_output.txt`. Units are G = c = 1 unless a program says otherwise. The figure scripts need a TeX installation
and write their PDFs beside themselves.

Some programs take minutes to hours on ten cores. The files ending in `.npz` are grids of transmission
probabilities that the slower programs save, so that the tables can be printed again without recomputing them.

## The null-front Letter

| Result in the Letter | Program |
|---|---|
| The energy formula on a vibrating string under tension | `r14_null_front_causality.py` |
| Table I, the channel sum on an elastic sphere | `r15_null_front_channels.py` (with `r13_relativistic_sum.py`, `r11_earth_modes.py`) |
| The unweighted integral of the cross-section | `f3_unweighted_sum.py` |
| Table II, the Schwarzschild hole | `r22_hole_refined.py` (with `r21_transmission_refined.py`) |
| Table III, absorbing and reflecting surfaces, and the sphere of fixed impedance in flat space | `f1_absorbing_surface.py`, `f1b_reflecting_surface.py`, `f1c_flat_impedance.py`; second computations in `r25_eco_compactness.py`, `r27_flat_impedance_and_eikonal.py`; the sign convention of the reflecting surface in `f1d_surface_convention.py` |
| The reflecting surfaces carried to k = 6 (full paper only, Table 7) | `f1e_reflecting_high_k.py` |
| The absorber of ray optics, Eq. (C1) | `f4_ray_absorber.py` |
| Table IV, the Kerr hole struck along its axis | `f2_kerr_axis_front.py`, `f2_report.py` |
| The fast passer, Eqs. (15) to (21) and Fig. 2 | `r23_crossover_refined.py` |
| Appendix D and Table V, the direct calculation | `f5_flyby_direct.py` (the calculation), `f5_scan.py` (the coefficient of GM/bc²), `f5_curve.py`, `f5_strong.py`, `f5_strong2.py`, `f5_points.py` (against Eq. (17)) |
| Figures | `make_letter_b_figures.py` |

## The shell-theorem Letter

| Result in the Letter | Program |
|---|---|
| Eqs. (1) and (2), the two bodies, the steel ball | `reference/gravcam/passing.py`; `a1_letter_a_checks.py` |
| Eqs. (3), (7) and (8), the thermal form, Fig. 2 | `l1_quantum_stone.py`; `a1_letter_a_checks.py` |
| Two impulses a short time apart | `a1_letter_a_checks.py` |
| The whole state from mean energies | `r3_stone_tomography.py`, `r2_tomography.py` |
| Appendix A, the algebra of boundary charges | `l3_algebra.py`, `r1_dirac_closure.py`; the brackets on a relativistic particle in `a1_letter_a_checks.py` |
| Appendix C and Table I, stability | `stability/core.py`, `stability/counts.py`, `stability/exact.py` (output `stability/counts.out`), with `pivots.py`, `delta.py`, `rates.py` |
| Figures | `make_letter_a_fig1.py`, `make_letter_a_figures.py` |

## The paper on null energies and the stress tensor

**"How much of a stress tensor its null energies determine"** asks what the energies absorbed from impulsive
fronts, taken over all fronts, fix of a conserved stress tensor. These programs are the numerical checks of its
Appendix C. Each prints what it tests; the outputs are beside them (`c1_output.txt` to `c5_output.txt`). They
were written while the work was a Letter, and some of their comments still use its words: "read" for
"determine", "hidden" for "undetermined", "Letter B" for the paper on the absorption of fronts.

| Result in the paper | Program |
|---|---|
| The rank of the data at a wave vector, with and without conservation; two bodies that differ by an improvement term on 300 random rays | `c1_light_ray_kernel.py` |
| The improvement term on the Schwarzschild and Kerr backgrounds: conservation, the Killing current, rays that escape and rays that enter, the flux through the horizon | `c2_horizon.py` |
| A static spherical body: the two potentials, the volume inside a sphere of given area, the form factor D | `c3_static_body_volume.py` |
| The stressed shell, the black hole in its cavity, the mass formula, a shell of scalar charge | `c4_cavity_horizon.py` |
| The moments of the null energy from the shocks of massless particles; the finite conformal rescaling | `c5_shock_moments_exact_rescaling.py` |
| Figures | `make_paper_c_fig2.py` (figure 2), `make_paper_c_figures.py` (figures 1 and 3) |

