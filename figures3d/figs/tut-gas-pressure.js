// The tutorial, section 10.4 (tutorial/glow/gas-and-plasma.md), its second diagram: the gas reaches the pixel by
// contact, not by gravity. One chart on logarithmic axes: the pressure of room air from 10^-12 Pa to 1 atm across, a
// tide or its noise in s^-2 up (for the noises, per root hertz, which the paper reads as the noise in one second).
// In matter's colour, the two things the gas does to the two grams of section 8.6 (1 g gold spheres 1 cm apart): its
// molecules' kicks in the chapter's two-sided convention, 2 sqrt(beta k_B T) / m xi, Epstein's law up to 1 Pa (rising as
// sqrt p), Stokes's constant 1.1 x 10^-8 from 100 Pa to 1 atm, and between them, dotted, Millikan's measured
// interpolation (the chapter's note: it meets the person near 8 Pa), named "kicks on the two grams"; and the gas's own
// gravitational jitter sigma for a gap of 1 cm (rising as sqrt p, 2.9 x 10^-20 at 1 atm), named "gravitational jitter,
// 1 cm gap". In ink's dim grey, three level lines across the whole chart, each named with its value: the person a metre
// away (9.34 x 10^-9, as the chapter prints it), the gradiometer (2 x 10^-11) and the quantum limit of the two grams read together
// (9.2 x 10^-14). A dot where the kicks cross the quantum limit, "3 x 10^-10 Pa" (the chapter's figure). Every name
// sits just over its own line (the person's at the left, since the kicks run within a point of it from a few pascals
// up), the gas's two in matter's colour. Epstein's line and the jitter lie on a halo of the page's colour, which cuts
// the level lines clear of them where they cross; Millikan's and Stokes's parts have none, so that the person's line
// stays visible just under them where the two all but coincide (1.1 against 0.93 x 10^-8, 0.75 points apart: the kicks
// at one atmosphere exceed the person's whole tide). The y axis is titled "tide, or noise in one
// second (s^-2)": the person's is a tide, the instruments' and the kicks' noises after one second, the jitter an rms.
// Exact: every line, the dot and every number (tut-gas-lib.js, asserted against the chapter's numbers and the check
// scripts design/outreach/checks/gas_noise.py and impacts_glow.py). Approximate, as the caption says: the dotted
// stretch between 1 and 100 Pa, an empirical law, which starts 8% (0.3 points) under Epstein's line at 1 Pa and ends 2%
// under Stokes's at 100 Pa.
import { Sheet, ORIGIN, finish, checker, placed, LABEL_GAP, HAIR, TICK, AXIS, DOT as DOT_SIZE, DOT_STEP, n2 } from './tut-pot-lib.js';
import { Plot, NUM } from './tut-prob-lib.js';
import { INK, DIM, PAGE } from '../lib.js';
import { numbers, chapterSays, palette, MATTER, ATM, STOKES, PERSON, GRAD, QUANTUM, EPSTEIN_TO, STOKES_FROM, epstein, jitter, kicksLog, pressureFor, fig2 } from './tut-gas-lib.js';

const name = 'tut-gas-pressure';
const check = checker(name);

// ---- the drawing (points, y down) ----------------------------------------------------------------------------------
const LOGX = [-12, Math.log10(ATM)];            // pressure, Pa
const LOGY = [-29, -6];                         // s^-2 (Hz^-1/2)
const DXD = 14, DYD = 9;                        // points per decade across and up
const GAS = 0.7;                                // the gas's two lines
const LEVEL = 0.5;                              // the three level lines
const DOT = 1.55;
const HALO = 0.7;                               // the page's colour either side of a gas line, cutting the level lines clear of it

/** A x 10^b as TeX, to two figures (or one, for a round mantissa as the chapter prints 2 x 10^-11). */
const sci = (v, one = false) => {
	const [m, e] = (one ? v.toExponential(0) : v.toExponential(1)).split('e');
	return `${m}\\times10^{${Number(e)}}`;
};

