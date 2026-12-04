// The tutorial, section 10.4 (tutorial/glow/gas-and-plasma.md), its first diagram: the gas nearest the pixel sets the
// jitter. Two panels side by side.
// (a) The pixel in section: two small grey balls (the house's test masses, section 8.6's tut-sql-pixel), 1 g of gold
// each, radius 2.31 mm, 1 cm apart, in a clear gap of radius a = 1 cm (all to one scale, 15 points to the centimetre),
// with a radius drawn and named a. Round it, room air out to 4a: the molecules a seeded uniform sample (an ideal gas,
// the same density everywhere, never thinning outward; no two closer than 2.2 points, so that none merge, and none
// touching a circle), over three shells one gap-width thick, [a, 2a], [2a, 3a] and [3a, 4a], each tinted in matter's
// colour in proportion to its share of the variance (87.5%, 8.80% and 2.14%: 39%, 4% and 1% of matter's colour over the
// page), hairline circles at their edges.
// (b) The share of the variance from the gas within r, 1 - (a/r)^3, against r/a from 1 to 10 on linear axes, a curve in
// matter's colour, with a dot at r = 2a, "87.5%", the first shell of (a), and a dot at r = 10a, "99.9%"; the axis up
// stands 5 points left of r = a, so that the curve, nearly upright there, does not run along it. The two panels' tops
// and bottoms are level, their letters on one row.
// Exact: the masses, their distance and the gap to scale; the shells' tints in proportion to their shares; the curve and
// its two dots (tut-gas-lib.js). Schematic: the molecules (a random sample, their number and size not to scale) and the
// outer edge of the drawn gas at 4a (the gas goes on; all of it beyond 4a holds 1.56% of the variance).
import { Sheet, ORIGIN, finish, checker, placed, LABEL_GAP, HAIR, TICK, AXIS, n2 } from './tut-pot-lib.js';
import { Plot, xAxis, yAxis, uniforms, NUM } from './tut-prob-lib.js';
import { STEEL } from './tut-five-lib.js';
import { INK, DIM } from '../lib.js';
import { numbers, chapterSays, palette, MATTER, within, shell, RADIUS, L as SPACING } from './tut-gas-lib.js';

const name = 'tut-gas-shells';
const check = checker(name);

// ---- the drawing (points, y down) ----------------------------------------------------------------------------------
const PER_CM = 15;                              // points per centimetre in (a)
const A = 1 * PER_CM;                           // the gap's radius, a = 1 cm
const SHELLS = 3;                               // shells one gap-width thick, out to 4a
const OUT = (SHELLS + 1) * A;
const TINT_FULL = 45;                           // per cent of matter's colour for a share of 1
const MOLECULES = 1 / 30;                       // molecules drawn per square point (schematic)
const MOL_R = 0.5;
const MOL_APART = 2.2;                          // the least distance between two molecules' centres, so that no two merge
const CIRCLE = 0.35;                            // the shells' edges
const GAP_EDGE = 0.45;                          // the gap's edge
const RADIUS_LINE = 0.45;
const GAP_AB = 44;                              // from the gas's right edge to (b)'s axis up
const PW = 150, PH = 2 * OUT;                   // (b)'s plot: as tall as (a)'s gas, top and bottom level with it
const CURVE_W = 0.7, DOT = 1.55;
const AXIS_AIR = 5;                             // from (b)'s axis up to r = a
const ROW = 10;                                 // from a letter row's bottom to the drawing under it

