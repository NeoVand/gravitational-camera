// The tutorial, section 7.5 (tutorial/geometry/gravitomagnetism.md), its overview of the two parts of the tide, in the
// section on the name: one place beside one mass, read two ways. Two panels of one scene, the stone mass to the left of
// a ring of radius R round the pixel, on the line to the mass:
//  (a) "E stretches, xi'' = -E xi": the mass at rest; section 7.3's ball beside a mass (the dashed circle, the solid
//      ellipse stretched along the line to the mass and squeezed across it, orange crescents at its ends and blue ones
//      at its top and bottom, twelve free balls as ink dots on it) with a thirteenth ball at the centre, and at each of
//      the twelve an ink arrow -E xi, the ball's acceleration relative to the centre (the paper's fig:tidal), and the
//      separation xi drawn to one ball.
//  (b) "B twists, delta Omega = B xi / c": the mass moving up the page with velocity v; thirteen gyroscopes (a disc on
//      an axle, axles parallel, seen a little from above, as in tut-magnetic-crossing), one at the centre. Each of the
//      twelve shows its axle a moment later, tilted and dashed in the curvature's colour, by an angle proportional to
//      its rate delta Omega_z = (B xi)_z / c relative to the central one, with a curved arrow in that colour from the
//      upright axle's tip to the tilted one (tut-magnetic-crossing's convention: from tip to tip the arrow reads as the
//      axle turning, not the disc spinning); the separation xi drawn to one gyroscope.
// The longer statements (what the arrows are, Newton's limit, the ratio |B|/|E|) are the caption's, not the drawing's.
// The site stacks the panels, (a) over (b), so that the labels stay readable on a phone; the printed book (figureLayout
// 'book') sets them side by side with a hairline between them, as tut-magnetic-crossing.
//
// Exact, and asserted below (the 7.5 library's functions, as design/outreach/e-and-b): E beside a mass at rest,
// (G M / r^3) diag(-2, 1, 1) along the line, from electricPoint, equal to d_i d_j Phi by finite differences; the balls
// at (1 - EPS E / |E|) xi on the ellipse (section 7.3's EPS); the arrows' directions and their common scale (2 : 1 along
// and across); B from magneticPoint for n toward the mass (to the left) and v up the page, (3 G M v / c r^3)(xz + zx),
// the same with the mass on the right; the turns: about z only, proportional to xi_x, anticlockwise on the far side,
// clockwise on the near side, none at top and bottom, none for a separation along v; both tables symmetric and
// trace-free; |B|/|E| = sqrt 3 v_perp / c and the person's 8.1 x 10^-9 (the library's chapter, which also checks B
// against the flow rule); in a plane wave |B| = |E| and B = E turned by 45 degrees, with R_i0j0 = R_0i0j (tut-linear-lib's
// riemann). Exaggerated: the stretch (EPS), the arrows' scale, the turns drawn (65 degrees at most). Schematic: the sizes
// and distances. Pictorial: the stone (sprites/hair/ball.png, as tut-magnetic-crossing).
import { Sheet, ORIGIN, finish, checker, placed, boxOf, near, n2, SIZE, LABEL_GAP, VEC, VEC_HEAD, HAIR } from './tut-pot-lib.js';
import { tex, INK, DIM, FAINT, RULE, sprite } from '../lib.js';
import { picture, circle as circlePath } from '../stone.js';
import { STONE_INK } from './tut-orb-lib.js';
import { RING, UNDISTURBED, UNDISTURBED_W, PUSH, PUSH_HEAD, TAIL } from './tut-five-lib.js';
import { turning } from './tut-flow-lib.js';
import { EPS, shape, BESIDE } from './tut-einstein-lib.js';
import { chapter, palette, CURV, magneticPoint, electricPoint, apply, frob, G, C, PERSON, PERSON_R, WALK } from './tut-gravitomag-lib.js';
import { riemann } from './tut-linear-lib.js';

const name = 'tut-stretch-and-twist';
const check = checker(name);
const BOOK = globalThis.figureLayout === 'book';
const DEG = Math.PI / 180;

