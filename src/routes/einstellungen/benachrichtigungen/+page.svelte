<script>
    import * as m from '$lib/paraglide/messages.js';
    import { onMount } from 'svelte';
    import { currentUser } from '$lib/auth.js';
    import {
        desktopEnabled,
        notificationPermission,
        loadDesktopSettings,
        enableDesktopNotifications,
        disableDesktopNotifications,
        showDesktopNotification
    } from '$lib/desktopNotifications.js';
    import { Monitor, BellRing } from '@lucide/svelte';
    import { goto } from '$app/navigation';
    import { API_URL } from '$lib/api.js';
    import {
        Mail, MessageCircle, BriefcaseBusiness,
        Bell, ShieldCheck, Check
    } from '@lucide/svelte';

    let preferences = $state(null);
    let original = $state(null);
    let loading = $state(true);
    let saving = $state(false);
    let error = $state('');
    let success = $state('');

    const options = $derived([
        {
            key: 'notify_offers',
            title: m.notification_settings_offers(),
            description: m.notification_settings_offers_description(),
            icon: BriefcaseBusiness
        },
        {
            key: 'notify_jobs',
            title: m.notification_settings_jobs(),
            description: m.notification_settings_jobs_description(),
            icon: Bell
        },
        {
            key: 'notify_messages',
            title: m.notification_settings_messages(),
            description: m.notification_settings_messages_description(),
            icon: MessageCircle
        },
        {
            key: 'newsletter',
            title: m.notification_settings_newsletter(),
            description: m.notification_settings_newsletter_description(),
            icon: Mail
        }
    ]);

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
            error = m.notification_settings_load_error();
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

            const payload = {
                ...Object.fromEntries(
                    options.map(item => [
                        item.key,
                        preferences[item.key]
                    ])
                ),
                notify_reviews: false,
                notify_follows: false
            };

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
            success = m.notification_settings_saved();

        } catch (e) {
            error = m.notification_settings_save_error();
            console.error(e);
        } finally {
            saving = false;
        }
    }

    onMount(() => {
        loadPreferences();
    });

    let desktopFeedback = $state('');
    let requestingPermission = $state(false);

    $effect(() => {
        const userId = $currentUser?.user_id;

        if (userId) {
            loadDesktopSettings(userId);
        }
    });

    async function toggleDesktop() {
        const userId = $currentUser?.user_id;

        if (!userId || requestingPermission) return;

        desktopFeedback = '';

        if ($desktopEnabled) {
            disableDesktopNotifications(userId);
            desktopFeedback = m.notification_settings_desktop_disabled();
            return;
        }

        requestingPermission = true;

        try {
            const enabled = await enableDesktopNotifications(userId);

            desktopFeedback = enabled
                ? m.notification_settings_desktop_enabled()
                : m.notification_settings_permission();
        } finally {
            requestingPermission = false;
        }
    }

    function testDesktop() {
        const userId = $currentUser?.user_id;

        if (!userId) return;

        const shown = showDesktopNotification(
            userId,
            'NextJob',
            m.notification_settings_test_message(),
            'nextjob-test',
            () => {}
        );

        desktopFeedback = shown
            ? m.notification_settings_test_success()
            : m.notification_settings_test_failed();
    }

</script>

<svelte:head>
    <title>{m.nav_notifications()} | NextJob</title>
</svelte:head>

<div class="notification-settings">
    <header>
        <h2>{m.nav_notifications()}</h2>
        <p>
            {m.notification_settings_description()}
        </p>
    </header>


    <section class="desktop-section">
        <h3 class="section-title">{m.notification_settings_desktop_title()}</h3>

        <div class="preference-row">
            <div class="preference-icon">
                <Monitor size={21} strokeWidth={1.7} />
            </div>

            <div class="preference-text">
                <h3 id="desktop-label">{m.notification_settings_system_title()}</h3>
                <p>
                    {m.notification_settings_system_description()}
                </p>
            </div>

            <button
                type="button"
                role="switch"
                aria-checked={$desktopEnabled}
                aria-labelledby="desktop-label"
                class="toggle"
                class:enabled={$desktopEnabled}
                disabled={
                    requestingPermission ||
                    !$currentUser?.user_id ||
                    $notificationPermission === 'unsupported' ||
                    $notificationPermission === 'denied'
                }
                onclick={toggleDesktop}
            >
                <span></span>
            </button>
        </div>

        {#if $notificationPermission === 'unsupported'}
            <p class="desktop-feedback">
                {m.notification_settings_unsupported()}
            </p>
        {:else if $notificationPermission === 'denied'}
            <p class="desktop-feedback">
                {m.notification_settings_blocked()}
            </p>
        {/if}

        {#if $desktopEnabled}
            <button
                type="button"
                class="test-button"
                onclick={testDesktop}
            >
                <BellRing size={17} />
                {m.notification_settings_test_button()}
            </button>
        {/if}

        {#if desktopFeedback}
            <p class="desktop-feedback" role="status">
                {desktopFeedback}
            </p>
        {/if}

        <p class="desktop-hint">
            {m.notification_settings_desktop_hint()}
        </p>
    </section>

    <h3 class="section-title">{m.notification_settings_email_title()}</h3>

    {#if loading}
        <p class="notice">{m.notification_settings_loading()}</p>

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
                {m.notification_settings_security_note()}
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
                ? m.notification_settings_saving()
                : m.notification_settings_save()}
        </button>

    {:else}
        <button
            class="save-button"
            onclick={loadPreferences}
        >
            {m.notification_settings_retry()}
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

    .desktop-section {
        margin-bottom: 30px;
        padding-bottom: 24px;
        border-bottom: 1px solid #0002;
    }

    .section-title {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        opacity: 0.7;
        margin-bottom: 12px;
    }

    .test-button {
        display: inline-flex;
        align-items: center;
        gap: 9px;
        padding: 12px 16px;
        margin-top: 18px;
        border: 1px solid var(--color-sage);
        border-radius: 6px;
        font-size: 13px;
        cursor: pointer;
    }

    .test-button:hover {
        background: var(--color-sage);
    }

    .desktop-feedback,
    .desktop-hint {
        font-size: 12px;
        line-height: 1.5;
        margin-top: 12px;
        opacity: 0.75;
    }

</style>
