/**
 * Chapter 10.4's gas round a pixel, against the numbers the chapter prints (tutorial/glow/gas-and-plasma.md), the
 * reference scripts' outputs (design/outreach/checks/gas_noise.py and impacts_glow.py, run 2026-12-04, whose kicks are
 * one-sided and so √2 times the chapter's), and values worked out here afresh: the angular and radial integrals of
 * Campbell's theorem by quadrature, and the two drag laws and the box 2√(βk_BT)/mξ written out again.
 */
import { describe, expect, it } from 'vitest';
import {
	AIR,
	AMU,
	ATM,
	DISTANCE,
	GAP,
	GRADIOMETER,
	KNUDSEN,
	MASSES,
	OPENING,
	PERSON,
	PRESSURE,
	QUANTUM_LIMIT,
	RADIUS,
	SPAN,
	T,
	drag,
	epsteinDrag,
	jitter,
	kept,
	kickNoise,
	lengthWords,
	meanFreePath,
	numText,
	numTex,
	numberDensity,
	personTide,
	place,
	pressureText,
	quantumLimit,
	reading,
	stepped,
	stokesDrag,
	ticks
} from './gas-noise';

/** x to n significant figures, as the chapter prints it. */
const sig = (x: number, n: number) => Number(x.toPrecision(n));
const G = 6.6743e-11;
const KB = 1.380649e-23;

describe('the gas’s gravitational jitter: σ_ℰ = Gm₀√(16πn/15a³)', () => {
	it('is 2.94 × 10⁻²⁰, 9.30 × 10⁻²² and 2.94 × 10⁻²³ s⁻² in room air for a gap of 1 cm, 10 cm and 1 m', () => {
		expect(sig(jitter(ATM, 0.01), 3)).toBe(2.94e-20);
		expect(sig(jitter(ATM, 0.1), 3)).toBe(9.3e-22);
		expect(sig(jitter(ATM, 1), 3)).toBe(2.94e-23);
	});

	it('uses room air’s n = 2.50 × 10²⁵ m⁻³ and m₀ = 4.81 × 10⁻²⁶ kg', () => {
		expect(sig(numberDensity(ATM), 3)).toBe(2.5e25);
		expect(sig(AIR.m0, 3)).toBe(4.81e-26);
		expect(T).toBe(293.15);
	});

	it('has the angular integral 16π/5 and the radial 1/3a³, by quadrature', () => {
		// ∫(1 − 3cos²θ)² dΩ = 2π∫₋₁¹(1 − 3μ²)² dμ, by the midpoint rule
		const N = 200000;
		let angular = 0;
		for (let k = 0; k < N; k++) {
			const mu = -1 + (2 * (k + 0.5)) / N;
			angular += (1 - 3 * mu * mu) ** 2 * (2 / N);
		}
		expect(2 * Math.PI * angular).toBeCloseTo((16 * Math.PI) / 5, 8);
		// ∫ₐ^∞ r⁻⁴ dr with r = a/s, s from 0 to 1: ∫₀¹ s² ds / a³
		const a = 0.01;
		let radial = 0;
		for (let k = 0; k < N; k++) radial += ((k + 0.5) / N) ** 2 / N;
		radial /= a ** 3;
		const n = numberDensity(ATM);
		const fromIntegrals = G * AIR.m0 * Math.sqrt(n * 2 * Math.PI * angular * radial);
		expect(jitter(ATM, a) / fromIntegrals).toBeCloseTo(1, 8);
	});

	it('is the Monte Carlo check’s formula, 12.84, for n = 50, a = 1 and an outer radius 4 with Gm₀ = 1', () => {
		// jitter(p, a, R) for a gas with Gm₀ = 1 and n = 50: rescale the pressure and the mass out
		const p = 50 * KB * T;
		expect(jitter(p, 1, 4) / (G * AIR.m0)).toBeCloseTo(12.8426, 3);
	});

	it('leaves (a/R)³ of the variance to the gas beyond R: 3 per cent of σ beyond 10a', () => {
		const all = jitter(ATM, 0.01);
		const inner = jitter(ATM, 0.01, 0.1);
		const beyond = Math.sqrt(all ** 2 - inner ** 2);
		expect(sig(beyond / all, 2)).toBe(0.032);
	});

	it('grows as √p and falls as a^(−3/2)', () => {
		expect(jitter(ATM / 100, 0.01) / jitter(ATM, 0.01)).toBeCloseTo(0.1, 12);
		expect(jitter(ATM, 0.04) / jitter(ATM, 0.01)).toBeCloseTo(1 / 8, 12);
	});
});

