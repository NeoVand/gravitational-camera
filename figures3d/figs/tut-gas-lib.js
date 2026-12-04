// Shared numbers for the two diagrams of the tutorial's section 10.4 (tutorial/glow/gas-and-plasma.md):
// tut-gas-shells and tut-gas-pressure. Not a figure itself. G and the role check are section 7.4's
// (figs/tut-linear-lib.js: `palette(check)` reads app.css; matter's colour is section 2.5's), k_B section 4.1's
// (figs/tut-osc-lib.js), the atomic mass unit section 10.3's (figs/tut-glow-lib.js), and the three tides of the
// comparison section 8.6's (figs/tut-sql-lib.js: the person a metre away, the gradiometer's 0.02 E in one second and the
// quantum limit of the two grams read together), all imported, not copied. The gas is matter, so both diagrams draw
// what the gas does in matter's colour and everything else neutral (ink and the page's greys); no orange or blue, since
// nothing here is a stretch or a squeeze.
//
// The numbers are those of design/outreach/checks/gas_noise.py and impacts_glow.py (the same constants: room air at
// 293.15 K and 101 325 Pa, 28.97 u, d = 3.7 x 10^-10 m, eta = 1.81 x 10^-5 Pa s, gold at 19 300 kg m^-3), and
// `numbers(check)` asserts every one that a figure draws or labels, with the chapter card's others on the way, and
// `chapterSays(check, name)` that the chapter's text (tutorial/glow/gas-and-plasma.md) prints each of them:
//  - the jitter: sigma = G m_0 sqrt(16 pi n / 15 a^3) (Campbell's theorem; the angular integral 16 pi / 5 and the
//    radial 1 / 3a^3 checked by quadrature); room air n = 2.50 x 10^25 m^-3, m_0 = 4.81 x 10^-26 kg; sigma =
//    2.9 x 10^-20, 9.3 x 10^-22 and 2.9 x 10^-23 s^-2 for a = 1 cm, 10 cm and 1 m; sigma grows as sqrt p at a fixed
//    temperature;
//  - the shares: gas within r carries 1 - (a/r)^3 of the variance, 87.5% within 2a and 99.9% within 10a; the shells one
//    gap-width thick, [a, 2a], [2a, 3a], [3a, 4a], carry 87.5%, 8.80% and 2.14%, and all the gas beyond 4a 1.56%;
//  - the kicks on two 1 g gold spheres (radius 2.31 mm) 1 cm apart, in the chapter's two-sided convention (sections 3.2
//    and 4.6: S_F = 2 beta k_B T, so sqrt S(0) = 2 sqrt(beta k_B T) / m xi, the noise in the tide after one second; the
//    check script impacts_glow.py prints the one-sided sqrt 2 sqrt(4 k_B T beta) / m xi, sqrt 2 more, as a data sheet
//    would): Stokes's beta = 6 pi eta R_b = 7.9 x 10^-7 kg s^-1 gives 1.1 x 10^-8 s^-2 Hz^-1/2 at 1 atm, Epstein's
//    beta = (4 pi / 3) R_b^2 p sqrt(8 m_0 / pi k_B T)(1 + pi / 8) gives 1.7 x 10^-10, 5.3 x 10^-12, 1.7 x 10^-13 and
//    5.3 x 10^-15 at 10^-3, 10^-6, 10^-9 and 10^-12 Pa; the mean free path k_B T / sqrt 2 pi d^2 p, 66 nm at 1 atm and
//    6.7 m at 10^-3 Pa; Epstein's line meets the person's 9.3 x 10^-9 at 3 Pa, the gradiometer's 2 x 10^-11 at
//    1.4 x 10^-5 Pa and the quantum limit's 9.2 x 10^-14 at 3 x 10^-10 Pa; between the two laws, drawn dotted, Millikan's
//    measured interpolation (Cunningham's slip correction with Davies's constants 1.257, 0.400, 1.10), which meets the
//    person near 8 Pa, as the chapter's note says; the kicks exceed the gas's own jitter (1 cm gap) by 4 x 10^11 at 1 atm,
//    the least, and by 5.7 x 10^13 wherever Epstein's law holds ("near 6 x 10^13").
import { G, MATTER, palette } from './tut-linear-lib.js';
import { KB } from './tut-osc-lib.js';
import { AMU } from './tut-glow-lib.js';
import { personTide, pixelTide, GRADIOMETER } from './tut-sql-lib.js';

export { G, KB, MATTER, palette };

// ---- room air ----------------------------------------------------------------------------------------------------
export const T = 293.15;                         // K, 20 degrees C
export const ATM = 101325;                       // Pa
export const M_AIR = 28.97 * AMU;                // kg, the mean molecule of air
export const D_AIR = 3.7e-10;                    // m, its diameter for the mean free path
export const ETA_AIR = 1.81e-5;                  // Pa s
export const nOf = (p) => p / (KB * T);          // m^-3

