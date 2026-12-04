<script lang="ts">
	/**
	 * Chapter 10.4's gas round a pixel, in the chapter's letters. A ladder of five bars on one scale of powers of ten,
	 * 10⁻³³ to 10⁻⁶, each a tide in s⁻² read for one second: the tide 2GM/r³ of a person of M = 70 kg at the distance r,
	 * in the ink; the gas's gravitational jitter σ_ℰ and its kicks on the two 1 g gold spheres ξ = 1 cm apart,
	 * 2√(βk_BT)/mξ in the tutorial's two-sided convention, in the matter colour; and the instrument's own floors, the
	 * gradiometer's 2 × 10⁻¹¹ and the quantum limit of the two grams, 9.2 × 10⁻¹⁴, in the observer's colour. A dashed
	 * line carries the person's tide down across the other bars. The kicks follow Stokes's law or Epstein's, and
	 * between the two an interpolation, drawn with a dashed outline and marked approximate. Three sliders, each on a scale of powers of
	 * ten, set the pressure (10⁻¹² Pa to 1 atm), the gap a round the pixel (1 mm to 1 m) and the person's distance
	 * (0.3 m to 100 km); the figure opens in room air at 1 atm, with a 1 cm gap and the person a metre away. The
	 * arithmetic is in ./gas-noise.ts. The chapter's try box asks the predictions, so the figure answers none of them
	 * in words: it shows the live values only. Nothing moves by itself, so reduced motion changes nothing.
	 */
	import { MediaQuery } from 'svelte/reactivity';
	import { GaugeIcon, RadiusIcon, WalkingIcon } from '@hugeicons/core-free-icons';
	import Slider from '../../ui/controls/Slider.svelte';
	import Tex from '../../ui/Tex.svelte';
	import { fitText } from '../../ui/figure-text';
	import { superscript } from '../../ui/format';
	import {
		DISTANCE,
		GAP,
		LAW_WORDS,
		MASSES,
		OPENING,
		PERSON,
		PRESSURE,
		RADIUS,
		SPAN,
		kept,
		lengthWords,
		numTex,
		numText,
		place,
		pressureTex,
		pressureText,
		reading,
		stepped,
		ticks,
		type Range
	} from './gas-noise';

	const uid = $props.id();

	// --- the settings, each as log₁₀ ------------------------------------------------------------------------------
	let logP = $state(OPENING.p);
	let logA = $state(OPENING.a);
	let logR = $state(OPENING.r);

	const setP = (v: number) => (logP = kept(v, PRESSURE));
	const setA = (v: number) => (logA = kept(v, GAP));
	const setR = (v: number) => (logR = kept(v, DISTANCE));

	/** The arrow keys step a slider a tenth of a power of ten, with Shift or the Page keys a whole one. */
	function sliderKeys(get: () => number, set: (v: number) => void, range: Range) {
		return (e: KeyboardEvent) => {
			if (!(e.target instanceof HTMLInputElement) || e.target.type !== 'range') return;
			const next = stepped(get(), e.key, e.shiftKey, range);
			if (next === undefined) return;
			e.preventDefault();
			set(next);
		};
	}

	// --- the numbers ------------------------------------------------------------------------------------------------
	const g = $derived(reading(10 ** logP, 10 ** logA, 10 ** logR));
	const law = $derived(g.drag.law);
	const approximate = $derived(law === 'between');
	const gap = $derived(lengthWords(g.a));
	const distance = $derived(lengthWords(g.r));
	const ell = $derived(lengthWords(g.drag.ell));

	// --- the ladder -------------------------------------------------------------------------------------------------
	const phone = new MediaQuery('max-width: 560px', false);
	/** Drawing units in one CSS pixel. */
	let u = $state(1);
	const f1 = (n: number) => n.toFixed(1);

	const W = $derived(phone.current ? 360 : 640);
	const L = 4;
	const R = $derived(W - 4);
	/** A power of ten's place across the ladder. */
	const X = (e: number) => L + ((e - SPAN.lo) / (SPAN.hi - SPAN.lo)) * (R - L);

	/** A bar's thickness, the gap between the groups, in CSS pixels. */
	const BAR = 9;
	const GROUP_GAP = 9;

	type Kind = 'person' | 'gas' | 'instrument';
	/** Words, with the letters of the mathematics marked: italic, or the calligraphic subscript of σ_ℰ. */
	type Words = { t: string; as?: 'it' | 'cal-sub' }[];
	interface Row {
		id: 'person' | 'pull' | 'kicks' | 'gradiometer' | 'quantum';
		kind: Kind;
		/** The row's name on a wide screen and on a phone. */
		wide: Words;
		narrow: Words;
		value: number;
		text: string;
		/** A line under the bar, if any. */
		under?: string;
	}

	const UNIT = 's⁻²';
	const SIGMA: Words = [
		{ t: 'σ', as: 'it' },
		{ t: 'E', as: 'cal-sub' }
	];

	const list = $derived<Row[]>([
		{
			id: 'person',
			kind: 'person',
			wide: [
				{ t: 'the person’s tide, 2' },
				{ t: 'GM', as: 'it' },
				{ t: '/' },
				{ t: 'r', as: 'it' },
				{ t: '³' }
			],
			narrow: [{ t: 'the person’s tide' }],
			value: g.person,
			text: `${numText(g.person)} ${UNIT}`
		},
		{
			id: 'pull',
			kind: 'gas',
			wide: [{ t: 'the gas’s gravitational jitter ' }, ...SIGMA],
			narrow: [{ t: 'the gas’s jitter ' }, ...SIGMA],
			value: g.pull,
			text: `${numText(g.pull)} ${UNIT}`
		},
		{
			id: 'kicks',
			kind: 'gas',
			wide: [{ t: 'the kicks on the two grams' }],
			narrow: [{ t: 'the kicks' }],
			value: g.kicks,
			text: `${approximate ? '≈ ' : ''}${numText(g.kicks)} ${UNIT}`,
			under: LAW_WORDS[law]
		},
		{
			id: 'gradiometer',
			kind: 'instrument',
			wide: [{ t: 'the gradiometer, 0.02 E' }],
			narrow: [{ t: 'the gradiometer' }],
			value: g.gradiometer,
			text: `${numText(g.gradiometer, 1)} ${UNIT}`
		},
		{
			id: 'quantum',
			kind: 'instrument',
			wide: [{ t: 'the quantum limit of the two grams' }],
			narrow: [{ t: 'the quantum limit' }],
			value: g.quantum,
			text: `${numText(g.quantum)} ${UNIT}`
		}
	]);

	/** Each row: its words' baseline, its bar, the line under it if any, and where the bar ends. */
	const rows = $derived.by(() => {
		let y = 2 * u;
		return list.map((row, i) => {
			if (i > 0 && row.kind !== list[i - 1].kind) y += GROUP_GAP * u;
			const label = y + 11 * u;
			const bar = y + 16 * u;
			const underY = bar + (BAR + 11) * u;
			y = bar + (BAR + (row.under ? 18 : 8)) * u;
			return { ...row, label, bar, underY, end: X(place(row.value)), bottom: y };
		});
	});

	const axisY = $derived(rows[rows.length - 1].bottom + 4 * u);
	const H = $derived(axisY + 36 * u);
	const powers = Array.from({ length: SPAN.hi - SPAN.lo + 1 }, (_, i) => SPAN.lo + i);
	const named = $derived(ticks(phone.current ? 6 : 3));
	const tickLabel = (e: number) => `10${superscript(e)}`;
	const anchor = (e: number) => (e === SPAN.lo ? 'start' : e === SPAN.hi ? 'end' : 'middle');

	/** The person's tide, carried down across the other bars. */
	const personX = $derived(rows[0].end);

	// --- the words for screen readers -----------------------------------------------------------------------------
	const spoken = (s: string) => s.replace(/s⁻²/u, 'per second squared');
	const description = $derived(
		`A ladder of five bars on one scale of powers of ten, from 10⁻³³ to 10⁻⁶ per second squared, each a tide read for one second. ` +
			`The tide of a person of ${PERSON.M} kg at ${distance.text}: ${spoken(rows[0].text)}. ` +
			`The gas at ${pressureText(g.p)}, with a gap of ${gap.text} round the pixel: its gravitational jitter, sigma E, ${spoken(rows[1].text)}; ` +
			`its kicks on the two grams, ${spoken(rows[2].text)}, ${LAW_WORDS[law]}. ` +
			`The gradiometer, ${spoken(rows[3].text)}, and the quantum limit of the two grams, ${spoken(rows[4].text)}. ` +
			`A dashed line carries the person’s tide down across the other bars.`
	);

	// --- the readouts, in the chapter's letters and colours ------------------------------------------------------
	const matter = (x: string) => `\\htmlClass{q-matter}{${x}}`;
	const M = matter('M');
	const m = matter('m');
	const m0 = matter('m_0');
	const n = matter('n');
	const p = matter('p');
	const eta = matter('\\eta');
	const Rb = 'R_{\\rm b}';

	const nTex = $derived([`${n} = ${p}/k_BT`, `= ${numTex(g.n)}\\,\\mathrm{m^{-3}}`]);
	const ellTex = $derived([`\\ell = k_BT/\\sqrt2\\pi d^2${p}`, `= ${ell.tex}`]);
	const knudsenTex = $derived(`\\ell/${Rb} = ${numTex(g.drag.knudsen)}`);
	const pullTex = $derived([
		`\\sigma_{\\mathcal{E}} = G${m0}\\sqrt{16\\pi ${n}/15a^3}`,
		`= ${numTex(g.pull)}\\,\\mathrm{s^{-2}}`
	]);
	const stokesTex = $derived([
		`\\beta_{\\rm Stokes} = 6\\pi${eta}${Rb}`,
		`= ${numTex(g.drag.stokes)}\\,\\mathrm{kg\\,s^{-1}}`
	]);
	const epsteinTex = $derived([
		`\\beta_{\\rm Epstein} = \\tfrac{4\\pi}{3}${Rb}^2${p}`,
		`\\sqrt{8${m0}/\\pi k_BT}\\,(1 + \\tfrac{\\pi}{8})`,
		`= ${numTex(g.drag.epstein)}\\,\\mathrm{kg\\,s^{-1}}`
	]);
	const betaTex = $derived([
		'\\beta = (1/\\beta_{\\rm Stokes} + 1/\\beta_{\\rm Epstein})^{-1}',
		`= ${numTex(g.drag.beta)}\\,\\mathrm{kg\\,s^{-1}}`
	]);
	const kicksTex = $derived([
		`\\sqrt{S(0)} = 2\\sqrt{\\beta k_BT}/${m}\\xi`,
		`${approximate ? '\\approx' : '='} ${numTex(g.kicks)}\\,\\mathrm{s^{-2}\\,Hz^{-1/2}}`
	]);
	const personTex = $derived([`2G${M}/r^3`, `= ${numTex(g.person)}\\,\\mathrm{s^{-2}}`]);
	const times = (x: number) => `${numText(x)} times the person’s tide`;
