/**
 * Chapter 10.4's gas round a pixel, in SI throughout and in the chapter's letters. The pixel is two free gold spheres
 * of mass m = 1 g and radius R_b, a distance ξ = 1 cm apart, in air at 293.15 K and the pressure p; no gas lies within
 * the gap a round it. On one scale of powers of ten, each a tide in s⁻² read for one second:
 *
 *   the person's tide, M = 70 kg at the distance r            2GM/r³,
 *   the gas's gravitational jitter                            σ_ℰ = Gm₀√(16πn/15a³),  n = p/k_BT (Campbell's theorem),
 *   the kicks on the two grams                                √S(0) = 2√(βk_BT)/(mξ),
 *   the gradiometer, 0.02 E for one second                    2 × 10⁻¹¹,
 *   the quantum limit of the two grams, one second            2√2 σ_SQL/(ξτ²), σ_SQL = √(ħτ/m), τ = 1 s: 9.2 × 10⁻¹⁴.
 *
 * The kicks use the tutorial's two-sided spectra (sections 3.2 and 4.6): each mass feels the force spectrum
 * S_F = 2βk_BT, the two are independent, so the tide's spectrum is 2S_F/m²ξ², and √S(0), in s⁻² Hz⁻¹ᐟ², is the noise
 * in the tide after one second of averaging. A data sheet's one-sided number is √2 times it.
 *
 * The drag β depends on the mean free path ℓ = k_BT/(√2πd²p) against R_b. Where ℓ ≪ R_b the gas is a fluid and
 * Stokes's law holds, β = 6πηR_b; where ℓ ≫ R_b the molecules strike one by one and Epstein's law holds,
 * β = (4π/3)R_b²p√(8m₀/πk_BT)(1 + π/8). Between them the figure takes 1/β = 1/β_Stokes + 1/β_Epstein, which tends to
 * each law at its own end and is marked as approximate where ℓ lies between R_b/100 and 10R_b; outside that band it is
 * within 3 per cent of the law named. (Its ratio β_Stokes/β_Epstein is 1.60 ℓ/R_b at every pressure, so it is a slip
 * correction 1 + 1.60 ℓ/R_b, the form of Cunningham's; with it the kicks equal the person a metre away near 10 Pa,
 * where the chapter quotes 3 Pa by Epstein's law alone and near 8 Pa by Millikan's measured interpolation.) The
 * reference numbers are the chapter's, and design/outreach/checks/gas_noise.py's and impacts_glow.py's, the kicks of
 * the latter divided by √2 for the two-sided convention.
 */
import { G, HBAR, K_B } from '../../engine/physics/constants';
import { superscript, texNumber } from '../../ui/format';
import { stepped, type Range } from './near-to-far';

export { stepped, type Range };

// --- the gas, the spheres and the person ------------------------------------------------------------------------------

/** Room temperature, K. */
export const T = 293.15;
/** One atmosphere, Pa. */
export const ATM = 101325;
/** The atomic mass unit, kg. */
export const AMU = 1.6605390666e-27;

/** Air: the mean mass m₀ of a molecule, kg; its viscosity η, Pa s; the diameter d of a molecule, m. */
export const AIR = { m0: 28.97 * AMU, eta: 1.81e-5, d: 3.7e-10 };

/** The test masses: two gold spheres of m = 1 g, ξ = 1 cm apart; gold's density, kg m⁻³. */
export const MASSES = { m: 1e-3, xi: 0.01, density: 19300 };

/** The spheres' radius R_b, from m = (4π/3)R_b³ρ: 2.31 mm. */
export const RADIUS = Math.cbrt((3 * MASSES.m) / (4 * Math.PI * MASSES.density));

/** The person: M = 70 kg. */
export const PERSON = { M: 70 };

/** R1's superconducting gradiometer for one second, 0.02 E, s⁻². */
export const GRADIOMETER = 2e-11;

/**
 * The standard quantum limit of two free masses m a distance ξ apart, read for τ: one mass spreads to
 * σ_SQL = √(ħτ/m), their distance to √2 σ_SQL, and the tide resolved is 2√2 σ_SQL/(ξτ²), s⁻² (R8's).
 */
export const quantumLimit = (m: number, xi: number, tau: number) =>
	(2 * Math.SQRT2 * Math.sqrt((HBAR * tau) / m)) / (xi * tau * tau);

/** The quantum limit of the two grams for one second: 9.2 × 10⁻¹⁴ s⁻². */
export const QUANTUM_LIMIT = quantumLimit(MASSES.m, MASSES.xi, 1);

/** The number density of an ideal gas, n = p/k_BT, m⁻³. */
export const numberDensity = (p: number) => p / (K_B * T);