describe('the kicks on two 1 g gold spheres 1 cm apart: √S(0) = 2√(βk_BT)/mξ', () => {
	it('uses spheres of radius R_b = 2.31 mm', () => {
		expect(sig(RADIUS * 1e3, 3)).toBe(2.31);
		expect((4 / 3) * Math.PI * RADIUS ** 3 * MASSES.density).toBeCloseTo(MASSES.m, 15);
	});

	it('is the two-sided box: two independent masses, each with S_F = 2βk_BT, give 2S_F/m²ξ²', () => {
		const beta = 7.9e-7;
		const SF = 2 * beta * KB * T;
		expect(kickNoise(beta) / Math.sqrt((2 * SF) / (1e-3 * 0.01) ** 2)).toBeCloseTo(1, 12);
		expect(kickNoise(beta) / ((2 * Math.sqrt(beta * KB * T)) / (1e-3 * 0.01))).toBeCloseTo(1, 12);
		// the reference's one-sided √2·√(4k_BTβ)/(mξ) is √2 times it
		const oneSided = (Math.SQRT2 * Math.sqrt(4 * KB * T * beta)) / (1e-3 * 0.01);
		expect(oneSided / kickNoise(beta)).toBeCloseTo(Math.SQRT2, 12);
	});

	it('is 1.1 × 10⁻⁸ s⁻² at one atmosphere, by Stokes’s law with β = 7.9 × 10⁻⁷ kg s⁻¹', () => {
		const d = drag(ATM);
		expect(d.law).toBe('stokes');
		expect(sig(d.stokes, 2)).toBe(7.9e-7);
		expect(sig(kickNoise(d.beta), 2)).toBe(1.1e-8);
		// the reference's one-sided 1.598 × 10⁻⁸, from 6πηR_b alone, over √2
		expect(sig(kickNoise(stokesDrag()) * Math.SQRT2, 4)).toBe(1.598e-8);
		expect(Math.abs(d.beta / d.stokes - 1)).toBeLessThan(1e-4);
	});

	it('is 1.7 × 10⁻¹⁰, 5.3 × 10⁻¹², 1.7 × 10⁻¹³ and 5.3 × 10⁻¹⁵ at 10⁻³, 10⁻⁶, 10⁻⁹ and 10⁻¹² Pa, by Epstein’s', () => {
		const table: [number, number][] = [
			[1e-3, 1.7e-10],
			[1e-6, 5.3e-12],
			[1e-9, 1.7e-13],
			[1e-12, 5.3e-15]
		];
		for (const [p, noise] of table) {
			const d = drag(p);
			expect(d.law).toBe('epstein');
			expect(sig(kickNoise(d.beta), 2)).toBe(noise);
		}
	});

	it('writes the drag laws as the chapter does', () => {
		expect(stokesDrag()).toBeCloseTo(6 * Math.PI * 1.81e-5 * RADIUS, 20);
		const p = 1e-6;
		const vbar = Math.sqrt((8 * KB * T) / (Math.PI * AIR.m0));
		// Epstein's (4π/3)R_b²p√(8m₀/πk_BT)(1 + π/8) is (4π/3)R_b² p (8/π)/v̄ (1 + π/8), with v̄ the mean speed
		const again =
			((4 * Math.PI) / 3) * RADIUS ** 2 * p * (8 / (Math.PI * vbar)) * (1 + Math.PI / 8);
		expect(epsteinDrag(p) / again).toBeCloseTo(1, 12);
	});

	it('has the mean free path ℓ = 66 nm at one atmosphere and 6.7 m at 10⁻³ Pa', () => {
		expect(sig(meanFreePath(ATM) * 1e9, 2)).toBe(66);
		expect(sig(meanFreePath(1e-3), 2)).toBe(6.7);
		expect(drag(1e-3).ell).toBe(meanFreePath(1e-3));
	});

	it('interpolates as a slip correction 1 + 1.60 ℓ/R_b, the same at every pressure', () => {
		for (const p of [1e-6, 1, ATM]) {
			const d = drag(p);
			expect((d.stokes / d.epstein / d.knudsen).toFixed(2)).toBe('1.60');
		}
	});

	it('is within 3 per cent of the law named outside the approximate band, and marks the band', () => {
		const atKnudsen = (kn: number) => meanFreePath(1) / (kn * RADIUS);
		const stokesEdge = drag(atKnudsen(KNUDSEN.stokes * 0.999));
		const epsteinEdge = drag(atKnudsen(KNUDSEN.epstein * 1.001));
		expect(stokesEdge.law).toBe('stokes');
		expect(epsteinEdge.law).toBe('epstein');
		expect(1 - Math.sqrt(stokesEdge.beta / stokesEdge.stokes)).toBeLessThan(0.03);
		expect(1 - Math.sqrt(epsteinEdge.beta / epsteinEdge.epstein)).toBeLessThan(0.03);
		// the band: from about 0.3 Pa to about 300 Pa for these spheres
		expect(drag(1).law).toBe('between');
		expect(drag(100).law).toBe('between');
		expect(drag(0.2).law).toBe('epstein');
		expect(drag(400).law).toBe('stokes');
	});

	it('equals the person at 3 Pa by Epstein’s law, the gradiometer at 1.4 × 10⁻⁵ Pa and the quantum limit at 3 × 10⁻¹⁰ Pa', () => {
		const epsteinAt = (target: number) => (target / kickNoise(epsteinDrag(1))) ** 2;
		expect(sig(epsteinAt(personTide(1)), 1)).toBe(3);
		expect(sig(epsteinAt(GRADIOMETER), 2)).toBe(1.4e-5);
		expect(sig(epsteinAt(QUANTUM_LIMIT), 1)).toBe(3e-10);
		// the figure's interpolation crosses the person near 10 Pa, inside its approximate band, near Millikan's 8 Pa;
		// the other two crossings lie deep in Epstein's range, where it is Epstein's law
		const k = (p: number) => reading(p, 0.01, 1);
		expect(k(9).kicks).toBeLessThan(k(9).person);
		expect(k(11).kicks).toBeGreaterThan(k(11).person);
		expect(drag(10).law).toBe('between');
		expect(k(1.4e-5).kicks).toBeLessThan(GRADIOMETER);
		expect(k(1.5e-5).kicks).toBeGreaterThan(GRADIOMETER);
		expect(k(2.9e-10).kicks).toBeLessThan(QUANTUM_LIMIT);
		expect(k(3.1e-10).kicks).toBeGreaterThan(QUANTUM_LIMIT);
	});

	it('exceeds the gas’s gravitational jitter by 4 × 10¹¹ at one atmosphere and near 6 × 10¹³ in Epstein’s range', () => {
		const ratio = (p: number) => {
			const g = reading(p, 0.01, 1);
			return g.kicks / g.pull;
		};
		expect(sig(ratio(ATM), 1)).toBe(4e11);
		for (const p of [1e-3, 1e-6, 1e-9, 1e-12]) expect(sig(ratio(p), 1)).toBe(6e13);
		for (let e = -12; e <= 5; e++) expect(ratio(10 ** e)).toBeGreaterThan(1e11);
	});
});

