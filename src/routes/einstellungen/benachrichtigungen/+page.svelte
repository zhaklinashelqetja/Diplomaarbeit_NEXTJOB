<script>
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { API_URL } from '$lib/api.js';
    import {
        Mail, MessageCircle, BriefcaseBusiness,
        Bell, Star, Users, ShieldCheck, Check
    } from '@lucide/svelte';

    let preferences = $state(null);
    let original = $state(null);
    let loading = $state(true);
    let saving = $state(false);
    let error = $state('');
    let success = $state('');

    const options = [
        {
            key: 'newsletter',
            title: 'Newsletter',
            description: 'Neuigkeiten und Updates von NextJob',
            icon: Mail
        },
        {
            key: 'notify_messages',
            title: 'Neue Nachrichten',
            description: 'E-Mails bei neuen Chatnachrichten',
            icon: MessageCircle
        },
        {
            key: 'notify_offers',
            title: 'Neue Angebote',
            description: 'Informationen über erhaltene Angebote',
            icon: BriefcaseBusiness
        },
        {
            key: 'notify_jobs',
            title: 'Passende Aufträge',
            description: 'Informationen über neue passende Aufträge',
            icon: Bell
        },
        {
            key: 'notify_reviews',
            title: 'Neue Bewertungen',
            description: 'Benachrichtigungen über Bewertungen',
            icon: Star
        },
        {
            key: 'notify_follows',
            title: 'Neue Follower',
            description: 'Informationen über neue Follower',
            icon: Users
        }
    ];

    let hasChanges = $derived(
        preferences !== null &&
        original !== null &&
        options.some(
            item => preferences[item.key] !== original[item.key]
        )
    );

    async function loadPreferences() {
        loading = true;
        error = '';

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                await goto('/auth/login');
                return;
            }

            const response = await fetch(
                `${API_URL}/api/users/me/email-preferences`,
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    },
                    cache: 'no-store'
                }
            );

            if (response.status === 401) {
                await goto('/auth/login');
                return;
            }

            if (!response.ok) {
                throw new Error('Loading failed');
            }

            const data = await response.json();

            preferences = Object.fromEntries(
                options.map(item => [item.key, data[item.key]])
            );

            original = { ...preferences };

        } catch (e) {
            error = 'Einstellungen konnten nicht geladen werden.';
            console.error(e);
        } finally {
            loading = false;
        }
    }

    function toggle(key) {
        if (saving || !preferences) return;

        preferences[key] = !preferences[key];
        success = '';
        error = '';
    }

    async function savePreferences() {
        if (!hasChanges || saving) return;

        saving = true;
        error = '';
        success = '';

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                await goto('/auth/login');
                return;
            }

            const payload = Object.fromEntries(
                options.map(item => [
                    item.key,
                    preferences[item.key]
                ])
            );

            const response = await fetch(
                `${API_URL}/api/users/me/email-preferences`,
                {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        Authorization: `Bearer ${token}`
                    },
                    body: JSON.stringify(payload)
                }
            );

            if (response.status === 401) {
                await goto('/auth/login');
                return;
            }

            if (!response.ok) {
                throw new Error('Saving failed');
            }

            const data = await response.json();

            preferences = Object.fromEntries(
                options.map(item => [item.key, data[item.key]])
            );

            original = { ...preferences };
            success = 'Deine Einstellungen wurden gespeichert.';

        } catch (e) {
            error = 'Speichern fehlgeschlagen. Bitte versuche es erneut.';
            console.error(e);
        } finally {
            saving = false;
        }
    }

    onMount(() => {
        loadPreferences();
    });
</script>

<svelte:head>
    <title>Benachrichtigungen | NextJob</title>
</svelte:head>