/**
 * The gas's gravitational jitter: the standard deviation of one diagonal entry of the tide from a Poisson gas filling
 * all space beyond the gap a, σ_ℰ = Gm₀√(16πn/15a³), s⁻². With an outer radius, the gas between a and it.
 */
export function jitter(p: number, a: number, outer = Infinity): number {
	const n = numberDensity(p);
	const shell = 1 / a ** 3 - (Number.isFinite(outer) ? 1 / outer ** 3 : 0);
	return G * AIR.m0 * Math.sqrt(((16 * Math.PI) / 15) * n * shell);
}

/** The mean free path of air's molecules, ℓ = k_BT/(√2πd²p), m. */
export const meanFreePath = (p: number) => (K_B * T) / (Math.SQRT2 * Math.PI * AIR.d ** 2 * p);

/** Stokes's drag on a sphere of radius R_b in a fluid, β = 6πηR_b, kg s⁻¹. */
export const stokesDrag = (Rb = RADIUS) => 6 * Math.PI * AIR.eta * Rb;

/** Epstein's drag on a sphere of radius R_b in a gas of free molecules that leave it in random directions, kg s⁻¹. */
export const epsteinDrag = (p: number, Rb = RADIUS) =>
	((4 * Math.PI) / 3) *
	Rb *
	Rb *
	p *
	Math.sqrt((8 * AIR.m0) / (Math.PI * K_B * T)) *
	(1 + Math.PI / 8);

/** Where ℓ/R_b lies, which law the drag follows: Stokes's below 1/100, Epstein's beyond 10, approximate between. */
export const KNUDSEN = { stokes: 0.01, epstein: 10 };

export type Law = 'stokes' | 'epstein' | 'between';

export interface Drag {
	/** The two laws' drags and the figure's, 1/β = 1/β_Stokes + 1/β_Epstein, kg s⁻¹. */
	stokes: number;
	epstein: number;
	beta: number;
	/** The mean free path ℓ, m, and ℓ/R_b. */
	ell: number;
	knudsen: number;
	law: Law;
}

/** The drag of the gas on one sphere at the pressure p. */
export function drag(p: number, Rb = RADIUS): Drag {
	const stokes = stokesDrag(Rb);
	const epstein = epsteinDrag(p, Rb);
	const ell = meanFreePath(p);
	const knudsen = ell / Rb;
	const law: Law =
		knudsen < KNUDSEN.stokes ? 'stokes' : knudsen > KNUDSEN.epstein ? 'epstein' : 'between';
	return { stokes, epstein, beta: 1 / (1 / stokes + 1 / epstein), ell, knudsen, law };
}

/**
 * The tide noise of the kicks on two independent masses m a distance ξ apart, each with the two-sided force spectrum
 * S_F = 2βk_BT: √S(0) = 2√(βk_BT)/(mξ), s⁻² Hz⁻¹ᐟ², the noise in the tide after one second of averaging.
 */
export const kickNoise = (beta: number, m = MASSES.m, xi = MASSES.xi) =>
	(2 * Math.sqrt(beta * K_B * T)) / (m * xi);

/** A body's stretch along the line to it, 2GM/r³, s⁻². */
export const tideOf = (M: number, r: number) => (2 * G * M) / r ** 3;

/** The person's tide at the distance r, s⁻². */
export const personTide = (r: number) => tideOf(PERSON.M, r);

export interface Reading {
	p: number;
	a: number;
	r: number;
	n: number;
	drag: Drag;
	/** The five values on the ladder, s⁻², each read for one second. */
	person: number;
	pull: number;
	kicks: number;
	gradiometer: number;
	quantum: number;
}

/** Everything the figure shows, at the pressure p (Pa), the gap a (m) and the person's distance r (m). */
export function reading(p: number, a: number, r: number): Reading {
	const d = drag(p);
	return {
		p,
		a,
		r,
		n: numberDensity(p),
		drag: d,
		person: personTide(r),
		pull: jitter(p, a),
		kicks: kickNoise(d.beta),
		gradiometer: GRADIOMETER,
		quantum: QUANTUM_LIMIT
	};
}

// --- the sliders, each in log₁₀ of its quantity ------------------------------------------------------------------------

/** The pressure, 10⁻¹² Pa to 1 atm: a tenth of a power of ten a press, a whole one with Shift or the Page keys. */
export const PRESSURE: Range = { min: -12, max: Math.log10(ATM), step: 0.01, key: 0.1, large: 1 };
/** The gap round the pixel, 1 mm to 1 m. */
export const GAP: Range = { min: -3, max: 0, step: 0.01, key: 0.1, large: 1 };
/** The person's distance, 0.3 m to 100 km. */
export const DISTANCE: Range = { min: Math.log10(0.3), max: 5, step: 0.01, key: 0.1, large: 1 };