describe('the person and the instrument', () => {
	it('gives the person of M = 70 kg a metre away 9.34 × 10⁻⁹ s⁻²', () => {
		expect(PERSON.M).toBe(70);
		expect(sig(personTide(1), 3)).toBe(9.34e-9);
	});

	it('loses the person in the air’s jitter beyond 6.8, 22 and 68 km, for gaps of 1 cm, 10 cm and 1 m', () => {
		const beyond = (a: number) => Math.cbrt((2 * G * 70) / jitter(ATM, a));
		expect(sig(beyond(0.01) / 1e3, 2)).toBe(6.8);
		expect(sig(beyond(0.1) / 1e3, 2)).toBe(22);
		expect(sig(beyond(1) / 1e3, 2)).toBe(68);
		expect(personTide(beyond(0.01)) / jitter(ATM, 0.01)).toBeCloseTo(1, 12);
	});

	it('has the gradiometer’s 2 × 10⁻¹¹ and the two grams’ quantum limit 2√2 σ_SQL/ξτ² = 9.2 × 10⁻¹⁴ s⁻²', () => {
		expect(GRADIOMETER).toBe(2e-11);
		expect(sig(QUANTUM_LIMIT, 2)).toBe(9.2e-14);
		expect(sig(QUANTUM_LIMIT, 4)).toBe(9.185e-14);
		// written again from σ_SQL = √(ħτ/m), and the one-mass value 2σ_SQL/ξτ² of 8.6, 6.5 × 10⁻¹⁴
		const sql = Math.sqrt(1.054571817e-34 / 1e-3);
		expect(QUANTUM_LIMIT / ((2 * Math.SQRT2 * sql) / 0.01)).toBeCloseTo(1, 12);
		expect(sig((2 * sql) / 0.01, 2)).toBe(6.5e-14);
		expect(quantumLimit(4e-3, 0.02, 1)).toBeCloseTo(QUANTUM_LIMIT / 4, 25);
	});

	it('loses the person in the instrument beyond 7.8 m and 47 m', () => {
		const beyond = (noise: number) => Math.cbrt((2 * G * 70) / noise);
		expect(sig(beyond(GRADIOMETER), 2)).toBe(7.8);
		expect(sig(beyond(QUANTUM_LIMIT), 2)).toBe(47);
	});
});