<div class="notification-settings">
    <header>
        <h2>Benachrichtigungen</h2>
        <p>
            Entscheide selbst, welche E-Mails du
            von NextJob erhalten möchtest.
        </p>
    </header>

    {#if loading}
        <p class="notice">Einstellungen werden geladen...</p>

    {:else if preferences}
        <div class="preferences">
            {#each options as item (item.key)}
                <div class="preference-row">
                    <div class="preference-icon">
                        <item.icon size={21} strokeWidth={1.7} />
                    </div>

                    <div class="preference-text">
                        <h3 id={'label-' + item.key}>
                            {item.title}
                        </h3>
                        <p>{item.description}</p>
                    </div>

                    <button
                        type="button"
                        role="switch"
                        aria-checked={preferences[item.key] === true}
                        aria-labelledby={'label-' + item.key}
                        class="toggle"
                        class:enabled={preferences[item.key] === true}
                        disabled={saving}
                        onclick={() => toggle(item.key)}
                    >
                        <span></span>
                    </button>
                </div>
            {/each}
        </div>

        <div class="security-note">
            <ShieldCheck size={22} strokeWidth={1.7} />
            <p>
                Sicherheitsrelevante E-Mails, wie
                E-Mail-Verifizierung und Passwort-Zurücksetzung,
                bleiben weiterhin verfügbar.
            </p>
        </div>

        {#if success}
            <div class="success" role="status">
                <Check size={18} />
                {success}
            </div>
        {/if}

        <button
            type="button"
            class="save-button"
            disabled={!hasChanges || saving}
            onclick={savePreferences}
        >
            {saving
                ? 'Wird gespeichert...'
                : 'Einstellungen speichern'}
        </button>

    {:else}
        <button
            class="save-button"
            onclick={loadPreferences}
        >
            Erneut versuchen
        </button>
    {/if}

    {#if error}
        <p class="error" role="alert">{error}</p>
    {/if}
</div>

<style>
    header {
        margin-bottom: 25px;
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

    .preference-row {
        display: flex;
        align-items: center;
        gap: 15px;
        padding: 22px 0;
        border-bottom: 1px solid #0002;
    }

    .preference-icon {
        display: grid;
        place-items: center;
        width: 42px;
        height: 42px;
        flex-shrink: 0;
        background: color-mix(
            in srgb,
            var(--color-sage) 35%,
            transparent
        );
        border-radius: 8px;
    }

    .preference-text {
        flex: 1;
        min-width: 0;
    }

    h3 {
        font-size: 15px;
        margin-bottom: 5px;
    }

    .preference-text p {
        font-size: 13px;
        opacity: 0.65;
    }

    .toggle {
        position: relative;
        width: 46px;
        height: 26px;
        flex-shrink: 0;
        background: #c4c7c5;
        border: none;
        border-radius: 20px;
        cursor: pointer;
        transition: background 0.2s;
    }

    .toggle span {
        position: absolute;
        top: 4px;
        left: 4px;
        width: 18px;
        height: 18px;
        background: white;
        border-radius: 50%;
        transition: transform 0.2s;
    }

    .toggle.enabled {
        background: var(--color-fresh);
    }

    .toggle.enabled span {
        transform: translateX(20px);
    }

    .toggle:focus-visible {
        outline: 2px solid var(--color-charcoal);
        outline-offset: 4px;
    }

    .security-note {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 18px;
        margin: 25px 0;
        background: color-mix(
            in srgb,
            var(--color-sage) 25%,
            transparent
        );
        border-radius: 6px;
    }

    .security-note p {
        flex: 1;
        font-size: 13px;
        line-height: 1.5;
    }

    .save-button {
        padding: 14px 22px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        border-radius: 6px;
        font-size: 14px;
        cursor: pointer;
        transition: background 0.2s;
    }

    .save-button:hover:not(:disabled) {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .success {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #286b58;
        font-size: 14px;
        margin-bottom: 18px;
    }

    .error {
        color: #b42318;
        font-size: 14px;
        margin-top: 18px;
    }

    .notice {
        padding: 20px 0;
        opacity: 0.65;
        font-size: 14px;
    }

    @media (max-width: 500px) {
        .preference-row {
            gap: 10px;
        }

        .preference-icon {
            width: 34px;
            height: 34px;
        }

        .save-button {
            width: 100%;
        }
    }
</style>