/** The figure opens in room air at 1 atm, with a gap of 1 cm and the person a metre away. */
export const OPENING = { p: PRESSURE.max, a: -2, r: 0 };

/** A log₁₀ held to its range and landed on its grid of hundredths, the two ends kept exact. */
export function kept(v: number, r: Range): number {
	if (!(v > r.min + r.step / 2)) return r.min;
	if (v >= r.max - r.step / 2) return r.max;
	return Math.round(Math.round(v / r.step) * r.step * 1e9) / 1e9 || 0;
}

// --- the ladder ------------------------------------------------------------------------------------------------------

/** The ladder's scale, in powers of ten of s⁻²: 10⁻³³ to 10⁻⁶, which holds every value the sliders reach. */
export const SPAN = { lo: -33, hi: -6 };

/** A value's place on the ladder, as a power of ten, held to the scale. */
export const place = (v: number) => Math.max(SPAN.lo, Math.min(SPAN.hi, Math.log10(v)));

/** The powers of ten named under the ladder: every third on a wide screen, every sixth on a phone. */
export const ticks = (every: number) =>
	Array.from({ length: SPAN.hi - SPAN.lo + 1 }, (_, i) => SPAN.lo + i).filter(
		(e) => (SPAN.hi - e) % every === 0
	);

// --- the words -------------------------------------------------------------------------------------------------------

/**
 * A positive number for a reader, as text with `figures` significant figures: plain from a hundredth up to ten
 * thousand ("0.066", "320"), and outside that in powers of ten ("9.3 × 10⁻⁹", a mantissa of one left out: "10⁵").
 * The text twin of ui/format's texNumber.
 */
export function numText(x: number, figures = 2): string {
	if (x === 0) return '0';
	if (!Number.isFinite(x)) return '∞';
	if (x >= 0.01 && x < 1e4) {
		if (x >= 10 ** (figures - 1)) return String(Math.round(x));
		return String(Number(x.toPrecision(figures)));
	}
	let e = Math.floor(Math.log10(x));
	let mantissa = (x / 10 ** e).toFixed(Math.max(0, figures - 1));
	if (Number(mantissa) >= 10) {
		e += 1;
		mantissa = (1).toFixed(Math.max(0, figures - 1));
	}
	return Number(mantissa) === 1 ? `10${superscript(e)}` : `${mantissa} × 10${superscript(e)}`;
}

/** The same as LaTeX: "9.3 \times 10^{-9}". */
export const numTex = (x: number, figures = 2) => texNumber(x, figures);

/** A pressure as text: "1 atm" at its top, otherwise in pascals to two figures. */
export const pressureText = (p: number) => (p >= ATM * (1 - 1e-9) ? '1 atm' : `${numText(p)} Pa`);

/** A pressure as LaTeX. */
export const pressureTex = (p: number) =>
	p >= ATM * (1 - 1e-9) ? '1\\,\\mathrm{atm}' : `${numTex(p)}\\,\\mathrm{Pa}`;

/** Two figures, as digits: "1.0", "6.8", "30", "120". */
const two = (v: number) => {
	const r = Number(v.toPrecision(2));
	return r >= 10 ? String(r) : r.toFixed(1);
};

const UNITS: { below: number; per: number; text: string; tex: string }[] = [
	{ below: 1e-6, per: 1e-9, text: 'nm', tex: '\\mathrm{nm}' },
	{ below: 1e-3, per: 1e-6, text: 'µm', tex: '\\mu\\mathrm{m}' },
	{ below: 1e-2, per: 1e-3, text: 'mm', tex: '\\mathrm{mm}' },
	{ below: 1, per: 1e-2, text: 'cm', tex: '\\mathrm{cm}' },
	{ below: 1e3, per: 1, text: 'm', tex: '\\mathrm{m}' },
	{ below: Infinity, per: 1e3, text: 'km', tex: '\\mathrm{km}' }
];

/** A length to two figures, in the unit that suits it, nm to km, and in powers of ten beyond 10,000 km. */
export function lengthWords(L: number): { text: string; tex: string } {
	// rounded first, so that 999.7 m reads as 1.0 km
	const x = Number(L.toPrecision(2));
	const unit = UNITS.find((u) => x < u.below) ?? UNITS[UNITS.length - 1];
	const value = x / unit.per;
	if (value >= 1e4)
		return { text: `${numText(value)} ${unit.text}`, tex: `${numTex(value)}\\,${unit.tex}` };
	const digits = two(value);
	return { text: `${digits} ${unit.text}`, tex: `${digits}\\,${unit.tex}` };
}

/** What the drag law is called, for the ladder and the readouts. */
export const LAW_WORDS: Record<Law, string> = {
	stokes: 'Stokes’s law: the gas flows as a fluid',
	epstein: 'Epstein’s law: each molecule strikes on its own',
	between: 'between the two drag laws: approximate'
};
