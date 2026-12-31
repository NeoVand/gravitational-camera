---
id: '10.4'
title: 'What gas and plasma do to a pixel: their pull, their touch and their glow'
question: 'Does the gas or plasma around a pixel set a floor on the tides it can read, and could the glow of the plasma between the stars drown out a star?'
part: '10'
requires: ['R1', '3.1', '3.2', '4.4', '4.6', '7.7', '8.6', 'R8', '10.3', 'R10b']
paper: [sec:pixel, sec:near-field, sec:thermal, eq:glow-bound, sec:first-image]
figures: []
live: [gas-noise]
depth: A
---

Picture a pixel of the gravitational camera built from two free masses of a gram, a centimetre apart, its **test
masses**. It reads the **tide** between them, the difference of gravity's pull across them per metre of their separation, in
$\mathrm{s^{-2}}$. The tide of a person a metre away, on the line between the masses, is
$9.34\times10^{-9}\unit{s^{-2}}$
([R1](/tutorial/newton/reading-section-ii/#the-summary-in-plain-words-holds-number-by-number)).

Air fills the space around the masses, and its molecules pull on them and strike them. In space the air is replaced by
**plasma**, a gas of free electrons and **ions**, atoms that have lost electrons and so carry an electric charge. Near
the Earth this plasma is the solar wind, which streams out from the Sun, and farther out it is the thin plasma between
the stars. A plasma also glows, because its colliding particles send out gravitational waves. Does the gas or plasma
around a pixel set a floor on the tides it can read, and could the glow of the plasma between the stars drown out a
star?

So far the camera's pixels have been assumed to read any tide, so such a floor would be a new limit. The physics below
is standard, and we apply it to the camera's pixel.[^own]

::: plain
Air is made of molecules scattered at random. At each moment a little more air lies on one side of a pixel than on
the other, so the pull of the air on the pixel jitters. Almost all of this jitter comes from the air close to the
pixel. In a room it is hundreds of billions of times smaller than the pull of a person a metre away.

The same molecules also strike the pixel's masses, and these blows matter far more. In air at ordinary pressure they
are larger than the person's pull. They fall below the limit that quantum mechanics sets on two masses of a gram only
in an extreme vacuum, about three hundred trillion times thinner than the air of a room.

A plasma sends out gravitational waves when its particles meet and deflect each other. Two particles must meet, so
each cubic metre glows in proportion to the square of the density. The thin plasma between the stars glows so faintly
that a star like the Sun would outshine it even if it filled the whole observable universe.
:::

## A gas pulls on a pixel, and the gas nearest the pixel sets the jitter

We want the random part of the tide that a still gas makes at a pixel, because it would hide any fainter source. We
assume **an ideal gas**, whose molecules sit at places independent of one another, so that the number in any small
volume follows the
[Poisson distribution](/tutorial/noise/probability/#rare-events-are-counted-with-the-poisson-distribution). We assume
that **no gas comes within the distance $\sym{gap-radius}{a}$ of the pixel's centre**, the point midway between the
masses where we read the tide. Here $a$, in metres, is the radius of the space that the instrument keeps free of
gas.[^point] We also assume **Newtonian tides**, because the gas is slow and near.

**One molecule.** Take the $z$ axis along the line between the masses, a distance $\sym{separation}{\xi}$ apart, in
metres. The tide's entry $\curv{\tE}_{zz}$ along $z$, in $\mathrm{s^{-2}}$, gives the masses the relative acceleration
$-\curv{\tE}_{zz}\xi$. A molecule of mass $\sym{molecule-mass}{\matter m_0}$, in kilograms, at the distance $r$ from
the pixel's centre and at the angle $\theta$ from the $z$ axis adds, by the tide of a point mass
([section 1.4](/tutorial/newton/tides/#beside-one-mass-the-ring-stretches-along-the-line-and-squeezes-across-it)),

$$f(r, \theta) = \frac{G\matter m_0}{r^3}\,(1 - 3\cos^2\theta) ,$$

and the pixel reads $\curv{\tE}_{zz} = \sum f$, the sum over all the molecules.

**The mean is zero.** Let $\sym{molecule-density}{\matter n}$ be the number of molecules per cubic metre. The mean of
the sum is $\matter n\int f\,\dd V$, with $\dd V = r^2\,\dd r\,\dd\Omega$ and $\dd\Omega$ the element of solid angle,
the area that a narrow cone of directions cuts from a sphere of unit radius. With $u = \cos\theta$, and the angle
around the $z$ axis integrated, $\dd\Omega$ becomes $2\pi\,\dd u$, so on every sphere around the pixel

$$\int(1 - 3\cos^2\theta)\,\dd\Omega = 2\pi\int_{-1}^{1}(1 - 3u^2)\,\dd u = 2\pi(2 - 2) = 0 .$$

This is the [shell theorem](/tutorial/newton/gauss-and-poisson/#outside-a-round-body-only-its-mass-counts): a uniform
shell raises no tide inside it.

**The variance.** The count of molecules in a small cell of volume $\dd V$ is a Poisson number, whose variance equals
its mean $\matter n\,\dd V$. The cells hold independent counts, so their
[variances add](/tutorial/noise/probability/#averaging-independent-readings-shrinks-the-noise-as-a-square-root), each
weighted by $f^2$:

$$\mathrm{Var}\,\curv{\tE}_{zz} = \matter n\int f^2\,\dd V .$$

This is **Campbell's theorem**: the variance of a sum over points scattered independently at random is their density
times the integral of the square of what each adds (section 3.2 used it for
[masses on a plane](/tutorial/noise/random-signals/#randomly-placed-masses-are-a-noise-too)).

**The integrals.** The angles give

$$\int(1 - 3\cos^2\theta)^2\,\dd\Omega = 2\pi\int_{-1}^{1}(1 - 6u^2 + 9u^4)\,\dd u = 2\pi\Bigl(2 - 4 +
\frac{18}{5}\Bigr) = \frac{16\pi}{5} ,$$

and the distances give $\int_a^\infty r^2\,\dd r/r^6 = 1/3a^3$. Multiplying by $(G\matter m_0)^2\matter n$ and taking
the square root gives the standard deviation $\sym{gas-jitter}{\sigma_{\tE}}$ of $\curv{\tE}_{zz}$:

$$\boxed{\sigma_{\tE} = G\matter m_0\sqrt{\frac{16\pi\matter n}{15\,a^3}}} .$$

At a given density it grows as $\sqrt{\matter m_0}$, because heavier molecules make fewer and
larger lumps.[^unit-jitter]

**Where it comes from.** Gas only out to a radius $R$ gives $1/a^3 - 1/R^3$ in place of $1/a^3$, so the gas beyond
$R$ holds the fraction $(a/R)^3$ of the variance. The gas beyond $10a$ holds a thousandth of it (Figure
[](#fig:gas-shells)). So the air within a few times $a$ of the pixel sets the jitter, and the length of air between a
source and the pixel hardly matters.

![Look first at the tint of the shells in (a): it fades outward although the gas is uniform, because the gas next to
the empty gap of radius $a$ holds most of the variance. Panel (b) adds the shells up: the gas within a radius $r$ holds
the share $1 - (a/r)^3$, which reaches 99.9 per cent at $r = 10a$. The tints and the curve are exact, and the test
masses and the gap are to scale for $a = 1$ cm; the molecules and the gas's outer edge at $4a$ are
schematic.](tut-gas-shells){#fig:gas-shells}

**Numbers.** Room air at 20 °C and one atmosphere has $\matter n = 2.50\times10^{25}\unit{m^{-3}}$ and a mean
molecular mass of 28.97 atomic mass units of $1.66\times10^{-27}$ kg each, so $\matter m_0 = 4.81\times10^{-26}$ kg.
Then $\sigma_{\tE} = 2.9\times10^{-20}\unit{s^{-2}}$ for $a = 1$ cm, $9.3\times10^{-22}\unit{s^{-2}}$ for 10 cm and
$2.9\times10^{-23}\unit{s^{-2}}$ for 1 m. The person's $9.34\times10^{-9}\unit{s^{-2}}$ is eleven to fourteen orders
of magnitude larger.[^mc] **Limits:** $\sigma_{\tE} \to 0$ as $a \to \infty$ or $\matter n \to 0$, and
$\sigma_{\tE} \propto \sqrt{\matter n}$, the square-root law of section 3.1.

## Most of the jitter is sound, and the rest is slow changes of temperature

We want to know how fast the jitter changes, because a reading averages it. The density at a place changes in two
ways. Sound, a wave of pressure at $c_s = 343\unit{m\,s^{-1}}$ in air, crosses the gap in $a/c_s$. A slow change of
temperature at constant pressure also changes the density, and it fades only as heat spreads, in about $a^2/D_T$. Here
$D_T$ is the **thermal diffusivity**, the rate at which heat spreads, $2.2\times10^{-5}\unit{m^2\,s^{-1}}$ for air.

Let $\gamma = c_p/c_v$, 1.4 for air, be the ratio of the heat that warms the gas by one kelvin at constant pressure to
the heat at constant volume (not a Lorentz factor). The slow part of the variance is $\gamma - 1$ times the part
carried by sound, the **Landau–Placzek ratio** (stated), so for air 29 per cent is slow and 71 per cent is sound.
**A check:** water near 4 °C does not expand when warmed, so there $\gamma = 1$ and the slow part vanishes.

::: gap
This section states the split without deriving it; it follows from the linearized equations of a fluid that conducts
heat. Light scattered by a gas shows the two parts as a central line and two side lines, in the ratio $\gamma - 1$.
:::

Sound crosses 1 cm of air in 29 µs, so its part of the jitter lies near $c_s/2\pi a = 5$ kHz. Heat spreads across
1 cm in 4.5 s and across 1 m in 13 hours. A reading of one second averages the sound away and keeps the slow part.
Either way $\sigma_{\tE}$ bounds the noise in any band, because the variance in a band is never more than the whole
[variance](/tutorial/noise/random-signals/#the-spectrum-says-how-the-noise-is-shared-among-frequencies).

## The air's jitter hides a person only kilometres away, and the instrument hides the person within metres

The person, of mass $\matter M = 70$ kg at the distance $r$, makes the tide $2G\matter M/r^3$ along the line. It
equals the air's jitter at the crossover distance

$$r_{\rm cross} = \Bigl(\frac{2G\matter M}{\sigma_{\tE}}\Bigr)^{1/3} :$$

6.8 km for a gap of 1 cm, 22 km for 10 cm and 68 km for 1 m. The air's gravity hides the person only beyond these
distances.[^newtonian]

The instrument's own noise hides the person much closer. A **gradiometer** reads the tide directly, and its noise is
quoted in eötvös (E), where 1 E is $10^{-9}\unit{s^{-2}}$. The superconducting gradiometer of
[R1](/tutorial/newton/reading-section-ii/#what-the-premise-asks-existing-instruments-nearly-supply) reads 0.02 E,
$2\times10^{-11}\unit{s^{-2}}$, in one second, with all its own noise included [@MoodyPaikCanavan2002], so it loses
the person beyond 7.8 m. Two free masses $\matter m = 1$ g a distance $\xi = 1$ cm apart, read for $\tau = 1$ s at the
**standard quantum limit**, the least noise with which quantum mechanics lets a position be followed, resolve
$9.2\times10^{-14}\unit{s^{-2}}$
([R8](/tutorial/quantum/reading-the-quantum-limits/#two-gram-masses-at-the-standard-quantum-limit-resolve-a-tide-144000-times-below-the-persons)).
They lose the person beyond 47 m.[^sql]

## The plasma of space pulls far less

In a plasma of hydrogen the protons carry the mass, so $\matter m_0 = m_p = 1.67\times10^{-27}$ kg and $\matter n$
counts protons. The solar wind at the Earth has about 5 protons per cubic centimetre, $\matter n =
5\times10^6\unit{m^{-3}}$. Its jitter is $\sigma_{\tE} = 4.6\times10^{-34}\unit{s^{-2}}$ for $a = 1$ m, $10^{25}$
times below the person's tide. Warm plasma between the stars, with 0.1 protons per cubic centimetre, gives
$6.5\times10^{-35}\unit{s^{-2}}$ for 1 m. The plasma between the galaxies, with $2\times10^{-7}$ per cubic
centimetre, gives $9\times10^{-38}\unit{s^{-2}}$.

The solar wind streams past at about $v_{\rm w} = 400\unit{km\,s^{-1}}$, so for 1 m its jitter lies near
$v_{\rm w}/2\pi a = 60$ kHz, and one second averages it down to about $1\times10^{-36}\unit{s^{-2}}$.[^wind]

## The gas that slows a test mass also kicks it

We want the random force of the molecules on the test masses themselves. Here the masses sit in the gas, which lies
within millimetres of each of them, so $a = 1$ cm is the representative gap for the gas's pull. Take spheres of gold
($19{,}300\unit{kg\,m^{-3}}$) of $\matter m = 1$ g and radius $R_{\rm b} = 2.31$ mm, 1 cm apart, at 293 K.

Section
[4.6](/tutorial/response/fluctuation-dissipation/#a-grain-in-water-is-kicked-at-random-and-slowed-by-friction-and-the-two-are-linked)
showed that a medium that slows a body also kicks it. If the drag force is $-\sym{drag-coefficient}{\beta}v$, with
$v$ the body's speed and $\beta$ the drag coefficient in $\mathrm{kg\,s^{-1}}$ (4.6's $\matter m\Gamma$), the random
force has the two-sided spectrum $\sym{force-spectrum}{S_F} = 2\beta\kB T$, in $\mathrm{N^2\,s}$. Here $\kB$ is
Boltzmann's constant and $T$ the temperature in kelvin. We assume that **the gas and the masses share the temperature
$T$** and that **the kicks are white**, equally strong at every frequency we read.

**Two masses.** The forces on the two masses are independent, so their difference $\Delta F$ has the spectrum $2S_F$.
A tide gives the masses the relative acceleration $-\curv{\tE}\xi$, so the kicks mimic the tide $\curv{\tE} = -\Delta
F/\matter m\xi$. Its spectrum at zero frequency is $S(0) = 2S_F/\matter m^2\xi^2$, and

$$\boxed{\sqrt{S(0)} = \frac{2\sqrt{\beta\kB T}}{\matter m\,\xi}} .$$

White noise averaged over a time $\tau$ has the variance $S(0)/\tau$
([section 3.2](/tutorial/noise/random-signals/#the-variance-of-white-noise-falls-as-one-over-the-observing-time)), so
the box is the noise in the tide after one second.[^sides]

**Two drag laws.** The drag depends on the **mean free path** $\sym{mean-free-path}{\ell}$, the distance a molecule
travels between collisions. The kinetic theory of gases gives (stated)

$$\ell = \frac{\kB T}{\sqrt2\,\pi d_{\rm m}^2\,\matter p} ,$$

with $d_{\rm m} = 3.7\times10^{-10}$ m the diameter of a molecule of air and $\matter p$ the pressure in pascals. A
pascal is a newton per square metre, and one atmosphere is $1.01\times10^5$ Pa. The free path is 66 nm at one
atmosphere and 6.7 m at $10^{-3}$ Pa. When $\ell \ll R_{\rm b}$, the gas flows around the sphere as a fluid and
[Stokes's law](/tutorial/response/fluctuation-dissipation/#a-grain-in-water-is-kicked-at-random-and-slowed-by-friction-and-the-two-are-linked)
holds, $\beta = 6\pi\matter\eta R_{\rm b}$, with the viscosity of air $\matter\eta = 1.81\times10^{-5}\unit{Pa\,s}$
(section [4.4](/tutorial/response/viscosity/#viscosity-is-a-stress-that-answers-how-fast-a-shape-changes)). This drag
does not depend on the pressure.[^visc] When $\ell \gg R_{\rm b}$, each molecule strikes the sphere on its own, and
**Epstein's law** holds (stated):

$$\beta = \frac{4\pi}{3}R_{\rm b}^2\,\matter p\,\sqrt{\frac{8\matter m_0}{\pi\kB T}}\Bigl(1 + \frac\pi8\Bigr) ,$$

for molecules that leave the surface in random directions at the gas's temperature, from a sphere that conducts heat
as gold does [@Epstein1924]. This drag grows with the pressure, because more molecules strike.

**Numbers.** At one atmosphere Stokes's law gives $\beta = 7.9\times10^{-7}\unit{kg\,s^{-1}}$, and the box gives
$1.1\times10^{-8}\unit{s^{-2}}$, more than the person's whole tide.[^basset] With Epstein's law the box gives
$1.7\times10^{-10}$ at $10^{-3}$ Pa, $5.3\times10^{-12}$ at $10^{-6}$ Pa, $1.7\times10^{-13}$ at $10^{-9}$ Pa and
$5.3\times10^{-15}\unit{s^{-2}}$ at $10^{-12}$ Pa (Figure [](#fig:gas-pressure)). The kicks equal the person's tide
where $\ell$ is near $R_{\rm b}$ and neither law is exact: about 3 Pa by Epstein's law alone, nearer 8 Pa with
Millikan's measured interpolation.[^millikan] They equal the gradiometer's $2\times10^{-11}$ at $1.4\times10^{-5}$ Pa
and the quantum limit of the same masses at $3\times10^{-10}$ Pa.

At one atmosphere the kicks exceed the gas's gravitational jitter for a 1 cm gap, $2.9\times10^{-20}\unit{s^{-2}}$,
by $4\times10^{11}$. This is the smallest margin, because Stokes's drag does not grow with the pressure. At lower
pressures both grow as $\sqrt{\matter p}$, so the ratio stays near $6\times10^{13}$.

![Look first at the line of the kicks on the two 1 g masses: it is flat above about 100 Pa, where Stokes's law holds,
and falls as the square root of the pressure below a few pascals. It crosses the person a metre away near 8 Pa,
the gradiometer near $10^{-5}$ Pa and the quantum limit near $3\times10^{-10}$ Pa. At one atmosphere it lies slightly
above the person's line, because the two tides nearly coincide there. The line far below is the gas's own
gravitational jitter for a 1 cm gap. Every quantity is a tide in $\mathrm{s^{-2}}$ read for one second; the dotted
stretch between the two drag laws is approximate.](tut-gas-pressure){#fig:gas-pressure}

The surroundings do set a floor on a pixel, by contact and not by gravity.[^housing] That is why gradiometers work in
vacuum, usually cold, and why in space the test masses float shielded inside the spacecraft. Bare 1 g masses in the
solar wind would read about $5\times10^{-13}\unit{s^{-2}}$ in one second, six times their quantum limit.[^shot]

::: try {#gas-noise}
The figure is a ladder of bars on a logarithmic scale of tides, in $\mathrm{s^{-2}}$ read for one second: the person's
tide, the gas's gravitational jitter $\sigma_{\tE}$, the kicks on the two 1 g masses, the gradiometer and the quantum
limit. Sliders set the pressure, the gap $a$ and the person's distance. Between the two drag laws the figure uses a
simpler interpolation than Millikan's and marks the kicks as approximate.

Predict first: at which pressure do the kicks fall below the tide of the person a metre away? Then find the pressure
at which the kicks equal the quantum limit. Last, move the person out and watch which bar the person's tide falls
below first: the gradiometer's, or the gas's gravitational jitter.
:::

## A plasma glows by its collisions

A particle moving freely in a straight line cannot glow. The quadrupole formula of
[section 7.7](/tutorial/geometry/quadrupole-formula/#the-power-is-set-by-the-third-derivative-of-the-quadrupole)
needs the third time derivative of the **second moment** of the masses, $\matter I_{ij}$, in $\mathrm{kg\,m^2}$:
the sum over the particles of each one's mass times the product of two components of its position. A free particle
keeps its velocity $\vect v$, so its share $\ddot{\matter I}_{ij} = 2mv_iv_j$ is constant. A plasma glows only when
its particles deflect one another, which is **gravitational bremsstrahlung** [@Weinberg1965; @Steane2024].
[Section 10.3](/tutorial/glow/why-matter-barely-glows/#the-suns-core-glows-by-the-collisions-of-its-electrons-at-about-108-w)
estimated it for the Sun's core. We redo it in four steps with Born's quantum result, so that it serves any plasma.

**One collision.** We assume that **the electron is slow**, $v \ll c$, and that **the ion, far heavier, stays still**.
An electron of mass $m_e$ and speed $v$, turned through the angle $\chi$, changes its $\ddot{\matter I}_{ij}$ by
$\Delta\ddot{\matter I}_{ij} = 2m_e(v'_iv'_j - v_iv_j)$, with $\vect v'$ its velocity after. The turn keeps the speed,
so the jump has no trace, and

$$\Delta\ddot{\matter I}_{ij}\Delta\ddot{\matter I}_{ij} = 4m_e^2\bigl[2v^4 - 2(\vect v\cdot\vect v')^2\bigr] =
8m_e^2v^4\sin^2\chi .$$

The third derivative is a short pulse whose time integral is $\Delta\ddot{\matter I}_{ij}$, so below the inverse
duration of the collision its Fourier transform is $\Delta\ddot{\matter I}_{ij}$ itself. Section 7.7's energy
$(G/5c^5)\int\dddot{\matter I}_{ij}\dddot{\matter I}_{ij}\,\dd t$, with Parseval's theorem as section 10.3 uses it, then gives
the energy sent per unit of angular frequency $\omega$:

$$\frac{\dd E_{\rm gw}}{\dd\omega} = \frac{8Gm_e^2v^4\sin^2\chi}{5\pi c^5} .$$

**Many collisions.** Each cubic metre holds $\matter n_e$ electrons and $\matter n_i$ ions of charge $Ze$, with $e$
the charge of a proton and $Z$ a whole number. An ion meets $\matter n_ev$ electrons per square metre each second.
Rutherford's **cross-section**, the effective area that the ion presents for each angle of turn, sets how often it
happens. The ion's electric pull turns an electron sharply when it passes within about
$b_0 = Ze^2/4\pi\varepsilon_0m_ev^2$, with $\varepsilon_0$ the electric constant. Weighting $\sin^2\chi$ by the
cross-section gives $8\pi b_0^2g$ (section 10.3 does the integral). The factor $g$ is a **Coulomb logarithm**, which counts the
turns from sharp ones near $b_0$ to slight ones far away. We multiply the rate of meetings, this weighted sum and the
spectrum, and use $b_0^2m_e^2v^4 = (Ze^2/4\pi\varepsilon_0)^2$, to find the power per unit volume and per unit of
angular frequency:

$$\frac{\dd P}{\dd\omega\,\dd V} = \frac{64G}{5c^5}\Bigl(\frac{Ze^2}{4\pi\varepsilon_0}\Bigr)^2\matter n_e\matter
n_i\,v\,g .$$

**Born's factor for gravitons.** A **graviton**, the quantum of a gravitational wave, carries the energy
$\hbar\omega$. It cannot carry more than the electron's kinetic energy $E = \tfrac12m_ev^2$, so $\hbar\omega \le E$,
and near that end $g$ must come from quantum mechanics. Born's approximation treats the ion's electric pull as a
small disturbance of the electron's wave, which holds for fast electrons, when $Z\alpha c/v \ll 1$ with
$\alpha = 1/137$ the fine-structure constant. For gravitons it gives, stated here without proof [@Steane2024],

$$g = \frac53x + \frac12(1 + x^2)\ln\frac{1 + x}{1 - x} , \qquad x = \sqrt{1 - \frac{\hbar\omega}{E}} ,$$

with $x$ the ratio of the electron's momentum after the collision to its momentum before.[^born] **A check:** for
$\hbar\omega \ll E$, $x \approx 1 - \hbar\omega/2E$, so $(1 + x)/(1 - x) \approx 4E/\hbar\omega$ and $g \approx
\ln(4E/\hbar\omega) + \tfrac53$. This is the logarithm of 10.3's classical estimate, with $\tfrac53$ in place of its
$-\tfrac12$. At $\hbar\omega = E$, $x = 0$ and $g = 0$. Over the whole band $\int_0^{E/\hbar}g\,\dd\omega =
(25/9)E/\hbar$, so the mean of $g$ is $25/9 = 2.78$.[^average]

**All the electrons.** Integrating over frequency turns $vg$ into $v\cdot(25/9)E/\hbar = (25/18)m_ev^3/\hbar$. Over
the Maxwell distribution of speeds, $\langle v^3\rangle = (4/\sqrt\pi)(2\kB T/m_e)^{3/2}$ (10.3), so

$$\boxed{\frac PV = \frac{160G}{9\hbar c^5}\Bigl(\frac{e^2}{4\pi\varepsilon_0}\Bigr)^2\matter n_e\sum Z^2\matter
n_i\,m_e\langle v^3\rangle} ,$$

in $\mathrm{W\,m^{-3}}$, with the sum over the kinds of ion.[^units] With $X$ the share of hydrogen by mass,
collisions of electrons with one another add $(1 + X)/2\sqrt2$ of this (10.3), about 70 per cent in pure hydrogen. The
glow grows as the square of the density because two particles must meet, and as $T^{3/2}$ because faster electrons meet
ions more often and reach higher frequencies.

**A check on the Sun.** At the Sun's centre, with 10.3's density and temperature, the box gives
$4.2\times10^{-17}\unit{W\,m^{-3}}$ with the electrons' own collisions, as section 10.3 finds. Section 10.3 showed that the whole Sun
glows as if this central value filled a sphere of 0.12 solar radii, $2.2\times10^{24}\unit{m^3}$, which gives
$9\times10^7$ W. Eddington's model of the Sun, with $X = 0.7$ throughout, is cooler and half as dense at its centre,
and gives $5\times10^7$ W.[^eddington] Steane found $76 \pm 20$ MW [@Steane2024] and García-Cely and Ringwald
$1.3\times10^8$ W [@GarciaCelyRingwald2025]; we take $10^8$ W.

**The plasmas of space**, in pure hydrogen with the electrons' own collisions included, glow:[^classical]

- the solar wind at the Earth (5 cm⁻³, $1.5\times10^5$ K), $2.1\times10^{-70}\unit{W\,m^{-3}}$;
- a nebula of gas ionized by young stars (100 cm⁻³, $10^4$ K), $1.4\times10^{-69}\unit{W\,m^{-3}}$;
- warm plasma between the stars (0.1 cm⁻³, 8000 K), $1.0\times10^{-75}\unit{W\,m^{-3}}$;
- hot plasma between the stars ($3\times10^{-3}$ cm⁻³, $10^6$ K), $1.3\times10^{-75}\unit{W\,m^{-3}}$;
- plasma between the galaxies ($2\times10^{-7}$ cm⁻³, $10^6$ K), $6\times10^{-84}\unit{W\,m^{-3}}$.

Per cubic metre these are between $3\times10^{52}$ and $7\times10^{66}$ times fainter than the Sun's centre.

## A star outshines all the plasma in front of it

A Sun-like star at the distance $d$ sends the camera $P_\star/4\pi d^2$ watts per square metre, where $P_\star =
10^8$ W is its power in gravitational waves. A plasma glowing $P/V$ watts per cubic metre fills the space out to $d$.
Its shell of radius $r$ and thickness $\dd r$ sends $(P/V)\,4\pi r^2\,\dd r$, of which the share $1/4\pi r^2$ crosses
each square metre at the camera. So the whole plasma delivers $(P/V)\,d$ per square metre, from all directions. One
element of the camera's picture views a patch of sky of solid angle $\Delta\Omega$ around the star and receives only
the share $\Delta\Omega/4\pi$ of that, so a finer picture favours the star. The star and the plasma are equal at

$$d_{\rm sky} = \Bigl(\frac{P_\star}{4\pi P/V}\Bigr)^{1/3}\ \text{(whole sky)}, \qquad d_{\rm patch} =
\Bigl(\frac{P_\star}{\Delta\Omega\,P/V}\Bigr)^{1/3}\ \text{(one patch)} .$$

Even if the warm plasma between the stars filled all space, $d_{\rm sky}$ would be $6.4\times10^{10}$ parsecs, and
$d_{\rm patch}$ would be $2.2\times10^{12}$ parsecs for a patch one degree across.[^pc] Both lie beyond the edge of the
observable universe, about $1.4\times10^{10}$ parsecs away. The plasma never catches up because a star's glow comes
from its dense core, which glows $4\times10^{58}$ times more per cubic metre than the warm plasma.

## Plasma waves add almost nothing to the glow

A plasma also carries waves. When the electrons of a slab are displaced together, the ions' charge pulls them back,
and they swing at the **plasma frequency** $\sym{plasma-frequency}{\omega_p} = \sqrt{\matter n_ee^2/\varepsilon_0m_e}$.
These swings travel as **Langmuir waves**, and $\omega_p/2\pi$ is 20 kHz in the solar wind and 2.8 kHz in the warm
plasma between the stars. The **Debye length** $\sym{debye-length}{\lambda_D} = \sqrt{\varepsilon_0\kB T/\matter
n_ee^2}$ is the distance an electron at its thermal speed travels in $1/\omega_p$. A wave of wavenumber
$k = 2\pi/\lambda$, with $\lambda$ its wavelength, is damped within a few swings once $k\lambda_D$ exceeds about one
(stated). So we keep the waves with $k < 1/\lambda_D$, whose angular frequency $\omega_p\sqrt{1 + 3k^2\lambda_D^2}$
(stated) lies between $\omega_p$ and $2\omega_p$.

**How much they hold.** We count the waves as the **modes** of a box, the independent standing waves that fit in it.
Those with $k < 1/\lambda_D$ number $1/6\pi^2\lambda_D^3$ per cubic metre, and each holds $\kB T$ in equilibrium, so
together they hold $\mathcal U_{\rm L} = \kB T/6\pi^2\lambda_D^3$ per cubic metre.

**A bound on their glow.** Section 10.3 calls the **weight** of a motion inside matter the part of the stiffness that
the motion lets relax, in pascals: the stiffness against a sudden shear minus that against a slow one. A pascal is
also a joule per cubic metre, and we assume that **the weight the waves add is no more than the energy they hold**.
This is so for a [gas](/tutorial/glow/kirchhoff/#the-same-law-follows-from-the-random-stress-inside-warm-matter), whose
weight is its pressure $\matter n\kB T$ against the energy $\tfrac32\matter n\kB T$, and for the
[pairs of phonons](/tutorial/glow/why-matter-barely-glows/#even-a-perfect-crystal-glows-through-pairs-of-phonons) in
a crystal, with $2\matter n\kB T$ against $3\matter n\kB T$. The waves glow singly near $\omega_p$, or in pairs
running in opposite directions between $2\omega_p$ and $4\omega_p$, so their glow lies below $4\omega_p$. A weight
$\Delta\matter\mu$ placed at one angular frequency $\omega_0$ glows $8G\hbar\Delta\matter\mu\,\omega_0^3\bar n/c^5$,
by the integral behind the bound on every glow (section 10.3). Here
$\bar n = 1/(e^{\hbar\omega_0/\kB T} - 1)$ is the mean number of quanta in a wave of that frequency. At kilohertz
$\bar n \approx \kB T/\hbar\omega_0$, so the glow of a fixed weight grows as $\omega_0^2$, and placing all of
$\mathcal U_{\rm L}$ at $4\omega_p$ bounds the waves' glow:

$$\frac PV \le \frac{8G\,\mathcal U_{\rm L}\kB T\,(4\omega_p)^2}{c^5} .$$

This is $2\times10^{-81}\unit{W\,m^{-3}}$ for the solar wind, $3\times10^{-86}$ for the warm plasma and
$5\times10^{-89}$ for the hot, at most $3\times10^{-11}$ of their glow by collisions.

## For the glow, the floor is quantum

The glow meets a floor of a different kind, set by the detector's own quantum noise rather than by its surroundings.
[R10b](/tutorial/glow/reading-section-ix/#recording-adds-half-a-quantum-so-a-thermal-camera-must-count) found that the
thermal glow holds about $10^{-30}$ gravitons in each mode of the field. Any device that records a mode's field adds
at least half a quantum of noise to it [@Caves1982], so a record buries the glow under noise $10^{30}$ times larger. A
counter adds no such noise, but it must absorb the gravitons it counts, and a cubic metre of matter crossed by one
graviton a second waits $2.1\times10^{29}$ years for its first count
([R10b](/tutorial/glow/reading-section-ix/#no-detector-made-of-matter-could-catch-these-gravitons)). An observatory such
as LIGO escapes both limits, because the wave it records holds an enormous number of quanta in each mode. The near
field escapes them too, because a static field is not radiation and its tide is read without gravitons.

**The idea to keep: the gas around a pixel matters by its touch, not its pull, because in room air its molecules'
kicks exceed a person's tide while their gravity is hundreds of billions of times weaker. A plasma glows as the square
of its density, so the thin plasma between the stars cannot outshine a star; the glow's own floor is the detector's
quantum noise.**

::: problems
### Practice

Find $\sigma_{\tE}$ for helium, $\matter m_0 = 4.00$ atomic mass units, at the pressure and temperature of room air,
with a gap of 1 cm. By what factor would it differ from the air's value if the helium had the air's density instead?

::: solution
At the same pressure and temperature $\matter n$ is the same, so $\sigma_{\tE} \propto \matter m_0$:
$2.94\times10^{-20}\times4.00/28.97 = 4.1\times10^{-21}\unit{s^{-2}}$. At the same density $\sigma_{\tE} \propto
\sqrt{\matter m_0}$, a factor $\sqrt{4.00/28.97} = 0.37$.
:::

Find the noise from the kicks on two 10 g spheres of gold 10 cm apart at $10^{-6}$ Pa.

::: solution
The radius is 4.98 mm. Epstein's $\beta \propto R_{\rm b}^2$, so the box goes as $R_{\rm b}/\matter m\xi \propto
\matter m^{-2/3}/\xi$, and $5.3\times10^{-12}\times10^{-2/3}/10 = 1.1\times10^{-13}\unit{s^{-2}}$ in one second.
:::

**[10.4]** What is $\sigma_{\tE}$ for room air with a gap of 10 cm?

::: solution
$9.3\times10^{-22}\unit{s^{-2}}$, $10^{-3/2}$ of the 1 cm value.
:::

**[10.4]** Why does the air near the pixel, not the air near the source, set the jitter?

::: solution
The gas beyond a radius $R$ holds the fraction $(a/R)^3$ of the variance, so the air more than a few times $a$ away
adds almost nothing.
:::

**[10.4]** At about what pressure do the kicks on the two 1 g masses equal the tide of the person a metre away?

::: solution
About 3 Pa by Epstein's law alone, nearer 8 Pa with Millikan's measured interpolation. The free path there is near the
size of the spheres, so neither law is exact.
:::

**[10.4]** Why does a plasma's glow per volume grow as the square of its density?

::: solution
It glows only when two particles meet, and the rate of meetings per cubic metre is the product of the two densities.
:::

### Stretch

A free 1 g sphere of gold starts at rest. How far do the kicks of the gas move it in one second at one atmosphere and
at $10^{-6}$ Pa? Why is the diffusion of section 4.6 not the answer?

::: solution
Diffusion needs times much longer than $\matter m/\beta$, which is 1270 s at one atmosphere and $6\times10^9$ s at
$10^{-6}$ Pa. Over one second the mass moves along $z$ by $\Delta z = (1/\matter m)\int_0^t(t - t')F(t')\,\dd t'$,
so, with the white kicks of section 3.2, $\langle\Delta z^2\rangle = S_Ft^3/3\matter m^2 = 2\beta\kB Tt^3/3\matter
m^2$. Its root is $4.6\times10^{-11}$ m at one atmosphere and $2.2\times10^{-14}$ m at $10^{-6}$ Pa. For two masses,
as a tide $2\sqrt2\,\Delta z/\xi t^2$, this is $1.3\times10^{-8}$ and $6.1\times10^{-12}\unit{s^{-2}}$, within
$2/\sqrt3$ of the box.
:::

### The camera

Read the gradiometer's $0.02\unit{E\,Hz^{-1/2}}$ as 0.02 E for one second. Check that this reads the person at a signal-to-noise ratio of
about 500, and find the ratio that two otherwise perfect 1 g spheres of gold 1 cm apart would reach in air at one
atmosphere and at $10^{-6}$ Pa.

::: solution
The person's $9.34\times10^{-9}\unit{s^{-2}}$ is 9.34 E, and 9.34 E/0.02 E = 467. With the kicks alone,
$9.34\times10^{-9}/1.1\times10^{-8} = 0.8$ at one atmosphere, so the person is lost, and
$9.34\times10^{-9}/5.3\times10^{-12} = 1800$ at $10^{-6}$ Pa, better than the gradiometer.
:::
:::

::: paper
- Section II's [*What the premise asks*](/paper/#par:what-the-premise-asks): the instruments and the two grams, which
  the paper takes as ideal pixels.
- Section IV's [*Limits on sensitivity*](/paper/#par:limits-on-sensitivity): where the premise of arbitrary
  sensitivity meets the rest of physics; the gas around a pixel is one more such meeting.
- Section VI's bound on every glow, [](/paper/#eq:glow-bound): its integral bounds the glow of the plasma's waves.
- Section IX's [*The graviton budget*](/paper/#par:the-graviton-budget): the Sun's $10^8$ W, which the section on
  collisions checks.
- Section IX's [*Counting or recording*](/paper/#par:counting-or-recording): the half quantum that buries a recorded
  glow.
:::

::: deeper
- J. Harms, "Terrestrial gravity fluctuations", *Living Reviews in Relativity* 22 (2019) 6: the Newtonian noise of the
  air and the ground.
- A. M. Steane, "Gravitational bremsstrahlung in plasmas and clusters", *Physical Review D* 109 (2024) 063032: the
  glow of collisions in both the classical and the quantum regime, with Born's factor for gravitons.
- A. Cavalleri and others, *Physical Review Letters* 103 (2009) 140601: the noise of the gas around a test mass in a
  housing.
- L. D. Landau and E. M. Lifshitz, *Fluid Mechanics* (Pergamon, 1987), the chapter on hydrodynamic fluctuations: the
  slow mode and sound behind the Landau–Placzek ratio.
:::

[^own]: *The gravitational camera* (Mohsenvand 2026) compares its pixels with the instruments of today in Section II's
    [*What the premise asks*](/paper/#par:what-the-premise-asks) and does not treat the medium around them.

[^point]: Reading the tide at one point is exact when the masses are much closer together than $a$, and it gives the
    right size when they are about $a$ apart.

[^unit-jitter]: The unit of $G\matter m_0$ is $\mathrm{m^3\,s^{-2}}$ and that of $\sqrt{\matter n/a^3}$ is
    $\mathrm{m^{-3}}$, so $\sigma_{\tE}$ is in $\mathrm{s^{-2}}$.

[^mc]: A short simulation of random molecules in a shell between $a$ and $4a$ agrees with the formula to about two
    per cent.

[^sql]: One mass read at the limit for the time $\tau$ has the spread $\sym{sql-width}{\sigma_{\rm SQL}} =
    \sqrt{\hbar\tau/\matter m}$, so the distance between the two has the spread $\sqrt2\,\sigma_{\rm SQL}$. A tide
    $\curv{\tE}$ changes that distance by $\tfrac12\curv{\tE}\xi\tau^2$ in the time $\tau$, which equals
    $\sqrt2\,\sigma_{\rm SQL}$ when $\curv{\tE} = 2\sqrt2\,\sigma_{\rm SQL}/\xi\tau^2$. Section
    [8.6](/tutorial/quantum/quantum-limit/#two-gram-masses-read-for-a-second-resolve-a-tide-a-hundred-thousand-times-smaller-than-the-persons)
    quotes the value for one mass, $6.5\times10^{-14}\unit{s^{-2}}$. The limit falls as $1/\xi$, so a longer
    distance between the masses helps in proportion, while the air's jitter at a point does not depend on $\xi$.

[^wind]: The wind brings a fresh set of protons across the gap in $\tau_c = a/v_{\rm w} = 2.5$ µs for 1 m, more than
    ten times sooner than their thermal motion would. We treat the jitter as the
    [sluggish noise](/tutorial/noise/random-signals/#the-variance-of-white-noise-falls-as-one-over-the-observing-time)
    of section 3.2 with the correlation time $\tau_c$. Averaged over a time $\tau \gg \tau_c$, it has the standard
    deviation $\sigma_{\tE}\sqrt{2\tau_c/\tau}$.

[^newtonian]: Real air is not in equilibrium. Wind, weather and waves of pressure change its density far more than
    thermal fluctuations do, and they make the **Newtonian noise**, the changing pull of moving air and ground on a
    detector ([8.6](/tutorial/quantum/quantum-limit/#each-kind-of-detector-reads-its-own-part-of-the-tide);
    [@Harms2019]). The equilibrium number is a floor under that noise, not an estimate of it.

[^sides]: The unit of $\beta\kB T$ is $\mathrm{kg^2\,m^2\,s^{-3}}$, so the box is in $\mathrm{s^{-3/2}} =
    \mathrm{s^{-2}\,Hz^{-1/2}}$. A data sheet quotes the one-sided $\sqrt{S_1}$, $\sqrt2$ times these numbers
    (section 3.2).

[^visc]: At half the pressure half as many molecules carry momentum across the gas, but each carries it twice as far
    between collisions (stated).

[^basset]: At one atmosphere the kicks are not quite white. At 1 Hz the air that the sphere drags along forms a layer
    2.2 mm thick, about the sphere's radius, so the drag grows with the frequency (Basset's correction). The white
    assumption then holds to about 30 per cent, and one second gives about $1.45\times10^{-8}\unit{s^{-2}}$. No
    conclusion changes.

[^millikan]: Millikan's measured interpolation between the two laws puts the crossing near 8 Pa. It divides Stokes's
    drag by Cunningham's correction for slip, with Davies's constants for Millikan's oil drops, and the figure draws
    it dotted.

[^housing]: The kicks grow when the housing is tight, because molecules bounce between the mass and the wall and
    strike again. For the test masses of the space mission LISA, cubes of 46 mm with a few millimetres to their
    housing, the power of the kicks rises about fifteen times [@Cavalleri2009].

[^shot]: Protons of the solar wind, 5 per cubic centimetre at $400\unit{km\,s^{-1}}$, strike a sphere of radius
    2.31 mm $3.4\times10^7$ times a second, each with the momentum $m_pv_{\rm w}$. Blows arriving at random at the
    rate $\nu$ have the two-sided spectrum $S_F = \nu(m_pv_{\rm w})^2$. Two such masses on a line along the flow read
    $\sqrt{2S_F}/\matter m\xi = 5\times10^{-13}\unit{s^{-2}}$ in one second if the protons stick or leave at the
    mass's temperature. Protons that bounce off the sphere as light bounces off a mirror raise this by 15 per cent,
    and the number depends on the angle between the line and the flow.

[^born]: Barker and others found it in 1969, and Steane's equation 23 gives it in this form. In the Sun's core
    $\alpha c/v$ is about 0.08. For light, Born's factor is the logarithm alone. For gravitons the ion's force on the
    electron adds a term of its own, as large as the jump of the motion when the momentum changes least, and it
    brings the rest.

[^average]: With $\hbar\omega = E(1 - x^2)$, $\dd\omega = -(2E/\hbar)x\,\dd x$, so $\int_0^{E/\hbar}g\,\dd\omega =
    (2E/\hbar)\int_0^1xg\,\dd x$. The first term gives $\tfrac59$. The second, integrated by parts with $(x^2 +
    3)(x^2 - 1)/4$ as the integral of $x + x^3$, gives $\tfrac14\int_0^1(x^2 + 3)\,\dd x = \tfrac56$. The sum is
    $\tfrac{25}{18}$.

[^units]: $G/\hbar c^5$ is in $\mathrm{s^3\,kg^{-1}\,m^{-2}\,J^{-1}\,s^{-1}}$, $(e^2/4\pi\varepsilon_0)^2$ in
    $\mathrm{J^2\,m^2}$, the two densities in $\mathrm{m^{-6}}$ and $m_e\langle v^3\rangle$ in
    $\mathrm{kg\,m^3\,s^{-3}}$; the product is $\mathrm{J\,m^{-3}\,s^{-1}}$.

[^eddington]: Eddington's model is a polytrope of index 3. It is built in section
    [12.1](/tutorial/sky/stars/#eddingtons-model-ties-the-pressure-to-the-density). Its centre has $\matter\rho_c =
    7.6\times10^4\unit{kg\,m^{-3}}$ and $T_c = 1.2\times10^7$ K, for a mean mass of 0.61 to 0.62 proton masses per
    particle, and the box is added over the whole model.

[^classical]: Below about $10^5$ K, $\alpha c/v$ exceeds one: $b_0$ exceeds the electron's reduced wavelength
    $\hbar/m_ev$, and the classical treatment replaces Born's. The mean of $g$ then changes by a factor of order one
    [@Steane2024], which changes none of the conclusions below.

[^pc]: A parsec is $3.09\times10^{16}$ m, about three light years. A patch one degree across has $\Delta\Omega =
    (\pi/180)^2 = 3.0\times10^{-4}$ steradians, the unit of solid angle.
