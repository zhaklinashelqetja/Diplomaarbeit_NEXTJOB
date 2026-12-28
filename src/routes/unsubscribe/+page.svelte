<script>
    import * as m from '$lib/paraglide/messages.js';
    import { page } from '$app/state';
    import { localizedUrl } from '$lib/api.js';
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
                localizedUrl('/api/email/unsubscribe'),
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
                error = m.unsubscribe_page_invalid_token();
                return;
            }

            if (!response.ok) {
                throw new Error('Unsubscribe failed');
            }

            success = true;

        } catch (e) {
            error = m.unsubscribe_page_error();
            console.error(e);
        } finally {
            loading = false;
        }
    }
</script>

<svelte:head>
    <title>{m.unsubscribe_page_title()} | NextJob</title>
    <meta name="referrer" content="no-referrer" />
    <meta name="robots" content="noindex, nofollow" />
</svelte:head>

<section class="unsubscribe-page">
    <div class="unsubscribe-card">

        {#if success}
            <div class="status-icon">
                <CheckCircle size={34} strokeWidth={1.6} />
            </div>

            <span class="eyebrow">NEXTJOB / {m.unsubscribe_page_preferences()}</span>

            <h1>{m.unsubscribe_page_success()}</h1>

            <p class="description">
                {selection === 'all'
                    ? m.unsubscribe_page_success_all()
                    : m.unsubscribe_page_success_newsletter()}
            </p>

            <p class="note">
                {m.unsubscribe_page_settings_note()}
            </p>

            <a href="/einstellungen/benachrichtigungen"
               class="primary-button">
                {m.unsubscribe_page_go_settings()}
                <ArrowUpRight size={18} />
            </a>

        {:else if !validToken}
            <div class="status-icon invalid">
                <AlertCircle size={34} strokeWidth={1.6} />
            </div>

            <h1>{m.unsubscribe_page_invalid_title()}</h1>

            <p class="description">
                {m.unsubscribe_page_invalid_description()}
            </p>

            <a href="/" class="primary-button">
                {m.unsubscribe_page_home()}
            </a>

        {:else}
            <div class="status-icon">
                <MailMinus size={34} strokeWidth={1.6} />
            </div>

            <span class="eyebrow">NEXTJOB / {m.unsubscribe_page_preferences()}</span>

            <h1>{m.unsubscribe_page_title()}</h1>

            <p class="description">
                {m.unsubscribe_page_description()}
            </p>

            <fieldset disabled={loading}>
                <legend>{m.unsubscribe_page_select_option()}</legend>

                <label class="option"
                       class:selected={selection === 'newsletter'}>
                    <input
                        type="radio"
                        name="unsubscribe"
                        value="newsletter"
                        bind:group={selection}
                    />
                    <span>{m.unsubscribe_page_newsletter_only()}</span>
                </label>

                <label class="option"
                       class:selected={selection === 'all'}>
                    <input
                        type="radio"
                        name="unsubscribe"
                        value="all"
                        bind:group={selection}
                    />
                    <span>{m.unsubscribe_page_all_optional()}</span>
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
                    ? m.unsubscribe_page_processing()
                    : m.unsubscribe_page_confirm()}
            </button>

            <p class="note">
                {m.unsubscribe_page_security_note()}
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