const R = 46;                              // the ring's undisturbed radius, points (schematic)
const DIST = 101;                          // the ring's centre to the mass's
const RS = 15;                             // the stone's radius (tut-magnetic-crossing's)
const DOT_R = 1.25;                        // a free ball (tut-magnetic-crossing's)
const REACH = 7;                           // (a): an arrow's length per unit of |E xi| / (G M / r^3), xi a unit vector
const ASIDE = 1.1;                         // (a): tidal.js's offset of an arrow off the ring where it runs along it
const HALO = 0.7;                          // (a): the dashed circle is cut this far either side of an arrow crossing it
const V_LEN = 30;                          // (b): the velocity's arrow
const AXLE = 9.6, AXLE_W = 0.7;            // (b): half an axle, its stroke
const DISC = [6.2, 2];                   // (b): a disc's half-axes, across and along its axle
const DISC_LINE = 0.45;
const TURN_GAP = 2.6;                      // a curved arrow's radius beyond the axle's tip
const TILT_MAX = 65 * DEG;                 // the largest tilt drawn
const LATER_DASH = [1.6, 1.1];             // the axle a moment later (tut-magnetic-crossing's)
const TURN_W = 0.7, TURN_HEAD = 3.6;
const XI_W = 0.5, XI_HEAD = 3, XI_GAP = 1.2;   // the separation's arrow, in the dim ink
const XI_AT = 2;                           // ... drawn to the ball and the gyroscope at 60 degrees
const ROW = 8;                             // the bottom of a title's ink to the top of its drawing's
const GAP = 16;                            // between the stacked panels
const STEP = 236;                          // the book: panel (b)'s left edge right of panel (a)'s
const ORANGE = '#f3dfcb', BLUE = '#dce7f3';    // the accents' faint tints: the stretch and the squeeze (7.3's)

// ---- the physics, asserted --------------------------------------------------------------------------------------------
const I3 = [0, 1, 2];
const eps3 = (i, j, k) => ((i - j) * (j - k) * (k - i)) / 2;
const sym = (T, s) => I3.every((i) => I3.every((j) => Math.abs(T[i][j] - T[j][i]) <= s));
const trace = (T) => T[0][0] + T[1][1] + T[2][2];
const same = (A, B, tol) => I3.every((i) => I3.every((j) => Math.abs(A[i][j] - B[i][j]) <= tol));

