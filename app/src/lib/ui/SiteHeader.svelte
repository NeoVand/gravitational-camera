<script lang="ts">
	import { resolve } from '$app/paths';
	import { HugeiconsIcon } from '@hugeicons/svelte';
	import {
		BookOpen01Icon,
		Chart01Icon,
		GeologyCrustIcon,
		GithubIcon,
		Mortarboard02Icon,
		Moon02Icon,
		PlayCircleIcon,
		Sun03Icon
	} from '@hugeicons/core-free-icons';

	interface Props {
		current?: 'paper' | 'tutorial' | 'demo' | 'figures';
		/** Lay the header over a dark picture: no background, light text. */
		overlay?: boolean;
	}

	let { current, overlay = false }: Props = $props();

	function toggleTheme() {
		const root = document.documentElement;
		const now =
			root.dataset.theme ??
			(window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
		const next = now === 'light' ? 'dark' : 'light';
		root.dataset.theme = next;
		try {
			localStorage.setItem('theme', next);
		} catch {
			/* storage unavailable: the choice lasts for this page only */
		}
	}
</script>

<header class={{ overlay }}>
	<a class="brand" href={resolve('/')}>
		<HugeiconsIcon icon={GeologyCrustIcon} size={22} strokeWidth={1.5} />
		<span>Gravitational Camera</span>
	</a>
	<nav aria-label="Site">
		<a href={resolve('/paper')} aria-current={current === 'paper' ? 'page' : undefined}>
			<HugeiconsIcon icon={BookOpen01Icon} size={18} strokeWidth={1.6} />
			<span>Paper</span>
		</a>
		<a href={resolve('/tutorial')} aria-current={current === 'tutorial' ? 'page' : undefined}>
			<HugeiconsIcon icon={Mortarboard02Icon} size={18} strokeWidth={1.6} />
			<span>Tutorial</span>
		</a>
		<a href={resolve('/demo')} aria-current={current === 'demo' ? 'page' : undefined}>
			<HugeiconsIcon icon={PlayCircleIcon} size={18} strokeWidth={1.6} />
			<span>Demos</span>
		</a>
		<a href={resolve('/figures')} aria-current={current === 'figures' ? 'page' : undefined}>
			<HugeiconsIcon icon={Chart01Icon} size={18} strokeWidth={1.6} />
			<span>Figures</span>
		</a>
		<a
			href="https://github.com/NeoVand/gravitational-camera"
			aria-label="Source code on GitHub"
			title="Source code"
		>
			<HugeiconsIcon icon={GithubIcon} size={18} strokeWidth={1.6} />
		</a>
		<button type="button" onclick={toggleTheme} aria-label="Switch between light and dark">
			<span class="to-light"><HugeiconsIcon icon={Sun03Icon} size={18} strokeWidth={1.6} /></span>
			<span class="to-dark"><HugeiconsIcon icon={Moon02Icon} size={18} strokeWidth={1.6} /></span>
		</button>
	</nav>
</header>

<style>
	header {
		position: sticky;
		top: 0;
		z-index: 10;
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 1rem;
		padding: 0.6rem var(--gutter);
		background: color-mix(in srgb, var(--bg) 86%, transparent);
		backdrop-filter: blur(10px);
		border-bottom: 1px solid var(--line);
		font: 400 1rem/1 var(--font-serif);
	}

	header.overlay {
		position: absolute;
		inset: 0 0 auto 0;
		background: linear-gradient(rgb(0 0 0 / 0.55), transparent);
		backdrop-filter: none;
		border-bottom: 0;
	}

	header.overlay nav a:hover {
		background: rgb(255 255 255 / 0.1);
	}

	.brand {
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		font: 500 1.05rem/1.2 var(--font-serif);
		text-decoration: none;
		letter-spacing: -0.005em;
	}

	.brand :global(svg) {
		flex: none;
		color: var(--accent);
	}

	/* the serif sets its capitals high in the line: lower them so that they are centred on the
	   icons */
	.brand span,
	nav a span {
		position: relative;
		top: 0.08em;
	}

	nav {
		display: flex;
		align-items: center;
		gap: 0.2rem;
	}

	/* every item is one line of 18px icon height, so that they line up */
	nav a,
	nav button {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		height: 2.1rem;
		padding: 0 0.65rem;
		line-height: 1;
		border: 0;
		background: none;
		color: var(--text-dim);
		text-decoration: none;
		cursor: pointer;
	}

	nav a:hover,
	nav button:hover {
		color: var(--text);
	}

	nav a:hover span {
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 0.25em;
	}

	/* the page you are on: its words in full ink, its icon in the accent */
	nav a[aria-current='page'] {
		color: var(--text);
	}

	nav a[aria-current='page'] :global(svg) {
		color: var(--accent);
	}

	/* an icon set inline would sit on the text baseline, above the middle */
	nav :global(svg) {
		display: block;
	}

	@media (max-width: 670px) {
		nav a span {
			display: none;
		}

		.brand {
			font-size: 0.95rem;
		}
	}

	/* six icons and the name on a phone: the icons close up so that the last stays on the screen */
	@media (max-width: 440px) {
		header {
			gap: 0.5rem;
		}

		nav {
			gap: 0;
		}

		nav a,
		nav button {
			padding: 0 clamp(0.2rem, 4vw - 0.6rem, 0.42rem);
		}
	}
</style>