export default async function () {
	const nums = numbers(check);
	await chapterSays(check, name);
	await palette(check);
	const S = new Sheet(name);
	const L = [];
	const W = (LOGX[1] - LOGX[0]) * DXD, H = (LOGY[1] - LOGY[0]) * DYD;
	const P = new Plot({ left: ORIGIN - W / 2, top: ORIGIN - H / 2, w: W, h: H, x0: LOGX[0], x1: LOGX[1], y0: LOGY[0], y1: LOGY[1] });
	const at = (lp, lv) => P.at(lp, lv);
	/** A halo under a gas line: the same path in the page's colour, HALO wider each side, over the level lines. */
	const halo = (pts) => S.raw(`<path d="M${pts.map(([x, y]) => `${n2(x)},${n2(y)}`).join('L')}" fill="none" stroke="${PAGE}" stroke-width="${GAS + 2 * HALO}" stroke-linecap="butt" stroke-linejoin="round"/>`, 1.8);

	// ---- the axes: every decade ticked, a few numbered
	S.path([[P.left, P.bottom], [P.right, P.bottom]], { color: DIM, width: AXIS, layer: 1.9, cap: 'butt', what: 'the axis across' });
	S.path([[P.left, P.bottom], [P.left, P.top]], { color: DIM, width: AXIS, layer: 1.9, cap: 'butt', what: 'the axis up' });
	// (the axes lie over the gas lines' halos, which would otherwise cut them where the lines start)
	const xNumbered = [-12, -9, -6, -3, 0, 3];
	for (let e = LOGX[0]; e < LOGX[1] - 0.5; e++) S.path([[P.X(e), P.bottom], [P.X(e), P.bottom + (xNumbered.includes(e) ? TICK : TICK * 0.6)]], { color: DIM, width: HAIR, layer: 1, cap: 'butt', what: `the tick at 10^${e} Pa` });
	S.path([[P.right, P.bottom], [P.right, P.bottom + TICK]], { color: DIM, width: HAIR, layer: 1, cap: 'butt', what: 'the tick at 1 atm' });
	const xl = [];
	for (const e of xNumbered) xl.push(await placed(e === 0 ? '1' : `10^{${e}}`, P.X(e), P.bottom + TICK + NUM, 0.5, 0, DIM));
	xl.push(await placed('1\\,\\mathrm{atm}', P.right, P.bottom + TICK + NUM, 0.5, 0, DIM));
	L.push(...xl);
	L.push(await placed('\\text{pressure (Pa)}', P.X((LOGX[0] + LOGX[1]) / 2), Math.max(...xl.map((l) => l.box.b)) + 4, 0.5, 0, DIM));
	const yNumbered = [-28, -24, -20, -16, -12, -8];
	for (let e = LOGY[0]; e <= LOGY[1]; e++) S.path([[P.left, P.Y(e)], [P.left - (yNumbered.includes(e) ? TICK : TICK * 0.6), P.Y(e)]], { color: DIM, width: HAIR, layer: 1, cap: 'butt', what: `the tick at 10^${e}` });
	const yl = [];
	for (const e of yNumbered) yl.push(await placed(`10^{${e}}`, P.left - TICK - NUM, P.Y(e), 1, 0.5, DIM));
	L.push(...yl);
	L.push(await placed('\\text{tide, or noise in one second }(\\mathrm{s^{-2}})', Math.min(...yl.map((l) => l.box.l)), P.top - 7, 0, 1, DIM));

	// ---- the three level lines, across the chart
	const levels = [
		{ v: PERSON, what: 'the person', src: `\\text{a person 1 m away, }${PERSON.toExponential(2).replace(/e(.*)/, (m, e) => `\\times10^{${Number(e)}}`)}`, printed: '9.34\\times10^{-9}' },
		{ v: GRAD, what: 'the gradiometer', src: `\\text{gradiometer, }${sci(GRAD, true)}`, printed: '2\\times10^{-11}' },
		{ v: QUANTUM, what: 'the quantum limit', src: `\\text{quantum limit, }${sci(QUANTUM)}`, printed: '9.2\\times10^{-14}' }
	];
	for (const l of levels) {
		check(l.src.endsWith(l.printed), `${l.what}'s number ${l.src}`);
		S.path([at(LOGX[0], Math.log10(l.v)), at(LOGX[1], Math.log10(l.v))], { color: DIM, width: LEVEL, layer: 1.5, cap: 'butt', what: l.what });
	}

	// ---- the kicks: Epstein's line, Millikan's dotted interpolation, Stokes's constant
	const lp1 = Math.log10(EPSTEIN_TO), lp2 = Math.log10(STOKES_FROM);
	const ep = [at(LOGX[0], kicksLog(LOGX[0])), at(lp1, kicksLog(lp1))];
	for (const lp of [-10.3, -4.7, -0.2]) check(Math.abs(kicksLog(lp) - Math.log10(epstein(10 ** lp))) < 1e-12, 'Epstein\'s part is not Epstein\'s law');
	check(Math.abs(kicksLog(LOGX[0]) - (Math.log10(epstein(1)) + 0.5 * LOGX[0])) < 1e-12, 'Epstein\'s line does not rise as sqrt p');
	const st = [at(lp2, Math.log10(STOKES)), at(LOGX[1], Math.log10(STOKES))];
	halo(ep);
	S.path(ep, { color: MATTER, width: GAS, layer: 2, cap: 'butt', what: 'the kicks, Epstein' });
	S.path(st, { color: MATTER, width: GAS, layer: 2, cap: 'butt', what: 'the kicks, Stokes' });
	{
		// Millikan's, dotted: round dots evenly spaced along its length on the page, the first and last a step in from the ends
		const curve = Array.from({ length: 2001 }, (_, i) => { const lp = lp1 + ((lp2 - lp1) * i) / 2000; return at(lp, kicksLog(lp)); });
		check(Math.abs(curve[0][1] - ep[1][1]) < 0.4 && Math.abs(curve[curve.length - 1][1] - st[0][1]) < 0.1, `the dotted part's ends ${curve[0][1] - ep[1][1]}, ${curve[curve.length - 1][1] - st[0][1]} points from the laws'`);
		const len = [0];
		for (let i = 1; i < curve.length; i++) len.push(len[i - 1] + Math.hypot(curve[i][0] - curve[i - 1][0], curve[i][1] - curve[i - 1][1]));
		const total = len[len.length - 1], n = Math.round(total / DOT_STEP), step = total / n;
		const dots = [];
		for (let k = 1; k < n; k++) {
			const s = k * step;
			let i = len.findIndex((v) => v >= s);
			const f = (s - len[i - 1]) / (len[i] - len[i - 1]);
			dots.push([curve[i - 1][0] + f * (curve[i][0] - curve[i - 1][0]), curve[i - 1][1] + f * (curve[i][1] - curve[i - 1][1])]);
		}
		S.raw(`<path d="${dots.map(([x, y]) => `M${n2(x)},${n2(y)}h0`).join('')}" stroke="${MATTER}" stroke-width="${GAS + 0.15}" stroke-linecap="round" fill="none"/>`, 2);
		S.mark(curve.filter((_, i) => i % 20 === 0), GAS / 2, 'the kicks, Millikan');
		check(DOT_SIZE < GAS + 0.15 + 0.1, 'the join\'s dots');
	}

	// ---- the gas's gravity, 1 cm gap
	const jit = [at(LOGX[0], Math.log10(jitter(10 ** LOGX[0], 0.01))), at(LOGX[1], Math.log10(jitter(ATM, 0.01)))];
	check(fig2(jitter(ATM, 0.01)) === '2.9e-20' && jitter(ATM, 0.01) === nums.sig.cm, 'the jitter at 1 atm');
	check(Math.log10(jitter(10 ** LOGX[0], 0.01)) > LOGY[0] + 0.5 && Math.log10(STOKES) < LOGY[1] - 1.5, 'the lines leave the chart');
	halo(jit);
	S.path(jit, { color: MATTER, width: GAS, layer: 2, cap: 'butt', what: 'the gas\'s gravity' });

	// ---- the dot where the kicks meet the quantum limit
	const pq = pressureFor(QUANTUM);
	check(pq.toExponential(0) === '3e-10' && pq === nums.cross.quantum, `the quantum crossing ${pq}`);
	const qd = at(Math.log10(pq), Math.log10(QUANTUM));
	S.raw(`<circle cx="${n2(qd[0])}" cy="${n2(qd[1])}" r="${DOT}" fill="${MATTER}"/>`, 3);
	S.mark([qd], DOT, 'the quantum crossing');

	// ---- the names, each over its own line: the level lines' at the right (the person's at the left, since the kicks
	// run just over it at the right), the kicks' over Stokes's line and the gravity's over its line, both in matter's
	// colour like their lines; the dot's under it
	const right = P.right - 0.5;
	const over = (lv, w) => P.Y(lv) - w / 2 - LABEL_GAP - 0.3;
	L.push(await S.clear(levels[0].src, P.left + 3, over(Math.log10(PERSON), LEVEL), 0, 1, [0, -1]));
	L.push(await S.clear(levels[1].src, right, over(Math.log10(GRAD), LEVEL), 1, 1, [0, -1]));
	L.push(await S.clear(levels[2].src, right, over(Math.log10(QUANTUM), LEVEL), 1, 1, [0, -1]));
	L.push(await S.clear('\\text{kicks on the two grams}', right, over(Math.log10(STOKES), GAS), 1, 1, [0, -1], { color: MATTER }));
	L.push(await S.clear('\\text{gravitational jitter, 1 cm gap}', right, over(Math.log10(jitter(ATM, 0.01)), GAS), 1, 1, [0, -1], { color: MATTER }));
	L.push(await S.clear(`${sci(pq, true)}\\,\\mathrm{Pa}`, qd[0] + DOT, qd[1] + DOT + LABEL_GAP + 0.3, 0, 0, [0.3, 1]));
	check(L[L.length - 1].src.startsWith('3\\times10^{-10}'), 'the dot\'s number');
	// every name inside the chart, and each level's name nearer its own line than any other line
	for (const l of L.slice(-6)) check(l.box.l >= P.left && l.box.r <= P.right && l.box.t >= P.top && l.box.b <= P.bottom, `the name ${l.src} leaves the chart`);
	for (const [k, l] of levels.entries()) {
		const box = L[L.length - 6 + k].box, own = P.Y(Math.log10(l.v)) - box.b;
		check(own > 0 && own < 4, `the name of ${l.what} is not just over its line`);
	}

	S.checkAll(L);
	window[name + '-numbers'] = { ...nums, quantumPressure: pq };
	return finish(S, L, [240, 345]);
}