function physics(nums) {
	const n = [-1, 0, 0], v = [0, 1, 0];                        // from the pixel toward the mass (on the left); its velocity
	// (a) the tide of the mass at rest, in units of G M / r^3, and d_i d_j Phi by central differences
	const E = electricPoint(1 / G, n, 1);
	check(same(E, [[-2, 0, 0], [0, 1, 0], [0, 0, 1]], 1e-12) && sym(E, 1e-12) && Math.abs(trace(E)) < 1e-12, `E beside the mass: ${E}`);
	{
		const Phi = (x) => -1 / Math.hypot(x[0] - n[0], x[1] - n[1], x[2] - n[2]), h = 1e-3;
		const at = (i, a, j, b) => Phi(I3.map((q) => (q === i ? a : 0) + (q === j ? b : 0)));
		const dd = (i, j) => (at(i, h, j, h) - at(i, h, j, -h) - at(i, -h, j, h) + at(i, -h, j, -h)) / (4 * h * h);
		check(I3.every((i) => I3.every((j) => Math.abs(dd(i, j) - E[i][j]) < 1e-5)), 'E is not the second derivative of the potential');
	}
	const push = (t) => apply(E, [Math.cos(t), Math.sin(t), 0]).map((a) => -a);
	check(same([push(0), push(Math.PI / 2), push(Math.PI)], [[2, 0, 0], [0, -1, 0], [-2, 0, 0]], 1e-12), 'the pushes along and across');
	// (b) the magnetic part of the mass moving with v, in units of 3 G M v / c r^3; even in n
	const unit = (B) => B.map((row) => row.map((b) => (b * C) / 3));
	const B = unit(magneticPoint(1 / G, v, n, 1));
	check(same(B, [[0, 0, 1], [0, 0, 0], [1, 0, 0]], 1e-12) && same(B, unit(magneticPoint(1 / G, v, [1, 0, 0], 1)), 1e-12), `B is not xz + zx: ${B}`);
	check(sym(B, 1e-12) && Math.abs(trace(B)) < 1e-12, 'B is not symmetric and trace-free');
	// the turn of the gyroscope at xi relative to the centre, delta Omega = B xi / c: about z only, as xi_x
	const turn = (t) => apply(B, [Math.cos(t), Math.sin(t), 0]);
	for (let k = 0; k < 12; k++) {
		const t = (2 * Math.PI * k) / 12, w = turn(t);
		check(Math.abs(w[0]) + Math.abs(w[1]) < 1e-15 && near(w[2], Math.cos(t), 1e-12), `the turn at ${k}: ${w}`);
	}
	check(turn(0)[2] > 0 && turn(Math.PI)[2] < 0 && Math.abs(turn(Math.PI / 2)[2]) < 1e-15 && Math.hypot(...apply(B, v)) === 0, 'the senses of the turns');
	// |B|/|E| = sqrt 3 v_perp / c; the person's 8.1 x 10^-9 (the library's chapter checks it too)
	const ratio = frob(magneticPoint(PERSON, [0, WALK, 0], n, PERSON_R)) / frob(electricPoint(PERSON, n, PERSON_R));
	check(near(ratio, (Math.sqrt(3) * WALK) / C, 1e-12 * ratio) && ratio.toExponential(1) === '8.1e-9' && near(frob(nums.person.B) / frob(nums.person.E), ratio, 1e-20), `|B|/|E| ${ratio}`);
	// a plane wave h+ along z (x^0 = ct): E_ij = R_0i0j, B_ij = (1/2) eps_ipq R_pqj0 (each times c^2)
	{
		const A = 1e-3, k = 2;
		const h = (m, q, y) => (m === 1 && q === 1 ? 1 : m === 2 && q === 2 ? -1 : 0) * A * Math.cos(k * (y[3] - y[0]));
		for (const x of [[0.3, 0.1, -0.2, 0.9], [1.1, 0.4, 0.3, -0.35]]) {
			const Ew = I3.map((i) => I3.map((j) => riemann(h, x, 0, i + 1, 0, j + 1)));
			const Ew2 = I3.map((i) => I3.map((j) => riemann(h, x, i + 1, 0, j + 1, 0)));
			const Bw = I3.map((i) => I3.map((j) => 0.5 * I3.reduce((s, p) => s + I3.reduce((t, q) => t + eps3(i, p, q) * riemann(h, x, p + 1, q + 1, j + 1, 0), 0), 0)));
			const s = frob(Ew);
			const turned = (a) => {
				const c = Math.cos(a), sn = Math.sin(a), Rz = [[c, -sn, 0], [sn, c, 0], [0, 0, 1]];
				return I3.map((i) => I3.map((j) => I3.reduce((t, p) => t + I3.reduce((u, q) => u + Rz[i][p] * Ew[p][q] * Rz[j][q], 0), 0)));
			};
			check(s > 0.1 * k * k * A && same(Ew, Ew2, 1e-6 * s), 'the wave\'s tide');
			check(Math.abs(frob(Bw) - s) < 1e-5 * s && sym(Bw, 1e-5 * s) && (same(Bw, turned(45 * DEG), 1e-5 * s) || same(Bw, turned(-45 * DEG), 1e-5 * s)), `the wave's B ${Bw} is not E ${Ew} turned by 45 degrees`);
		}
	}
	return { push, turn };
}