describe('the sliders and the ladder', () => {
	it('opens at 1 atm, a 1 cm gap and the person a metre away, as the reference numbers', () => {
		const g = reading(10 ** OPENING.p, 10 ** OPENING.a, 10 ** OPENING.r);
		expect(sig(g.p, 6)).toBe(ATM);
		expect(sig(g.pull, 3)).toBe(2.94e-20);
		expect(sig(g.kicks, 2)).toBe(1.1e-8);
		expect(sig(g.person, 3)).toBe(9.34e-9);
		expect(pressureText(g.p)).toBe('1 atm');
	});

	it('spans 10⁻¹² Pa to 1 atm, 1 mm to 1 m and 0.3 m to 100 km', () => {
		expect(10 ** PRESSURE.min).toBeCloseTo(1e-12, 25);
		expect(10 ** PRESSURE.max).toBeCloseTo(ATM, 6);
		expect([10 ** GAP.min, 10 ** GAP.max]).toEqual([0.001, 1]);
		expect(10 ** DISTANCE.min).toBeCloseTo(0.3, 12);
		expect(10 ** DISTANCE.max).toBe(1e5);
	});

	it('keeps each value on its grid, the ends exact', () => {
		expect(kept(-3.456, PRESSURE)).toBe(-3.46);
		expect(kept(9, PRESSURE)).toBe(PRESSURE.max);
		expect(kept(PRESSURE.max - 0.003, PRESSURE)).toBe(PRESSURE.max);
		expect(kept(-20, PRESSURE)).toBe(-12);
		expect(kept(-1, DISTANCE)).toBe(DISTANCE.min);
		expect(kept(0.004, GAP)).toBe(0);
	});

	it('steps a tenth of a power of ten with the arrows, a whole one with Shift or the Page keys', () => {
		expect(stepped(-2, 'ArrowRight', false, GAP)).toBe(-1.9);
		expect(stepped(-2, 'ArrowLeft', true, GAP)).toBe(-3);
		expect(stepped(-2.05, 'PageUp', false, GAP)).toBe(-2);
		expect(stepped(PRESSURE.max, 'ArrowLeft', false, PRESSURE)).toBe(5);
		expect(stepped(4.95, 'ArrowRight', false, PRESSURE)).toBe(5);
		expect(stepped(5, 'ArrowRight', false, PRESSURE)).toBe(PRESSURE.max);
		expect(stepped(0, 'Home', false, DISTANCE)).toBe(DISTANCE.min);
		expect(stepped(0, 'End', false, DISTANCE)).toBe(5);
		expect(stepped(0, 'a', false, DISTANCE)).toBeUndefined();
	});

	it('holds every value the sliders reach inside the ladder’s scale', () => {
		const lows: number[] = [];
		const highs: number[] = [];
		for (const p of [PRESSURE.min, PRESSURE.max])
			for (const a of [GAP.min, GAP.max])
				for (const r of [DISTANCE.min, DISTANCE.max]) {
					const g = reading(10 ** p, 10 ** a, 10 ** r);
					const values = [g.person, g.pull, g.kicks, g.gradiometer, g.quantum];
					lows.push(Math.min(...values));
					highs.push(Math.max(...values));
				}
		expect(Math.log10(Math.min(...lows))).toBeGreaterThan(SPAN.lo);
		expect(Math.log10(Math.max(...highs))).toBeLessThan(SPAN.hi);
		expect(place(1e-40)).toBe(SPAN.lo);
		expect(place(1)).toBe(SPAN.hi);
	});

	it('names every third power of ten on a wide screen and every sixth on a phone', () => {
		expect(ticks(3)).toEqual([-33, -30, -27, -24, -21, -18, -15, -12, -9, -6]);
		expect(ticks(6)).toEqual([-30, -24, -18, -12, -6]);
	});
});