// ---- the jitter (section 1 of the chapter) ------------------------------------------------------------------------
/** The rms of one diagonal component of the tide from an ideal gas of number density n and molecular mass m0 filling
 * a < r < R round the pixel, s^-2 (Campbell's theorem; R = Infinity for all the gas outside the gap). */
export const sigma = (n, m0, a, R = Infinity) => G * m0 * Math.sqrt(n * ((16 * Math.PI) / 15) * (1 / a ** 3 - (Number.isFinite(R) ? 1 / R ** 3 : 0)));
/** Room air's jitter at the pressure p (Pa) for a gap of radius a (m). */
export const jitter = (p, a) => sigma(nOf(p), M_AIR, a);
/** The share of the variance from the gas within r of the pixel, for a gap of radius a. */
export const within = (r, a = 1) => 1 - (a / r) ** 3;
/** The share of the shell [r1, r2]. */
export const shell = (r1, r2, a = 1) => within(r2, a) - within(r1, a);

// ---- the kicks (section 5) -----------------------------------------------------------------------------------------
export const MASS = 1e-3;                        // kg, each test mass
export const RHO_GOLD = 19300;                   // kg m^-3
export const RADIUS = ((3 * MASS) / (4 * Math.PI * RHO_GOLD)) ** (1 / 3);   // m, 2.31 mm
export const L = 0.01;                           // m, the masses' distance
/** The tide noise of two independent masses m a distance xi apart, each kicked with the two-sided force spectrum
 * S_F = 2 beta k_B T (sections 3.2 and 4.6): 2 sqrt(beta k_B T) / m xi, s^-2 Hz^-1/2, the noise after one second. */
export const tideNoise = (beta) => (2 * Math.sqrt(beta * KB * T)) / (MASS * L);
export const BETA_STOKES = 6 * Math.PI * ETA_AIR * RADIUS;
export const betaEpstein = (p) => ((4 * Math.PI) / 3) * RADIUS ** 2 * p * Math.sqrt((8 * M_AIR) / (Math.PI * KB * T)) * (1 + Math.PI / 8);
export const STOKES = tideNoise(BETA_STOKES);
export const epstein = (p) => tideNoise(betaEpstein(p));
export const meanFreePath = (p) => (KB * T) / (Math.SQRT2 * Math.PI * D_AIR ** 2 * p);
/** Where each law is drawn solid: Epstein's up to 1 Pa (the mean free path 2.9 radii), Stokes's from 100 Pa (0.03
 * radii); between them the dotted interpolation. */
export const EPSTEIN_TO = 1, STOKES_FROM = 100;  // Pa
/** Millikan's measured interpolation between the two laws: Stokes's drag divided by Cunningham's slip correction
 * 1 + Kn (A1 + A2 e^{-A3/Kn}), Kn = l / R_b, with Davies's constants (1945) for Millikan's data. Approximate. */
export const CUNNINGHAM = [1.257, 0.4, 1.1];
export const betaMillikan = (p) => { const kn = meanFreePath(p) / RADIUS, [a1, a2, a3] = CUNNINGHAM; return BETA_STOKES / (1 + kn * (a1 + a2 * Math.exp(-a3 / kn))); };
export const millikan = (p) => tideNoise(betaMillikan(p));
/** log10 of the kicks' tide noise at log10 p: Epstein's, Millikan's between, Stokes's. */
export const kicksLog = (lp) => Math.log10(lp <= Math.log10(EPSTEIN_TO) ? epstein(10 ** lp) : lp >= Math.log10(STOKES_FROM) ? STOKES : millikan(10 ** lp));

// ---- the three tides of the comparison (section 8.6's) ---------------------------------------------------------------
export const PERSON = personTide();              // 70 kg at 1 m, 2GM/r^3
export const GRAD = GRADIOMETER;                 // 0.02 E for one second
export const QUANTUM = pixelTide(true);          // the two grams read together for one second
/** The pressure at which Epstein's kicks equal the tide v. */
export const pressureFor = (v) => (v / epstein(1)) ** 2;

/** Two significant figures, as the chapter prints them: '2.9e-20'. */
export const fig2 = (v) => v.toExponential(1);

/** The chapter's text (fetched, outside its comments) says each number that the diagram `name` prints, with the
 * figure line that places it. */