export default async function () {
	const nums = chapter(check);
	await palette(check);
	const ph = physics(nums);
	const S = new Sheet(name);
	const L = [];
	const art = await sprite('/figures3d/sprites/hair/ball.png');
	const ellipse = (cx, cy, a, b) => `M${n2(cx - a)},${n2(cy)}a${n2(a)},${n2(b)} 0 1,0 ${n2(2 * a)},0a${n2(a)},${n2(b)} 0 1,0 ${n2(-2 * a)},0Z`;
	const loop = (cx, cy, a, b, m = 180) => Array.from({ length: m + 1 }, (_, i) => [cx + a * Math.cos((2 * Math.PI * i) / m), cy - b * Math.sin((2 * Math.PI * i) / m)]);
	const segs = (pts) => pts.slice(1).map((q, i) => [pts[i], q]);

	// the outline: section 7.3's, E / |E| = (-1, 1/2) along and across the line
	const E2 = shape(BESIDE);
	const [sx, sy] = [1 - EPS * E2[0], 1 - EPS * E2[1]];
	check(near(sx, 1.3, 1e-12) && near(sy, 0.85, 1e-12), `the outline ${sx}, ${sy}`);
	const reach = R * sx + DOT_R + TAIL + 2 * REACH;             // (a): the far ends of the arrows along the line
	check(DIST - RS - reach >= 8, `the stone is ${(DIST - RS - reach).toFixed(1)} pt from (a)'s arrows`);

	const x0 = ORIGIN - (BOOK ? 230 : 110), y0 = ORIGIN - 200;
	const panels = [
		{ key: 'a', title: '\\text{(a) }\\mathcal E\\text{ stretches: }\\ddot{\\boldsymbol\\xi} = -\\mathcal E\\,\\boldsymbol\\xi' },
		{ key: 'b', title: '\\text{(b) }\\mathcal B\\text{ twists: }\\delta\\boldsymbol\\Omega = \\mathcal B\\,\\boldsymbol\\xi/c' }
	];
	// each title on a baseline; under it the drawing, whose top is its highest ink above the ring's centre: (a)'s dashed
	// circle, (b)'s upright axle at the top. The book aligns the two titles' baselines and the two rings' centres.
	const titleAt = async (src, x, yb) => { const svg = await tex(src, [x, yb], SIZE, 'lB', INK); return { src, svg, box: boxOf(svg) }; };
	const tops = { a: R + UNDISTURBED_W / 2, b: R + AXLE + AXLE_W / 2 };
	const FIRST_BASE = 0.75 * SIZE;
	const bookTitles = BOOK ? await Promise.all(panels.map((p, k) => titleAt(p.title, x0 + k * STEP, y0 + FIRST_BASE))) : null;
	let y = y0, bottom = 0, right = 0;
	const drawn = [];
	for (const [k, p] of panels.entries()) {
		const xl = x0 + (BOOK ? k * STEP : 0);
		const title = BOOK ? bookTitles[k] : await titleAt(p.title, xl, y + FIRST_BASE);
		L.push(title);
		const cy = BOOK ? Math.max(...bookTitles.map((t) => t.box.b)) + ROW + Math.max(tops.a, tops.b) : title.box.b + ROW + tops[p.key];
		const mx = xl + RS, cx = mx + DIST;
		const my = cy;
		// the stone, and its name under it
		S.raw(picture(`${name}-stone${k}`, art, mx, my, RS, circlePath(mx, my, RS)) + `<path d="${circlePath(mx, my, RS)}" fill="none" stroke="${STONE_INK}" stroke-width="0.35"/>`, 1);
		S.mark([[mx, my]], RS, `panel ${p.key}'s stone`);
		L.push(await placed('M', mx, my + RS + LABEL_GAP + 0.6, 0.5, 0, INK));

		if (p.key === 'a') {
			// ---- the tints, the dashed circle (cut round the arrows), the outline, the balls and their arrows
			const both = ellipse(cx, cy, R * sx, R * sy) + circlePath(cx, cy, R);
			const inside = `${name}-in`, outside = `${name}-out`;
			S.raw(`<clipPath id="${inside}"><path d="${circlePath(cx, cy, R)}"/></clipPath>` +
				`<clipPath id="${outside}"><path clip-rule="evenodd" d="M${cx - 3 * R},${cy - 3 * R}H${cx + 3 * R}V${cy + 3 * R}H${cx - 3 * R}Z${circlePath(cx, cy, R)}"/></clipPath>` +
				`<path d="${both}" fill="${BLUE}" fill-rule="evenodd" clip-path="url(#${inside})"/>` +
				`<path d="${both}" fill="${ORANGE}" fill-rule="evenodd" clip-path="url(#${outside})"/>`, 0);
			S.raw(`<path d="${ellipse(cx, cy, R * sx, R * sy)}" fill="none" stroke="${INK}" stroke-width="${RING}"/>`, 2);
			S.mark(loop(cx, cy, R * sx, R * sy), RING / 2, '(a)\'s outline');
			const arrows = [], balls = [];
			for (let i = 0; i < 12; i++) {
				const t = (2 * Math.PI * i) / 12, a = ph.push(t);
				const q = [cx + R * (Math.cos(t) + (EPS / 2) * a[0]), cy - R * (Math.sin(t) + (EPS / 2) * a[1])];
				check(near(((q[0] - cx) / (R * sx)) ** 2 + ((q[1] - cy) / (R * sy)) ** 2, 1, 1e-12), `ball ${i} is off the outline`);
				balls.push(q);
				S.raw(`<circle cx="${n2(q[0])}" cy="${n2(q[1])}" r="${DOT_R}" fill="${INK}"/>`, 3);
				S.mark([q], DOT_R, `ball ${i}`);
				// the arrow -E xi: TAIL clear of the ball, moved off the ring where it runs along it (tidal.js)
				const u = [a[0], -a[1]].map((c) => c / Math.hypot(a[0], a[1]));
				let tan = [-R * sx * Math.sin(t), -R * sy * Math.cos(t)];
				tan = tan.map((c) => c / Math.hypot(...tan));
				let along = u[0] * tan[0] + u[1] * tan[1];
				if (along < 0) { tan = tan.map((c) => -c); along = -along; }
				const off = [u[0] * along - tan[0], u[1] * along - tan[1]], ol = Math.hypot(...off);
				const from = [q[0] + u[0] * (DOT_R + TAIL), q[1] + u[1] * (DOT_R + TAIL)];
				if (ol > 1e-9) { from[0] += (off[0] / ol) * ASIDE * along; from[1] += (off[1] / ol) * ASIDE * along; }
				const len = Math.hypot(a[0], a[1]) * REACH;
				const ar = S.arrow(from, [from[0] + u[0] * len, from[1] + u[1] * len], { color: INK, width: PUSH, head: PUSH_HEAD, layer: 4, what: `the push at ball ${i}` });
				arrows.push(ar);
			}
			check(near(arrows[0].L, 2 * arrows[3].L, 1e-9) && near(arrows[0].L, arrows[6].L, 1e-9) && arrows[0].u[0] > 0.999 && arrows[6].u[0] < -0.999 && arrows[3].u[1] > 0.999 && arrows[9].u[1] < -0.999, 'the arrows along and across');
			// the centre, and the separation xi to ball XI_AT
			S.raw(`<circle cx="${n2(cx)}" cy="${n2(cy)}" r="${DOT_R}" fill="${INK}"/>`, 3);
			S.mark([[cx, cy]], DOT_R, 'the central ball');
			const tg = balls[XI_AT], d = [tg[0] - cx, tg[1] - cy], dl = Math.hypot(...d), uu = d.map((c) => c / dl);
			const xa = [cx + uu[0] * (DOT_R + XI_GAP), cy + uu[1] * (DOT_R + XI_GAP)], xb = [tg[0] - uu[0] * (DOT_R + XI_GAP), tg[1] - uu[1] * (DOT_R + XI_GAP)];
			const xs = S.arrow(xa, xb, { color: DIM, width: XI_W, head: XI_HEAD, layer: 4, what: 'the separation in (a)' });
			L.push(await S.clear('\\boldsymbol\\xi', (xa[0] + xb[0]) / 2 - uu[1] * 5, (xa[1] + xb[1]) / 2 + uu[0] * 5, 0.5, 0.5, [-uu[1], uu[0]]));
			// the dashed circle, whole, a whole number of dashes; cut HALO either side of each arrow that crosses it
			const total = 2 * Math.PI * R, [on, off] = UNDISTURBED, m = Math.round(total / (on + off)), period = total / m;
			const cut = `${name}-cut`;
			const cutAt = (A, B, w, head) => {
				const Lg = Math.hypot(B[0] - A[0], B[1] - A[1]), hd = Math.min(head, 0.4 * Lg), u = [(B[0] - A[0]) / Lg, (B[1] - A[1]) / Lg], wv = [-u[1], u[0]], hw = 0.36 * hd;
				const base = [B[0] - u[0] * hd, B[1] - u[1] * hd];
				return `<path d="M${n2(A[0])},${n2(A[1])}L${n2(base[0])},${n2(base[1])}" stroke="#000000" stroke-width="${n2(w + 2 * HALO)}" stroke-linecap="round" fill="none"/>` +
					`<path d="M${n2(B[0])},${n2(B[1])}L${n2(base[0] + wv[0] * hw)},${n2(base[1] + wv[1] * hw)}L${n2(base[0] - wv[0] * hw)},${n2(base[1] - wv[1] * hw)}Z" fill="#000000" stroke="#000000" stroke-width="${n2(2 * HALO)}" stroke-linejoin="round"/>`;
			};
			const mask = `<mask id="${cut}" maskUnits="userSpaceOnUse" x="${n2(cx - 2 * R)}" y="${n2(cy - 2 * R)}" width="${n2(4 * R)}" height="${n2(4 * R)}"><rect x="${n2(cx - 2 * R)}" y="${n2(cy - 2 * R)}" width="${n2(4 * R)}" height="${n2(4 * R)}" fill="#ffffff"/>` +
				arrows.map((ar) => cutAt(ar.A, ar.B, PUSH, PUSH_HEAD)).join('') + cutAt(xs.A, xs.B, XI_W, XI_HEAD) + '</mask>';
			S.raw(mask + `<g mask="url(#${cut})"><path d="${circlePath(cx, cy, R)}" fill="none" stroke="${DIM}" stroke-width="${UNDISTURBED_W}" stroke-dasharray="${((on * period) / (on + off)).toFixed(3)} ${((off * period) / (on + off)).toFixed(3)}"/></g>`, 1);
			S.mark(loop(cx, cy, R, R), UNDISTURBED_W / 2, '(a)\'s dashed circle');
			check(m >= 40 && near(m * period, total, 1e-9), `the dashed circle's ${m} dashes`);
			right = Math.max(right, cx + reach);
			bottom = Math.max(bottom, cy + R + UNDISTURBED_W / 2, my + RS + 12);
		} else {
			// ---- the velocity
			const a0 = [mx, my - RS - 1.2], a1 = [mx, my - RS - 1.2 - V_LEN];
			const va = S.arrow(a0, a1, { color: INK, width: VEC, head: VEC_HEAD, layer: 3, what: 'the velocity' });
			check(va.L === V_LEN, 'the velocity\'s length');
			L.push(await placed('\\boldsymbol v', a0[0] + VEC / 2 + LABEL_GAP + 0.6, (a0[1] + a1[1]) / 2, 0, 0.5, INK));
			// ---- the gyroscopes: twelve round a central one, each with its axle a moment later and the turn between
			const gyros = [];
			const gyroscope = (gx, gy, tilt, what) => {
				const ink = [];
				S.path([[gx, gy], [gx, gy + AXLE]], { color: INK, width: AXLE_W, cap: 'round', layer: 1, what: `${what}'s axle, below` });
				S.raw(`<path d="${ellipse(gx, gy, DISC[0], DISC[1])}" fill="${FAINT}" stroke="${INK}" stroke-width="${DISC_LINE}"/>`, 2);
				const rim = loop(gx, gy, DISC[0], DISC[1]);
				S.mark(rim, DISC_LINE / 2, `${what}'s disc`);
				S.path([[gx, gy - DISC[1]], [gx, gy - AXLE]], { color: INK, width: AXLE_W, cap: 'round', layer: 3, what: `${what}'s axle, above` });
				ink.push([[gx, gy - AXLE], [gx, gy + AXLE]], ...segs(rim));
				if (Math.abs(tilt) > 1e-9) {
					// the axle a moment later, tilted by `tilt` (anticlockwise positive), dashed; the curved arrow tip to tip
					const th = Math.PI / 2 + tilt;
					// it starts 1 pt outside the disc's outline, where the tilted line leaves the ellipse
					const out = 1 / Math.hypot(Math.cos(th) / DISC[0], Math.sin(th) / DISC[1]) + DISC_LINE / 2 + 1;
					check(AXLE - out > 3, `${what}: the axle a moment later shows only ${(AXLE - out).toFixed(2)} pt`);
					const from = [gx + out * Math.cos(th), gy - out * Math.sin(th)], later = [gx + AXLE * Math.cos(th), gy - AXLE * Math.sin(th)];
					S.path([from, later], { color: CURV, width: AXLE_W, dash: LATER_DASH, cap: 'butt', layer: 3, what: `${what}'s axle a moment later` });
					const tr = turning(gx, gy, AXLE + TURN_GAP, Math.PI / 2, th, CURV, { width: TURN_W, head: TURN_HEAD });
					S.raw(tr.svg, 4);
					S.mark(tr.pts, TURN_W / 2, `${what}'s turn`);
					S.mark(tr.head, 0, `${what}'s turn's head`);
					check(tr.hd <= 0.4 * tr.len + 1e-9 && tr.len - tr.hd > 2.4, `${what}: the curved arrow is ${tr.len.toFixed(2)} pt with a head of ${tr.hd.toFixed(2)}`);
					ink.push([from, later], ...segs(tr.pts), ...segs(tr.head));
				}
				gyros.push({ what, g: [gx, gy], tilt, ink });
			};
			for (let i = 0; i < 12; i++) {
				const t = (2 * Math.PI * i) / 12;
				gyroscope(cx + R * Math.cos(t), cy - R * Math.sin(t), TILT_MAX * ph.turn(t)[2], `gyroscope ${i}`);
			}
			gyroscope(cx, cy, 0, 'the central gyroscope');
			// the separation xi, centre to gyroscope XI_AT, clear of both discs
			const t2 = (2 * Math.PI * XI_AT) / 12, uu = [Math.cos(t2), -Math.sin(t2)], clear = DISC[0] + XI_GAP;
			const xa = [cx + uu[0] * clear, cy + uu[1] * clear], xb = [cx + uu[0] * (R - clear), cy + uu[1] * (R - clear)];
			S.arrow(xa, xb, { color: DIM, width: XI_W, head: XI_HEAD, layer: 4, what: 'the separation in (b)' });
			L.push(await S.clear('\\boldsymbol\\xi', (xa[0] + xb[0]) / 2 - uu[1] * 5, (xa[1] + xb[1]) / 2 + uu[0] * 5, 0.5, 0.5, [-uu[1], uu[0]]));
			// no gyroscope's ink within 1.8 pt of another's, of the separation or of the stone
			const segDist = ([a, b], [c, d]) => {
				const pd = (q, [u, w]) => { const e = [w[0] - u[0], w[1] - u[1]], l2 = e[0] ** 2 + e[1] ** 2 || 1e-12, s = Math.max(0, Math.min(1, ((q[0] - u[0]) * e[0] + (q[1] - u[1]) * e[1]) / l2)); return Math.hypot(q[0] - u[0] - s * e[0], q[1] - u[1] - s * e[1]); };
				return Math.min(pd(a, [c, d]), pd(b, [c, d]), pd(c, [a, b]), pd(d, [a, b]));
			};
			const least = (P, Q) => Math.min(...P.flatMap((q) => Q.map((w) => segDist(q, w))));
			for (let i = 0; i < gyros.length; i++) {
				for (let j = i + 1; j < gyros.length; j++) {
					const dd = least(gyros[i].ink, gyros[j].ink);
					check(dd >= 1.8, `${gyros[i].what} is ${dd.toFixed(2)} pt from ${gyros[j].what}`);
				}
				const dx = least(gyros[i].ink, [[xa, xb]]);
				check(dx >= 1.2, `${gyros[i].what} is ${dx.toFixed(2)} pt from the separation`);
				const ds = Math.min(...gyros[i].ink.flat().map((q) => Math.hypot(q[0] - mx, q[1] - my) - RS));
				check(ds >= 8, `${gyros[i].what} is ${ds.toFixed(2)} pt from the stone`);
			}
			// the drawn senses: anticlockwise on the far side (right), clockwise on the near side, upright at top and bottom
			const by = (i) => gyros[i].tilt;
			check(by(0) > 0 && by(6) < 0 && Math.abs(by(3)) < 1e-12 && Math.abs(by(9)) < 1e-12 && near(by(0), TILT_MAX, 1e-12) && near(by(2), TILT_MAX / 2, 1e-12), 'the drawn turns');
			drawn.push(...gyros.map((g) => ({ what: g.what, tilt: g.tilt })));
			right = Math.max(right, cx + R + DISC[0] + AXLE + TURN_GAP);
			bottom = Math.max(bottom, cy + R + AXLE + AXLE_W / 2, my + RS + 12);
		}
		y = bottom + GAP;
	}
	if (BOOK) {
		const xs = x0 + (STEP + RS + DIST + reach) / 2;        // halfway between (a)'s arrows and (b)'s stone
		S.path([[xs, y0], [xs, bottom]], { color: RULE, width: HAIR, cap: 'butt', layer: 0.5, what: 'the panels\' divider' });
	}
	S.checkAll(L);
	window[name + '-numbers'] = { drawn, right };
	return finish(S, L, BOOK ? [400, 470] : [190, 300]);
}
