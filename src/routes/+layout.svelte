
<script>
	import '../app.css';
	import Navbar from '$lib/components/Navbar.svelte';
	import OfflineBanner from '$lib/components/OfflineBanner.svelte';
	import Footer from '$lib/components/Footer.svelte';
    import Chatbot from '$lib/components/Chatbot.svelte';
	import { onMount } from 'svelte';
	import { getLocale } from '$lib/paraglide/runtime.js';
	import { checkLogin } from '$lib/auth.js';
	import { initPWA } from '$lib/pwa.js';

	let { children } = $props();

	onMount(() => {
		document.documentElement.lang = getLocale();
		// PWA-Installationsereignisse erfassen
		const cleanupPWA = initPWA();

		// Login-Status und Benutzerdaten laden
		checkLogin();

		// PWA Service Worker registrieren
		async function registerServiceWorker() {
			if ('serviceWorker' in navigator) {
				const { registerSW } = await import('virtual:pwa-register');
				registerSW({ immediate: true });
			}
		}

		registerServiceWorker();

		return cleanupPWA;
	});
</script>

<div class="flex min-h-screen flex-col">
	<Navbar />
	<OfflineBanner />

	<main class="flex-1">
		{@render children()}
	</main>

	<Footer />
    <Chatbot />
</div>
