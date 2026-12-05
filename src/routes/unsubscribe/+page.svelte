<script>
    import { page } from '$app/state';
    import { API_URL } from '$lib/api.js';
    import {
        MailMinus, CheckCircle,
        AlertCircle, ArrowUpRight
    } from '@lucide/svelte';

    let token = $derived(
        page.url.searchParams.get('token') || ''
    );

    let validToken = $derived(
        /^[a-fA-F0-9]{64}$/.test(token)
    );

    let selection = $state('newsletter');
    let loading = $state(false);
    let success = $state(false);
    let error = $state('');

    async function unsubscribe() {
        if (!validToken || loading || success) return;

        loading = true;
        error = '';

        try {
            const response = await fetch(
                `${API_URL}/api/email/unsubscribe`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        token,
                        all: selection === 'all'
                    })
                }
            );

            if (response.status === 404) {
                error = 'Dieser Abmeldelink ist ungültig.';
                return;
            }

            if (!response.ok) {
                throw new Error('Unsubscribe failed');
            }

            success = true;

        } catch (e) {
            error = 'Die Abmeldung ist fehlgeschlagen. Bitte versuche es erneut.';
            console.error(e);
        } finally {
            loading = false;
        }
    }
</script>

<svelte:head>
    <title>E-Mails abbestellen | NextJob</title>
    <meta name="referrer" content="no-referrer" />
    <meta name="robots" content="noindex, nofollow" />
</svelte:head>

<section class="unsubscribe-page">
    <div class="unsubscribe-card">

        {#if success}
            <div class="status-icon">
                <CheckCircle size={34} strokeWidth={1.6} />
            </div>

            <span class="eyebrow">NEXTJOB / EMAIL PREFERENCES</span>

            <h1>Erfolgreich abgemeldet</h1>

            <p class="description">
                {selection === 'all'
                    ? 'Du hast alle optionalen E-Mails abbestellt.'
                    : 'Du hast den Newsletter erfolgreich abbestellt.'}
            </p>

            <p class="note">
                Du kannst deine Auswahl jederzeit
                in deinen Einstellungen ändern.
            </p>

            <a href="/einstellungen/benachrichtigungen"
               class="primary-button">
                Zu den Einstellungen
                <ArrowUpRight size={18} />
            </a>

        {:else if !validToken}
            <div class="status-icon invalid">
                <AlertCircle size={34} strokeWidth={1.6} />
            </div>

            <h1>Ungültiger Link</h1>

            <p class="description">
                Dieser Abmeldelink ist ungültig oder unvollständig.
                Bitte verwende den Link aus deiner E-Mail.
            </p>

            <a href="/" class="primary-button">
                Zur Startseite
            </a>

        {:else}
            <div class="status-icon">
                <MailMinus size={34} strokeWidth={1.6} />
            </div>

            <span class="eyebrow">NEXTJOB / EMAIL PREFERENCES</span>

            <h1>E-Mails abbestellen</h1>

            <p class="description">
                Du entscheidest, welche E-Mails du
                weiterhin von NextJob erhalten möchtest.
            </p>

            <fieldset disabled={loading}>
                <legend>Abmeldeoption auswählen</legend>

                <label class="option"
                       class:selected={selection === 'newsletter'}>
                    <input
                        type="radio"
                        name="unsubscribe"
                        value="newsletter"
                        bind:group={selection}
                    />
                    <span>Nur Newsletter abbestellen</span>
                </label>

                <label class="option"
                       class:selected={selection === 'all'}>
                    <input
                        type="radio"
                        name="unsubscribe"
                        value="all"
                        bind:group={selection}
                    />
                    <span>Alle optionalen E-Mails abbestellen</span>
                </label>
            </fieldset>

            {#if error}
                <p class="error" role="alert">{error}</p>
            {/if}

            <button
                type="button"
                class="primary-button"
                onclick={unsubscribe}
                disabled={loading}
            >
                {loading
                    ? 'Wird verarbeitet...'
                    : 'Abmeldung bestätigen'}
            </button>

            <p class="note">
                Sicherheitsrelevante E-Mails bleiben
                weiterhin verfügbar.
            </p>
        {/if}

    </div>
</section>

<style>
    .unsubscribe-page {
        min-height: 75vh;
        display: grid;
        place-items: center;
        padding: 60px 20px;
    }

    .unsubscribe-card {
        width: 100%;
        max-width: 520px;
        padding: 40px;
        border: 1px solid #0002;
        border-radius: 8px;
        text-align: center;
        color: var(--color-charcoal);
    }

    .status-icon {
        display: grid;
        place-items: center;
        width: 76px;
        height: 76px;
        margin: 0 auto 24px;
        background: var(--color-sage);
        border-radius: 50%;
    }

    .status-icon.invalid {
        background: #f1d5d2;
        color: #b42318;
    }

    .eyebrow {
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.16em;
    }

    h1 {
        font-family: var(--font-display);
        font-size: clamp(24px, 4vw, 32px);
        margin: 16px 0;
    }

    .description {
        font-size: 14px;
        line-height: 1.6;
        opacity: 0.75;
        margin-bottom: 25px;
    }

    fieldset {
        border: none;
        padding: 0;
        margin: 0 0 25px;
        text-align: left;
    }

    legend {
        font-size: 12px;
        margin-bottom: 10px;
        opacity: 0.7;
    }

    .option {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 16px;
        margin-bottom: 10px;
        border: 1px solid #0002;
        border-radius: 6px;
        font-size: 14px;
        cursor: pointer;
    }

    .option.selected {
        border-color: var(--color-fresh);
        background: color-mix(
            in srgb,
            var(--color-sage) 25%,
            transparent
        );
    }

    input[type="radio"] {
        color: var(--color-fresh);
    }

    .primary-button {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        width: 100%;
        padding: 15px;
        border-radius: 6px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        font-size: 14px;
        text-decoration: none;
        cursor: pointer;
    }

    .primary-button:hover:not(:disabled) {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .note {
        margin: 20px 0;
        font-size: 12px;
        line-height: 1.5;
        opacity: 0.65;
    }

    .error {
        color: #b42318;
        font-size: 13px;
        margin-bottom: 15px;
    }

    @media (max-width: 500px) {
        .unsubscribe-card {
            padding: 25px 20px;
        }
    }
</style>