export async function chapterSays(check, name) {
	const md = await (await fetch('/tutorial/glow/gas-and-plasma.md')).text();
	const flat = md.replace(/<!--[\s\S]*?-->/g, ' ').replace(/\s+/g, ' ');
	const has = (s) => check(flat.includes(s), `the chapter does not say ${s}`);
	const says = {
		'tut-gas-shells': ['tut-gas-shells){#fig:gas-shells}', '$1 - (a/r)^3$', '99.9 per cent at $r = 10a$'],
		'tut-gas-pressure': ['tut-gas-pressure){#fig:gas-pressure}', '$9.34\\times10^{-9}\\unit{s^{-2}}$', '$2\\times10^{-11}\\unit{s^{-2}}$',
			'$9.2\\times10^{-14}\\unit{s^{-2}}$', '$1.1\\times10^{-8}\\unit{s^{-2}}$', '$5.3\\times10^{-12}$ at $10^{-6}$ Pa',
			'quantum limit of the same masses at $3\\times10^{-10}$ Pa', '$2.9\\times10^{-20}\\unit{s^{-2}}$', 'Millikan\'s measured interpolation between the two laws puts the crossing near 8 Pa',
			'the dotted stretch between the two drag laws is approximate']
	}[name];
	for (const s of says) has(s);
}