/** A tint of matter's colour, p per cent over the page, in each theme. */
const [DAY, NIGHT] = MATTER.match(/#[0-9a-f]{6}/g);
const tint = (p) => `light-dark(color-mix(in srgb, ${DAY} ${p.toFixed(2)}%, #fffffe), color-mix(in srgb, ${NIGHT} ${p.toFixed(2)}%, #fffffe))`;
const circle = (x, y, r) => `M${n2(x - r)},${n2(y)}a${r},${r} 0 1,0 ${2 * r},0a${r},${r} 0 1,0 ${-2 * r},0Z`;

export default async function () {
	const nums = numbers(check);
	await chapterSays(check, name);
	await palette(check);
	check(MATTER === `light-dark(${DAY}, ${NIGHT})`, 'matter\'s colour is not two hex colours');
	const S = new Sheet(name);
	const L = [];

	// ---- the layout: (a)'s gas, then (b)'s plot, centred on the provisional page
	const total = 2 * OUT + GAP_AB + PW;
	const cx = ORIGIN - total / 2 + OUT, cy = ORIGIN;
	const letterY = cy - OUT - ROW;               // the letters' row: its bottom
	const la = await placed('\\text{(a)}', cx - OUT, letterY, 0, 1, INK);
	L.push(la);

	// ---- (a): the shells, tinted by their shares, and their edges
	const shares = [];
	for (let k = 1; k <= SHELLS; k++) {
		const s = shell(k, k + 1);
		shares.push(s);
		S.raw(`<path d="${circle(cx, cy, (k + 1) * A)}${circle(cx, cy, k * A)}" fill="${tint(TINT_FULL * s)}" fill-rule="evenodd"/>`, 0);
	}
	check(shares.map((s) => (100 * s).toFixed(2)).join() === nums.shares.shells.map((s) => (100 * s).toFixed(2)).join(), 'the tints are not the shells\' shares');
	for (let k = 2; k <= SHELLS + 1; k++) {
		const pts = Array.from({ length: 361 }, (_, i) => [cx + k * A * Math.cos((i * Math.PI) / 180), cy + k * A * Math.sin((i * Math.PI) / 180)]);
		S.path(pts, { color: DIM, width: CIRCLE, layer: 1, what: `the circle at ${k}a` });
	}
	{
		const pts = Array.from({ length: 361 }, (_, i) => [cx + A * Math.cos((i * Math.PI) / 180), cy + A * Math.sin((i * Math.PI) / 180)]);
		S.path(pts, { color: INK, width: GAP_EDGE, layer: 1.2, what: 'the gap\'s edge' });
	}

	// ---- the molecules: a uniform sample of the annulus a < r < 4a (a Poisson gas: positions independent and uniform)
	{
		const u = uniforms(1004);
		const area = Math.PI * (OUT * OUT - A * A);
		const count = Math.round(area * MOLECULES);
		const dots = [];
		while (dots.length < count) {
			// uniform in area: r^2 uniform between a^2 and (4a)^2
			const r = Math.sqrt(A * A + u() * (OUT * OUT - A * A)), t = 2 * Math.PI * u();
			// clear of the circles by 0.6 points of air, so that no dot sits on or touches a line
			if ([1, 2, 3, 4].some((k) => Math.abs(r - k * A) < MOL_R + (k === 1 ? GAP_EDGE : CIRCLE) / 2 + 0.6)) continue;
			const d = [cx + r * Math.cos(t), cy + r * Math.sin(t)];
			if (dots.some((e) => Math.hypot(e[0] - d[0], e[1] - d[1]) < MOL_APART)) continue;
			dots.push(d);
		}
		S.raw(`<path d="${dots.map(([x, y]) => `M${n2(x)},${n2(y)}h0`).join('')}" stroke="${INK}" stroke-width="${2 * MOL_R}" stroke-linecap="round" fill="none"/>`, 1.5);
		for (const d of dots) S.mark([d], MOL_R, 'a molecule');
		// uniform: the count in each shell in proportion to its area, within three standard deviations of a Poisson count
		for (let k = 1; k <= SHELLS; k++) {
			const inShell = dots.filter(([x, y]) => { const r = Math.hypot(x - cx, y - cy); return r > k * A && r < (k + 1) * A; }).length;
			const expect = (count * ((k + 1) ** 2 - k * k)) / ((SHELLS + 1) ** 2 - 1);
			check(Math.abs(inShell - expect) < 3 * Math.sqrt(expect), `the molecules are not uniform: ${inShell} in shell ${k}, ${expect.toFixed(1)} expected`);
		}
	}

	// ---- the pixel: two balls of radius 2.31 mm, 1 cm apart, to scale
	const ball = RADIUS * 100 * PER_CM, half = (SPACING * 100 * PER_CM) / 2;
	check(Math.abs(ball - 3.46) < 0.01 && half === 7.5 && half + ball < A - 2, `the balls ${ball}, ${half}`);
	for (const s of [-1, 1]) S.sphere([cx + s * half, cy], ball, STEEL, { spec: 0.6, shininess: 36, layer: 3 }, 'a ball');
	// the radius a, straight up from the centre, and its name
	S.path([[cx, cy], [cx, cy - A + GAP_EDGE / 2]], { color: INK, width: RADIUS_LINE, layer: 2, cap: 'butt', what: 'the radius' });
	S.raw(`<circle cx="${n2(cx)}" cy="${n2(cy)}" r="0.8" fill="${INK}"/>`, 2);
	S.mark([[cx, cy]], 0.8, 'the centre');
	L.push(await S.clear('a', cx + RADIUS_LINE / 2 + LABEL_GAP + 0.3, cy - A * 0.52, 0, 0.5, [1, 0]));
	check(L[L.length - 1].box.r < cx + Math.sqrt(A * A - (A * 0.75) ** 2) && L[L.length - 1].box.b < cy - ball - LABEL_GAP, 'the name a is not in the gap');

	// ---- (b): the share within r
	// the axis up stands a little left of r = a, so that the curve, nearly upright there, does not run along it
	const k = AXIS_AIR / PW, X0 = (1 - 10 * k) / (1 - k);      // (1 - X0) / (10 - X0) = AXIS_AIR / PW
	const P = new Plot({ left: cx + OUT + GAP_AB, top: cy - OUT, w: PW, h: PH, x0: X0, x1: 10, y0: 0, y1: 1 });
	check(Math.abs(P.X(1) - P.left - AXIS_AIR) < 1e-9, `the axis up is ${P.X(1) - P.left} points from r = a`);
	L.push(...await xAxis(S, P, { ticks: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], fmt: (t) => String(t), what: 'the axis across' }));
	const yl = await yAxis(S, P, { ticks: [0, 0.5, 1], fmt: (t) => (t === 0 ? '0' : `${t * 100}\\%`), what: 'the axis up' });
	L.push(...yl);
	const xTitle = await placed('r/a', P.X(5.5), P.bottom + TICK + NUM + 9.5, 0.5, 0, DIM);
	L.push(xTitle);
	const lb = await placed('\\text{(b)}', Math.min(...yl.map((l) => l.box.l)), letterY, 0, 1, INK);
	L.push(lb);
	L.push(await placed('\\text{share of the variance within } r', lb.box.r + 5, letterY, 0, 1, DIM));
	check(P.top - letterY === ROW && P.bottom === cy + OUT, 'the plot is not level with the gas');
	const pts = Array.from({ length: 721 }, (_, i) => { const r = 1 + (9 * i) / 720; return P.at(r, within(r)); });
	S.path(pts, { color: MATTER, width: CURVE_W, layer: 2, cap: 'butt', what: 'the share' });
	const dot = (r, what) => { const q = P.at(r, within(r)); S.raw(`<circle cx="${n2(q[0])}" cy="${n2(q[1])}" r="${DOT}" fill="${MATTER}"/>`, 3); S.mark([q], DOT, what); return q; };
	const q2 = dot(2, 'the dot at 2a'), q10 = dot(10, 'the dot at 10a');
	const pc = (v) => `${(100 * v).toFixed(1)}\\%`;
	check(pc(within(2)) === '87.5\\%' && pc(within(10)) === '99.9\\%' && within(2) === nums.shares.two && within(10) === nums.shares.ten, 'the dots\' numbers');
	L.push(await S.clear(pc(within(2)), q2[0] + DOT + LABEL_GAP, q2[1] + DOT + 1, 0, 0, [1, 0.4]));
	L.push(await S.clear(pc(within(10)), q10[0], q10[1] + DOT + LABEL_GAP + 0.4, 1, 0, [0, 1]));

	S.checkAll(L);
	window[name + '-numbers'] = nums;
	return finish(S, L, [285, 345]);
}
