<script>
    import {
        installPrompt,
        isInstalled
    } from '$lib/pwa.js';

    import {
        Download, Smartphone, Zap,
        Maximize, RefreshCw, CheckCircle
    } from '@lucide/svelte';

    let installing = $state(false);
    let message = $state('');

    const benefits = [
        { icon: Zap, text: 'Schneller Zugriff' },
        { icon: Smartphone, text: 'Eigenes App-Symbol' },
        { icon: Maximize, text: 'Eigenständiges App-Fenster' },
        { icon: RefreshCw, text: 'Automatische Aktualisierungen' }
    ];

    async function install() {
        const prompt = $installPrompt;

        if (!prompt || installing) return;

        installing = true;
        message = '';

        try {
            await prompt.prompt();

            const result = await prompt.userChoice;

            if (result.outcome === 'accepted') {
                message = 'Installation wurde bestätigt.';
            } else {
                message = 'Installation wurde abgebrochen.';
            }
        } catch (error) {
            message = 'Installation konnte nicht gestartet werden.';
            console.error(error);
        } finally {
            installPrompt.set(null);
            installing = false;
        }
    }
</script>

<svelte:head>
    <title>NextJob installieren | NextJob</title>
</svelte:head>

<div class="installation-page">
    <header>
        <h2>NextJob installieren</h2>
        <p>Deine lokale Jobplattform immer griffbereit.</p>
    </header>

    <div class="app-card">
        <img
            src="/images/nextjob-icon-192.png"
            alt="NextJob App-Symbol"
        />

        <div>
            <h3>NextJob</h3>
            <p>Direkt auf deinem Gerät.</p>
        </div>
    </div>

    <div class="benefits">
        {#each benefits as item}
            <div class="benefit">
                <item.icon size={21} strokeWidth={1.7} />
                <span>{item.text}</span>
            </div>
        {/each}
    </div>

    {#if $isInstalled}
        <div class="installed">
            <CheckCircle size={23} />
            NextJob wird bereits als App verwendet.
        </div>

    {:else if $installPrompt}
        <button
            class="install-button"
            onclick={install}
            disabled={installing}
        >
            <Download size={20} />

            {installing
                ? 'Installation wird gestartet...'
                : 'NextJob installieren'}
        </button>

    {:else}
        <div class="instructions">
            <h3>So installierst du NextJob</h3>

            <div class="instruction">
                <strong>iPhone / iPad – Safari</strong>
                <ol>
                    <li>Öffne NextJob in Safari.</li>
                    <li>Tippe auf das Teilen-Symbol.</li>
                    <li>Wähle „Zum Home-Bildschirm“.</li>
                    <li>Bestätige mit „Hinzufügen“.</li>
                </ol>
            </div>

            <div class="instruction">
                <strong>Mac – Safari</strong>
                <ol>
                    <li>Öffne NextJob in Safari.</li>
                    <li>Öffne das Menü „Ablage“.</li>
                    <li>Wähle „Zum Dock hinzufügen“, falls verfügbar.</li>
                </ol>
            </div>

            <div class="instruction">
                <strong>Chrome / Edge</strong>
                <ol>
                    <li>Öffne das Browser-Menü.</li>
                    <li>Suche nach der Installationsoption.</li>
                    <li>Bestätige die Installation, falls angeboten.</li>
                </ol>
            </div>
        </div>
    {/if}

    {#if message}
        <p class="message" role="status">{message}</p>
    {/if}

    <p class="note">
        Keine Installation über einen App Store erforderlich.
        Die Verfügbarkeit hängt von deinem Browser ab.
    </p>
</div>

<style>
    header {
        margin-bottom: 28px;
    }

    h2 {
        font-family: var(--font-display);
        font-size: 26px;
        margin-bottom: 8px;
    }

    header p {
        font-size: 14px;
        opacity: 0.65;
    }

    .app-card {
        display: flex;
        align-items: center;
        gap: 20px;
        padding: 24px;
        background: color-mix(
            in srgb,
            var(--color-sage) 40%,
            transparent
        );
        border-radius: 8px;
    }

    .app-card img {
        width: 80px;
        height: 80px;
        object-fit: contain;
        border-radius: 16px;
    }

    .app-card h3 {
        font-size: 24px;
    }

    .app-card p {
        font-size: 13px;
        opacity: 0.7;
        margin-top: 5px;
    }

    .benefits {
        display: grid;
        gap: 20px;
        padding: 28px 0;
    }

    .benefit {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 14px;
    }

    .install-button {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        width: 100%;
        padding: 15px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        border-radius: 6px;
        font-size: 14px;
        cursor: pointer;
    }

    .install-button:hover:not(:disabled) {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    .install-button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .instructions {
        border-top: 1px solid #0002;
        padding-top: 25px;
    }

    .instructions h3 {
        font-size: 18px;
        margin-bottom: 20px;
    }

    .instruction {
        border: 1px solid #0002;
        border-radius: 6px;
        padding: 18px;
        margin-bottom: 14px;
        font-size: 14px;
    }

    ol {
        list-style: decimal;
        padding-left: 20px;
        margin-top: 12px;
        line-height: 1.9;
        font-size: 13px;
    }

    .installed {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 20px;
        background: var(--color-sage);
        border-radius: 6px;
        font-size: 14px;
    }

    .message {
        margin-top: 18px;
        font-size: 14px;
    }

    .note {
        font-size: 12px;
        opacity: 0.65;
        margin-top: 22px;
        line-height: 1.6;
    }
</style>