describe('the words', () => {
	it('write numbers to two figures, in powers of ten outside a hundredth to ten thousand', () => {
		expect(numText(9.344e-9)).toBe('9.3 × 10⁻⁹');
		expect(numText(2e-11, 1)).toBe('2 × 10⁻¹¹');
		expect(numText(9.97e-9)).toBe('10⁻⁸');
		expect(numText(0.0657)).toBe('0.066');
		expect(numText(320.4)).toBe('320');
		expect(numText(2.5035e25)).toBe('2.5 × 10²⁵');
		expect(numTex(2.5035e25)).toBe('2.5 \\times 10^{25}');
		expect(numTex(9.344e-9)).toBe('9.3 \\times 10^{-9}');
	});

	it('write pressures and lengths in the units that suit them', () => {
		expect(pressureText(ATM)).toBe('1 atm');
		expect(pressureText(1e-6)).toBe('10⁻⁶ Pa');
		expect(pressureText(3.2e-3)).toBe('3.2 × 10⁻³ Pa');
		expect(pressureText(320)).toBe('320 Pa');
		expect(lengthWords(0.01).text).toBe('1.0 cm');
		expect(lengthWords(0.3).text).toBe('30 cm');
		expect(lengthWords(1).text).toBe('1.0 m');
		expect(lengthWords(999.7).text).toBe('1.0 km');
		expect(lengthWords(6823).text).toBe('6.8 km');
		expect(lengthWords(1e5).text).toBe('100 km');
		expect(lengthWords(6.567e-8).text).toBe('66 nm');
		expect(lengthWords(6.65e9).text).toBe('6.7 × 10⁶ km');
		expect(lengthWords(6.567e-8).tex).toBe('66\\,\\mathrm{nm}');
		expect(lengthWords(2.3e-5).tex).toBe('23\\,\\mu\\mathrm{m}');
	});

	it('use the atomic mass unit and air’s 28.97 u', () => {
		expect(sig(AMU, 6)).toBe(1.66054e-27);
		expect(AIR.m0 / AMU).toBeCloseTo(28.97, 12);
	});
});
