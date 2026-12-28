<script>
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { API_URL, localizedUrl } from '$lib/api.js';
    import * as m from '$lib/paraglide/messages.js';
    import { getLocale } from '$lib/paraglide/runtime.js';
    import { Bell, CheckCheck, RefreshCw } from '@lucide/svelte';

    let notifications = $state([]);
    let loading = $state(true);
    let saving = $state(false);
    let error = $state('');
    let onlyUnread = $state(false);
    let refreshing = false;
    let active = false;

    let unreadCount = $derived(
        notifications.filter(n => !n.is_read).length
    );

    let visibleNotifications = $derived(
        onlyUnread
            ? notifications.filter(n => !n.is_read)
            : notifications
    );

    async function loadNotifications(background = false) {
        if (refreshing || !active) return;

        refreshing = true;

        if (!background) {
            loading = true;
            error = '';
        }

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                await goto('/auth/login');
                return;
            }

            const response = await fetch(
                localizedUrl('/api/notifications'),
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    },
                    cache: 'no-store'
                }
            );

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            const data = await response.json();

            if (active && Array.isArray(data)) {
                notifications = data;
                error = '';
            }
        } catch (e) {
            if (active && !background) {
                error = m.notifications_page_load_error();
            }

            console.error(e);
        } finally {
            refreshing = false;
            if (active) loading = false;
        }
    }

    async function markRead(ids = null) {
        if (saving) return;
        saving = true;
        error = '';

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                await goto('/auth/login');
                return;
            }

            const response = await fetch(
                localizedUrl('/api/notifications/read'),
                {
                    method: 'PUT',
                    headers: {
                        Authorization: `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(ids ? { ids } : {})
                }
            );

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            window.dispatchEvent(
                new Event('notifications-updated')
            );

            await loadNotifications();
        } catch (e) {
            error = m.notifications_page_save_error();
            console.error(e);
        } finally {
            saving = false;
        }
    }

    function notificationTarget(notification) {
        const senderId = Number(notification.sender_id);

        if (
            notification.type === 'message' &&
            Number.isSafeInteger(senderId) &&
            senderId > 0
        ) {
            return `/chat/${senderId}`;
        }

        return null;
    }

    function formatDate(value) {
        const date = new Date(value);

        return Number.isNaN(date.getTime())
            ? value
            : date.toLocaleString(
                {
                    de: 'de-DE',
                    sq: 'sq-AL',
                    en: 'en-GB'
                }[getLocale()] ?? 'de-DE'
            );
    }

    onMount(() => {
        active = true;
        loadNotifications();

        function refreshInBackground() {
            if (
                document.visibilityState === 'visible' &&
                !saving && !loading
            ) {
                loadNotifications(true);
            }
        }

        const timer = setInterval(
            refreshInBackground, 15000
        );

        window.addEventListener(
            'online', refreshInBackground
        );

        document.addEventListener(
            'visibilitychange', refreshInBackground
        );

        return () => {
            active = false;
            clearInterval(timer);

            window.removeEventListener(
                'online', refreshInBackground
            );

            document.removeEventListener(
                'visibilitychange', refreshInBackground
            );
        };
    });
</script>

<svelte:head>
    <title>{m.nav_notifications()} | NextJob</title>
</svelte:head>

<main class="notifications-page">
    <header class="page-header">
        <div>
            <span class="eyebrow">NEXTJOB / {m.notifications_page_updates()}</span>
            <h1>{m.nav_notifications()}</h1>
            <p>{m.notifications_page_description()}</p>
        </div>

        <button
            class="refresh-button"
            onclick={() => loadNotifications()}
            disabled={loading || saving}
            aria-label={m.notifications_page_refresh()}
        >
            <RefreshCw size={20} />
        </button>
    </header>

    <div class="toolbar">
        <div class="filters">
            <button
                class:active={!onlyUnread}
                onclick={() => onlyUnread = false}
            >
                {m.notifications_page_all()}
            </button>

            <button
                class:active={onlyUnread}
                onclick={() => onlyUnread = true}
            >
                {m.notifications_page_unread()} ({unreadCount})
            </button>
        </div>

        <button
            class="mark-all"
            onclick={() => markRead()}
            disabled={saving || loading || unreadCount === 0}
        >
            <CheckCheck size={18} />
            {m.notifications_page_mark_all()}
        </button>
    </div>

    {#if error}
        <p class="error" role="alert">{error}</p>
    {/if}

    {#if loading}
        <div class="empty-state">
            {m.notifications_page_loading()}
        </div>
    {:else if !error && visibleNotifications.length === 0}
        <div class="empty-state">
            <Bell size={38} strokeWidth={1.4} />
            <h2>{m.notifications_page_empty()}</h2>
            <p>{m.notifications_page_up_to_date()}</p>
        </div>
    {:else}
        <div class="notification-list">
            {#each visibleNotifications as notification (notification.notification_id)}
                <article
                    class="notification"
                    class:unread={!notification.is_read}
                >
                    <div class="notification-icon">
                        {#if notification.sender_avatar_path}
                            <img
                                src={new URL(notification.sender_avatar_path, API_URL).href}
                                alt={`${notification.sender_first_name || ''} ${notification.sender_last_name || ''}`.trim()}
                            />
                        {:else if notification.sender_id}
                            <span class="notification-initials">
                                {notification.sender_first_name?.charAt(0) || ''}
                                {notification.sender_last_name?.charAt(0) || ''}
                            </span>
                        {:else}
                            <Bell size={21} strokeWidth={1.6} />
                        {/if}
                    </div>

                    <div class="notification-content">
                        {#if notificationTarget(notification)}
                            <a
                                class="notification-link"
                                href={notificationTarget(notification)}
                            >
                                {notification.message_localized ?? notification.message}
                            </a>
                        {:else}
                            <p>{notification.message_localized ?? notification.message}</p>
                        {/if}
                        <small>{formatDate(notification.created_at)}</small>
                    </div>

                    {#if !notification.is_read}
                        <button
                            class="read-button"
                            onclick={() => markRead([notification.notification_id])}
                            disabled={saving}
                            aria-label={m.notifications_page_mark_read()}
                            title={m.notifications_page_mark_read()}
                        >
                            <CheckCheck size={19} />
                        </button>
                    {/if}
                </article>
            {/each}
        </div>
    {/if}
</main>

<style>
    .notifications-page {
        max-width: 1000px;
        min-height: 70vh;
        margin: 0 auto;
        padding: 60px 24px 90px;
        color: var(--color-charcoal);
        font-family: var(--font-body);
    }

    .page-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
        margin-bottom: 35px;
    }

    .eyebrow {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.16em;
    }

    h1 {
        font-family: var(--font-display);
        font-size: clamp(30px, 5vw, 48px);
        margin: 12px 0;
    }

    .page-header p {
        opacity: 0.65;
        font-size: 14px;
    }

    .toolbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 15px;
        padding-bottom: 20px;
        border-bottom: 1px solid #0002;
    }

    .filters {
        display: flex;
        gap: 8px;
    }

    button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 10px 15px;
        background: transparent;
        color: inherit;
        border: 1px solid #0002;
        border-radius: 6px;
        font: inherit;
        font-size: 13px;
        cursor: pointer;
    }

    button:hover:not(:disabled),
    button.active {
        background: var(--color-sage);
    }

    button:disabled {
        opacity: 0.4;
        cursor: not-allowed;
    }

    .notification-list {
        display: grid;
        gap: 12px;
        margin-top: 24px;
    }

    .notification {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 22px;
        background: var(--color-off-white);
        border: 1px solid #0002;
        border-radius: 8px;
    }

    .notification.unread {
        border-left: 4px solid var(--color-fresh);
    }

    .notification-icon {
        display: grid;
        place-items: center;
        width: 44px;
        height: 44px;
        flex-shrink: 0;
        border-radius: 50%;
        background: var(--color-sage);
    }

    .notification-icon {
        overflow: hidden;
    }

    .notification-icon img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .notification-initials {
        font-size: 16px;
        font-weight: 600;
        text-transform: uppercase;
    }

    .notification-content {
        flex: 1;
        min-width: 0;
        overflow-wrap: anywhere;
    }

    .notification-content p {
        font-size: 14px;
        line-height: 1.6;
        margin: 0 0 7px;
    }

    .notification-link {
        display: block;
        color: inherit;
        font-size: 14px;
        line-height: 1.6;
        margin: 0 0 7px;
        text-decoration: none;
        transition: color 0.2s;
    }

    .notification-link:hover {
        color: var(--color-fresh);
        text-decoration: underline;
    }

    .notification-link:focus-visible {
        outline: 2px solid var(--color-charcoal);
        outline-offset: 4px;
    }

    small {
        font-size: 12px;
        opacity: 0.6;
    }

    .empty-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 15px;
        padding: 80px 20px;
        text-align: center;
        opacity: 0.7;
    }

    .empty-state h2 {
        font-size: 20px;
    }

    .error {
        color: #b42318;
        padding: 20px 0;
    }

    @media (max-width: 600px) {
        .notifications-page {
            padding: 35px 20px 60px;
        }

        .notification {
            padding: 15px;
            gap: 12px;
        }

        .mark-all {
            width: 100%;
        }
    }
</style>