</script>

{#snippet eq(parts: string[])}<span class="eq"
		>{#each parts as part, i (i)}<Tex
				math={i && /^(=|\\approx)/.test(part) ? `{}${part}` : part}
				trust
			/>{/each}</span
	>{/snippet}

<div class="gas-noise">
	<div class="stage">
		<p class="heading">
			What a pixel of two grams in a gas reads against what hides it, on one scale of powers of ten
		</p>
		<svg
			viewBox="0 0 {W} {f1(H)}"
			role="img"
			aria-label={description}
			{@attach fitText((value) => (u = value))}
		>
			<!-- the powers of ten, faintly, behind the bars -->
			{#each named as e (e)}
				<line class="grid" x1={f1(X(e))} x2={f1(X(e))} y1={0} y2={f1(axisY)} />
			{/each}

			<!-- the bars, then the person's tide carried down across them, then the words over both -->
			{#each rows as row (row.id)}
				<rect
					class={['bar', row.kind, { approximate: row.id === 'kicks' && approximate }]}
					x={L}
					y={f1(row.bar)}
					width={f1(Math.max(row.end - L, 1.5 * u))}
					height={f1(BAR * u)}
					rx={f1(1.5 * u)}
				/>
			{/each}

			<line
				class="person-line"
				x1={f1(personX)}
				x2={f1(personX)}
				y1={f1(rows[0].bar + BAR * u)}
				y2={f1(axisY)}
			/>

			{#each rows as row (row.id)}
				<text class="name" x={L} y={f1(row.label)}
					>{#each phone.current ? row.narrow : row.wide as w, i (i)}<tspan
							class={w.as}
							dy={w.as === 'cal-sub' ? f1(2.5 * u) : undefined}>{w.t}</tspan
						>{/each}</text
				>
				<text class="value" x={R} y={f1(row.label)}>{row.text}</text>
				{#if row.under}
					<text class={['law', { approximate }]} x={L} y={f1(row.underY)}>{row.under}</text>
				{/if}
			{/each}

			<!-- the scale -->
			<line class="axis" x1={L} x2={R} y1={f1(axisY)} y2={f1(axisY)} />
			{#each powers as e (e)}
				{@const long = named.includes(e)}
				<line
					class="tick"
					x1={f1(X(e))}
					x2={f1(X(e))}
					y1={f1(axisY)}
					y2={f1(axisY + (long ? 5 : 2.5) * u)}
				/>
			{/each}
			{#each named as e (e)}
				<text class="num" x={f1(X(e))} y={f1(axisY + 16 * u)} text-anchor={anchor(e)}
					>{tickLabel(e)}</text
				>
			{/each}
			<text class="axis-name" x={R} y={f1(axisY + 31 * u)}>tides in s⁻², read for one second</text>
		</svg>

		<ul class="legend" aria-hidden="true">
			<li><span class="swatch person-key"></span>the person, 70 kg</li>
			<li><span class="swatch gas-key"></span>the gas</li>
			<li><span class="swatch instrument-key"></span>the instrument’s own floor</li>
			<li><span class="swatch line-key"></span>the person’s tide, carried down</li>
			{#if approximate}
				<li><span class="swatch approximate-key"></span>approximate</li>
			{/if}
		</ul>
	</div>

	<div class="bar-controls">
		<div class="sliders">
			<div
				class="slot"
				onkeydowncapture={sliderKeys(() => logP, setP, PRESSURE)}
				role="presentation"
			>
				<Slider
					id="{uid}-pressure"
					label="Pressure, p"
					icon={GaugeIcon}
					min={PRESSURE.min}
					max={PRESSURE.max}
					step={PRESSURE.step}
					bind:value={() => logP, setP}
					readout="p = {pressureText(g.p)}"
					ends={['10⁻¹² Pa', '1 atm']}
					marks={[
						{ at: -12, label: '10⁻¹² Pa' },
						{ at: -9, label: '10⁻⁹ Pa, an ultra-high vacuum' },
						{ at: -6, label: '10⁻⁶ Pa, a high vacuum' },
						{ at: -3, label: '10⁻³ Pa' },
						{ at: PRESSURE.max, label: '1 atm, room air, as the figure opens' }
					]}
					marksHint="logarithmic, from 10⁻¹² Pa to 1 atm"
				/>
			</div>
			<div class="slot" onkeydowncapture={sliderKeys(() => logA, setA, GAP)} role="presentation">
				<Slider
					id="{uid}-gap"
					label="Gap, a"
					icon={RadiusIcon}
					min={GAP.min}
					max={GAP.max}
					step={GAP.step}
					bind:value={() => logA, setA}
					readout="a = {gap.text}"
					ends={['1 mm', '1 m']}
					marks={[
						{ at: -3, label: '1 mm' },
						{ at: -2, label: '1 cm, as the figure opens' },
						{ at: -1, label: '10 cm' },
						{ at: 0, label: '1 m' }
					]}
					marksHint="logarithmic, from 1 mm to 1 m: no gas within a of the pixel"
				/>
			</div>
			<div
				class="slot"
				onkeydowncapture={sliderKeys(() => logR, setR, DISTANCE)}
				role="presentation"
			>
				<Slider
					id="{uid}-distance"
					label="Distance, r"
					icon={WalkingIcon}
					min={DISTANCE.min}
					max={DISTANCE.max}
					step={DISTANCE.step}
					bind:value={() => logR, setR}
					readout="r = {distance.text}"
					ends={['0.3 m', '100 km']}
					marks={[
						{ at: 0, label: '1 m, as the figure opens' },
						{ at: 1, label: '10 m' },
						{ at: 3, label: '1 km' },
						{ at: 5, label: '100 km' }
					]}
					marksHint="the person’s distance, logarithmic, from 0.3 m to 100 km"
				/>
			</div>
		</div>
		<p class="hint">
			Drag the gas’s pressure, the gap round the pixel and the person’s distance, each on a scale of
			powers of ten. With the keyboard, reach each slider with Tab: the arrow keys step a tenth of a
			power of ten, with Shift or with Page Up and Page Down a whole one, and Home and End go to the
			ends.
		</p>
	</div>

	<div class="readouts">
		<dl>
			<div class="row">
				<dt>The gas, at <Tex math={pressureTex(g.p)} /></dt>
				<dd>
					{@render eq(nTex)}{@render eq(ellTex)}<span class="also"
						><Tex math={knudsenTex} /> for the spheres’ radius <Tex
							math={`${Rb} = ${(RADIUS * 1e3).toFixed(2)}\\,\\mathrm{mm}`}
						/></span
					>
				</dd>
			</div>
			<div class="row">
				<dt>Its gravitational jitter, beyond <Tex math={`a = ${gap.tex}`} /></dt>
				<dd>{@render eq(pullTex)}<span class="also">{times(g.pull / g.person)}</span></dd>
			</div>
			<div class="row">
				<dt>Its drag on one sphere</dt>
				<dd>
					{@render eq(stokesTex)}{@render eq(epsteinTex)}{@render eq(betaTex)}<span
						class={['also', { flag: approximate }]}>{LAW_WORDS[law]}</span
					>
				</dd>
			</div>
			<div class="row">
				<dt>The kicks on the two grams</dt>
				<dd>{@render eq(kicksTex)}<span class="also">{times(g.kicks / g.person)}</span></dd>
			</div>
			<div class="row">
				<dt>The person, at <Tex math={`r = ${distance.tex}`} /></dt>
				<dd>
					{@render eq(personTex)}<span class="also"
						>for <Tex math={`${M} = ${PERSON.M}\\,\\mathrm{kg}`} trust /></span
					>
				</dd>
			</div>
		</dl>
	</div>

	<p class="note">
		The gas is ideal, air at 20 °C (293.15 K), its molecules of <Tex
			math={`${m0} = 28.97\\,\\mathrm{u}`}
			trust
		/> placed at random, with none within <Tex math="a" /> of the pixel; <Tex
			math={'\\sigma_{\\mathcal{E}}'}
		/> is the standard deviation of one diagonal entry of the tide (Campbell’s theorem), which bounds
		its noise in any band. The pixel is two free gold spheres of <Tex
			math={`${m} = ${MASSES.m * 1e3}\\,\\mathrm{g}`}
			trust
		/> (radius <Tex math={`${Rb} = ${(RADIUS * 1e3).toFixed(2)}\\,\\mathrm{mm}`} />, <Tex
			math={'19\\,300\\,\\mathrm{kg\\,m^{-3}}'}
		/>), <Tex math={`\\xi = ${MASSES.xi * 100}\\,\\mathrm{cm}`} /> apart, each kicked on its own with
		the two-sided force spectrum <Tex math="S_F = 2\beta k_BT" /> of sections 3.2 and 4.6 (a data sheet’s
		one-sided number is <Tex math="\sqrt2" /> times larger), with <Tex
			math={`${eta} = 1.81\\times10^{-5}\\,\\mathrm{Pa\\,s}`}
			trust
		/> and the molecules’ diameter <Tex math={'d = 3.7\\times10^{-10}\\,\\mathrm{m}'} />. Stokes’s
		law holds where <Tex math={`\\ell < ${Rb}/100`} />, Epstein’s where <Tex
			math={`\\ell > 10${Rb}`}
		/>; the figure takes <Tex
			math={'1/\\beta = 1/\\beta_{\\rm Stokes} + 1/\\beta_{\\rm Epstein}'}
		/> throughout, which is within 3 per cent of the law named outside that band and only approximate
		inside it. The kicks’ <Tex math={'\\sqrt{S(0)}'} />, per <Tex math={'\\sqrt{\\mathrm{Hz}}'} />,
		is the noise in the tide after one second of averaging; the gradiometer’s 0.02 E and the quantum
		limit of the two grams, <Tex math={'2\\sqrt2\\,\\sigma_{\\rm SQL}/\\xi\\tau^2'} /> with <Tex
			math={`\\sigma_{\\rm SQL} = \\sqrt{\\hbar\\tau/${m}}`}
			trust
		/> and <Tex math={'\\tau = 1\\,\\mathrm{s}'} />, are for one second too. A housing close round
		the spheres adds to the kicks, and real air’s wind and weather add far more to the jitter.
	</p>
</div>

<style>
	.gas-noise {
		font-family: var(--font-sans);
		border: 1px solid var(--line);
		border-radius: 12px;
		overflow: hidden;
		text-align: left;
		color: var(--text);
	}

	/* --- the ladder ------------------------------------------------------------------------- */

	.stage {
		padding: 0.6rem 0.9rem 0.7rem;
		background: radial-gradient(circle at 50% 40%, var(--bg-raised) 0%, var(--bg-sunken) 85%);
	}

	.heading {
		margin: 0 0 0.45rem;
		font-size: 0.8rem;
		font-weight: 500;
		line-height: 1.4;
		color: var(--text-dim);
		text-wrap: pretty;
	}

	svg {
		display: block;
		width: 100%;
		max-width: 46rem;
		height: auto;
		margin: 0 auto;
		overflow: visible;
		user-select: none;
		-webkit-user-select: none;
	}

	text {
		font-family: var(--font-sans);
		pointer-events: none;
	}

	/* words over the lines keep a halo of the ground */
	.name,
	.value,
	.law {
		paint-order: stroke;
		stroke: var(--bg-sunken);
		stroke-width: calc(3px * var(--u, 1));
		stroke-linejoin: round;
	}

	.name {
		fill: var(--text);
		font-size: calc(11px * var(--u, 1));
	}

	.value {
		fill: var(--text);
		font-size: calc(11px * var(--u, 1));
		font-weight: 500;
		font-variant-numeric: tabular-nums;
		text-anchor: end;
	}

	/* letters of the mathematics in KaTeX's own face, as in the readouts */
	.it {
		font-family: KaTeX_Math, var(--font-serif);
		font-style: italic;
		font-size: 1.1em;
	}

	/* the tide's letter, ℰ, as KaTeX draws \mathcal{E}, a subscript */
	.cal-sub {
		font-family: KaTeX_Caligraphic, var(--font-serif);
		font-size: 0.8em;
	}

	.law {
		fill: var(--text-dim);
		font-size: calc(10px * var(--u, 1));
	}

	.law.approximate {
		fill: var(--text);
		font-style: italic;
	}

	.grid {
		stroke: color-mix(in srgb, var(--text) 7%, transparent);
		stroke-width: calc(1px * var(--u, 1));
	}

	/* the person in the ink, the gas in the matter colour, the instrument's floors in the observer's */
	.bar {
		stroke-width: calc(1px * var(--u, 1));
	}

	.bar.person {
		fill: color-mix(in srgb, var(--text) 80%, transparent);
		stroke: var(--text);
	}

	.bar.gas {
		fill: color-mix(in srgb, var(--q-matter) 50%, transparent);
		stroke: var(--q-matter);
	}

	.bar.instrument {
		fill: color-mix(in srgb, var(--q-obs) 50%, transparent);
		stroke: var(--q-obs);
	}

	.bar.approximate {
		fill: color-mix(in srgb, var(--q-matter) 18%, transparent);
		stroke-dasharray: calc(3px * var(--u, 1)) calc(2px * var(--u, 1));
	}

	.person-line {
		stroke: color-mix(in srgb, var(--text) 68%, transparent);
		stroke-width: calc(1.2px * var(--u, 1));
		stroke-dasharray: calc(5px * var(--u, 1)) calc(3px * var(--u, 1));
	}

	.axis {
		stroke: color-mix(in srgb, var(--text) 55%, transparent);
		stroke-width: calc(1.1px * var(--u, 1));
	}

	.tick {
		stroke: color-mix(in srgb, var(--text) 42%, transparent);
		stroke-width: calc(1px * var(--u, 1));
	}

	.num {
		fill: var(--text-dim);
		font-size: calc(10.5px * var(--u, 1));
		font-variant-numeric: tabular-nums;
	}

	.axis-name {
		fill: var(--text-faint);
		font-size: calc(10.5px * var(--u, 1));
		text-anchor: end;
	}

	/* --- the legend -------------------------------------------------------------------------- */

	.legend {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 0.25rem 1rem;
		margin: 0.45rem 0.2rem 0;
		padding: 0;
		list-style: none;
		font-size: 0.72rem;
		line-height: 1.3;
		color: var(--text-dim);
	}

	.legend li {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
	}

	.swatch {
		flex: none;
		display: inline-block;
		width: 1.1rem;
		height: 0.55rem;
		border-radius: 2px;
		border: 1px solid;
	}

	.person-key {
		background: color-mix(in srgb, var(--text) 80%, transparent);
		border-color: var(--text);
	}

	.gas-key {
		background: color-mix(in srgb, var(--q-matter) 50%, transparent);
		border-color: var(--q-matter);
	}

	.instrument-key {
		background: color-mix(in srgb, var(--q-obs) 50%, transparent);
		border-color: var(--q-obs);
	}

	.approximate-key {
		background: color-mix(in srgb, var(--q-matter) 18%, transparent);
		border: 1px dashed var(--q-matter);
	}

	.line-key {
		height: 0;
		border: 0;
		border-radius: 0;
		border-top: 1.3px dashed color-mix(in srgb, var(--text) 68%, transparent);
	}

	/* --- the controls and the numbers ------------------------------------------------------- */

	.bar-controls {
		display: grid;
		gap: 0.7rem;
		padding: 0.7rem 0.9rem 0.8rem;
		border-top: 1px solid var(--line);
		background: var(--bg-raised);
	}

	.sliders {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 0.7rem 1.2rem;
	}

	.slot {
		min-width: 0;
	}

	.hint {
		margin: 0;
		font: 400 0.78rem/1.35 var(--font-sans);
		color: var(--text-dim);
		text-wrap: pretty;
	}

	.readouts {
		padding: 0.75rem 0.9rem 0.85rem;
		border-top: 1px solid var(--line);
		font-size: 0.8rem;
		line-height: 1.4;
	}

	/* the chapter's own lists of definitions are styled for the text: these keep their own */
	.readouts dl {
		margin: 0;
		display: grid;
		gap: 0.5rem;
	}

	.row {
		display: grid;
		grid-template-columns: 11rem minmax(0, 1fr);
		gap: 0.2rem 0.8rem;
		align-items: baseline;
	}

	.readouts dt {
		font-weight: 500;
		color: var(--text-dim);
	}

	.readouts dd {
		margin: 0;
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 0.15rem 0.8rem;
		font-variant-numeric: tabular-nums;
		min-width: 0;
	}

	/* a formula in pieces breaks between them, never inside one */
	.eq {
		display: inline-flex;
		flex-wrap: wrap;
		align-items: baseline;
		column-gap: 0.3em;
		min-width: 0;
		max-width: 100%;
	}

	/* sentences keep the font's own figures */
	.also {
		color: var(--text-dim);
		text-wrap: pretty;
		font-variant-numeric: normal;
	}

	.also.flag {
		color: var(--text);
		font-style: italic;
	}

	.note {
		margin: 0;
		padding: 0.7rem 0.9rem 0.85rem;
		border-top: 1px solid var(--line);
		color: var(--text-faint);
		font-size: 0.72rem;
		line-height: 1.45;
		text-wrap: pretty;
	}

	@media (max-width: 680px) {
		.sliders {
			grid-template-columns: minmax(0, 1fr);
		}
	}

	@media (max-width: 560px) {
		.stage {
			padding: 0.5rem 0.5rem 0.6rem;
		}

		.row {
			grid-template-columns: minmax(0, 1fr);
			gap: 0.1rem;
		}
	}
</style>