/** Every number the two diagrams draw or label, asserted; returns them. */
export function numbers(check) {
	const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.abs(b);
	// ---- Campbell's theorem: the angular and radial integrals by quadrature
	{
		const N = 200000;
		let ang = 0;
		for (let i = 0; i < N; i++) { const mu = -1 + (2 * (i + 0.5)) / N; ang += (1 - 3 * mu * mu) ** 2 * (2 / N); }
		ang *= 2 * Math.PI;
		check(near(ang, (16 * Math.PI) / 5, 1e-8), `the angular integral ${ang}`);
		// int_a^R r^-4 dr in the variable u = 1/r^3 (exact for a midpoint rule in u): (1/3)(1/a^3 - 1/R^3)
		const a = 1, R = 7;
		let rad = 0;
		for (let i = 0; i < N; i++) { const r0 = a * (R / a) ** (i / N), r1 = a * (R / a) ** ((i + 1) / N), rm = Math.sqrt(r0 * r1); rad += (r1 - r0) / rm ** 4; }
		check(near(rad, (1 - 1 / R ** 3) / 3, 1e-6), `the radial integral ${rad}`);
		check(near(sigma(5, 2, 1, R) ** 2 / sigma(5, 2, 1) ** 2, within(R), 1e-12), 'the share is not the variance within R over the whole');
	}
	// ---- room air and its jitter
	const n = nOf(ATM);
	check(n.toExponential(2) === '2.50e+25' && M_AIR.toExponential(2) === '4.81e-26', `room air: n = ${n}, m_0 = ${M_AIR}`);
	const sig = { cm: jitter(ATM, 0.01), dm: jitter(ATM, 0.1), m: jitter(ATM, 1) };
	check(fig2(sig.cm) === '2.9e-20' && fig2(sig.dm) === '9.3e-22' && fig2(sig.m) === '2.9e-23', `sigma ${sig.cm}, ${sig.dm}, ${sig.m}`);
	// the script's three figures
	check(sig.cm.toExponential(2) === '2.94e-20' && sig.dm.toExponential(2) === '9.30e-22', `sigma to three figures ${sig.cm}, ${sig.dm}`);
	for (const p of [1e-12, 1e-3, 37]) check(near(jitter(p, 0.01), sig.cm * Math.sqrt(p / ATM), 1e-12), `the jitter is not sqrt p at ${p} Pa`);
	// ---- the shares
	const shares = { two: within(2), ten: within(10), shells: [shell(1, 2), shell(2, 3), shell(3, 4)], beyond: 1 - within(4) };
	check((100 * shares.two).toFixed(1) === '87.5' && (100 * shares.ten).toFixed(1) === '99.9', `the shares ${shares.two}, ${shares.ten}`);
	check(shares.shells.map((s) => (100 * s).toFixed(2)).join() === '87.50,8.80,2.14' && (100 * shares.beyond).toFixed(2) === '1.56', `the shells ${shares.shells}, ${shares.beyond}`);
	check(near(1 - within(10), 1e-3, 1e-12) && Math.sqrt(1e-3).toFixed(3) === '0.032', 'beyond 10a: a thousandth of the variance, 3 per cent of sigma');
	// ---- the kicks
	check((RADIUS * 1e3).toFixed(2) === '2.31' && fig2(BETA_STOKES) === '7.9e-7', `the radius ${RADIUS}, Stokes's beta ${BETA_STOKES}`);
	const kicks = { stokes: STOKES, e3: epstein(1e-3), e6: epstein(1e-6), e9: epstein(1e-9), e12: epstein(1e-12) };
	check(fig2(kicks.stokes) === '1.1e-8' && fig2(kicks.e3) === '1.7e-10' && fig2(kicks.e6) === '5.3e-12' && fig2(kicks.e9) === '1.7e-13' && fig2(kicks.e12) === '5.3e-15',
		`the kicks ${Object.values(kicks)}`);
	// the check script's one-sided numbers are sqrt 2 more: 1.6 x 10^-8 and 7.5 x 10^-12
	check(fig2(Math.SQRT2 * kicks.stokes) === '1.6e-8' && fig2(Math.SQRT2 * kicks.e6) === '7.5e-12', 'the one-sided numbers of impacts_glow.py');
	check((meanFreePath(ATM) * 1e9).toFixed(0) === '66' && meanFreePath(1e-3).toFixed(1) === '6.7', `the mean free paths ${meanFreePath(ATM)}, ${meanFreePath(1e-3)}`);
	check(meanFreePath(EPSTEIN_TO) > 2.5 * RADIUS && meanFreePath(STOKES_FROM) < 0.04 * RADIUS, 'the two laws are not drawn where they hold');
	// ---- the three tides
	check(fig2(PERSON) === '9.3e-9' && PERSON.toExponential(2) === '9.34e-9', `the person ${PERSON}`);
	check(near(GRAD, 2e-11, 1e-12) && fig2(GRAD) === '2.0e-11', `the gradiometer ${GRAD}`);
	check(fig2(QUANTUM) === '9.2e-14', `the quantum limit ${QUANTUM}`);
	// ---- the crossings, on Epstein's line (the chapter's 3 Pa, 1.4 x 10^-5 Pa and 3 x 10^-10 Pa)
	const cross = { person: pressureFor(PERSON), quantum: pressureFor(QUANTUM), grad: pressureFor(GRAD) };
	check(cross.person.toExponential(0) === '3e+0' && fig2(cross.grad) === '1.4e-5' && cross.quantum.toExponential(0) === '3e-10', `the crossings ${cross.person}, ${cross.grad}, ${cross.quantum}`);
	check(near(epstein(cross.quantum), QUANTUM, 1e-12), 'the quantum crossing is not on Epstein\'s line');
	// ---- Millikan's interpolation: rising with p, within 8% of Epstein's at 1 Pa and 2% of Stokes's at 100 Pa, both
	// laws its limits, and the person's tide reached near 8 Pa
	{
		let last = 0;
		for (let lp = -12; lp <= 5; lp += 0.01) { const v = millikan(10 ** lp); check(v > last, `Millikan's kicks do not rise at 10^${lp} Pa`); last = v; }
		check(near(millikan(1e-9), epstein(1e-9), 0.04) && near(millikan(ATM), STOKES, 1e-4), 'Millikan\'s limits are not the two laws');
		check(near(millikan(EPSTEIN_TO), epstein(EPSTEIN_TO), 0.085) && near(millikan(STOKES_FROM), STOKES, 0.02), `the dotted part's ends ${millikan(EPSTEIN_TO) / epstein(EPSTEIN_TO)}, ${millikan(STOKES_FROM) / STOKES}`);
		let lo = 0, hi = 2;
		for (let i = 0; i < 100; i++) { const mid = (lo + hi) / 2; if (millikan(10 ** mid) < PERSON) lo = mid; else hi = mid; }
		cross.millikan = 10 ** lo;
		check(Math.round(cross.millikan) === 8 && cross.millikan > EPSTEIN_TO && cross.millikan < STOKES_FROM, `Millikan's kicks meet the person at ${cross.millikan} Pa`);
		check(epstein(EPSTEIN_TO) < PERSON && STOKES > PERSON, 'the kicks do not pass the person between the two laws');
	}
	// ---- the kicks over the gas's own gravity (1 cm gap)
	const ratio = { epstein: epstein(1e-6) / jitter(1e-6, 0.01), atm: STOKES / sig.cm };
	check(ratio.atm.toExponential(0) === '4e+11' && fig2(ratio.epstein) === '5.7e+13' && near(epstein(1e-9) / jitter(1e-9, 0.01), ratio.epstein, 1e-12) && Math.round(ratio.epstein / 1e13) === 6, `the ratios ${ratio.epstein}, ${ratio.atm}`);
	// the least ratio is at 1 atm: more than 10^11 at every pressure
	for (let lp = -12; lp <= Math.log10(ATM); lp += 0.05) check(10 ** kicksLog(lp) / jitter(10 ** lp, 0.01) >= ratio.atm * (1 - 1e-9), `the kicks come within ${ratio.atm} of the jitter at 10^${lp} Pa`);
	check(ratio.atm > 1e11, 'the kicks are not 10^11 times the jitter at 1 atm');
	return { n, sig, shares, kicks, cross, ratio };
}
