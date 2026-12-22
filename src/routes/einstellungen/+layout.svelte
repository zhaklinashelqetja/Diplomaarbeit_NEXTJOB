<script>
    import * as m from '$lib/paraglide/messages.js';
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { page } from '$app/state';
    import { resolve } from '$app/paths';
    import {
        UserRound, ShieldCheck, Crown,
        Bell, Download, Trash2, ChevronRight
    } from '@lucide/svelte';

    let { children } = $props();

    const items = $derived([
        {
            title: m.settings_my_account(),
            path: '/einstellungen',
            icon: UserRound
        },
        {
            title: m.settings_security(),
            path: '/einstellungen/sicherheit',
            icon: ShieldCheck
        },
        {
            title: m.settings_subscription(),
            path: '/einstellungen/abonnement',
            icon: Crown
        },
        {
            title: m.nav_notifications(),
            path: '/einstellungen/benachrichtigungen',
            icon: Bell
        },
        {
            title: m.settings_install(),
            path: '/einstellungen/installation',
            icon: Download
        },
        {
            title: m.settings_delete_account(),
            path: '/einstellungen/konto-loeschen',
            icon: Trash2,
            danger: true
        }
    ]);

    onMount(() => {
        if (!localStorage.getItem('token')) {
            goto(resolve('/auth/login'));
        }
    });
</script>

<svelte:head>
    <title>{m.settings_title()} | NextJob</title>
</svelte:head>

<section class="settings-page">
    <header>
        <span class="eyebrow">NEXTJOB / {m.settings_title().toUpperCase()}</span>
        <h1>{m.settings_title()}</h1>
        <p>{m.settings_description()}</p>
    </header>

    <div class="settings-layout">
        <aside class="settings-sidebar">
            <nav aria-label={m.settings_title()}>
                {#each items as item}
                    <a
                        href={item.path}
                        class:active={page.url.pathname === item.path}
                        class:danger={item.danger}
                        aria-current={page.url.pathname === item.path
                            ? 'page' : undefined}
                    >
                        <item.icon size={20} strokeWidth={1.7} />
                        <span>{item.title}</span>
                        <ChevronRight size={15} />
                    </a>
                {/each}
            </nav>
        </aside>

        <div class="settings-content">
            {@render children()}
        </div>
    </div>
</section>

<style>
    .settings-page {
        max-width: 1200px;
        min-height: 75vh;
        margin: 0 auto;
        padding: 60px 24px 90px;
        color: var(--color-charcoal);
        font-family: var(--font-body);
    }

    header {
        margin-bottom: 40px;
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

    header p {
        font-size: 14px;
        opacity: 0.65;
    }

    .settings-layout {
        display: grid;
        grid-template-columns: 260px minmax(0, 1fr);
        align-items: start;
        gap: 30px;
    }

    .settings-sidebar {
        border: 1px solid #0002;
        border-radius: 8px;
        padding: 10px;
    }

    nav {
        display: flex;
        flex-direction: column;
        gap: 5px;
    }

    nav a {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 15px 12px;
        border-radius: 6px;
        color: inherit;
        text-decoration: none;
        font-size: 14px;
        transition: background 0.2s;
    }

    nav a span {
        flex: 1;
    }

    nav a:hover {
        background: color-mix(
            in srgb,
            var(--color-sage) 35%,
            transparent
        );
    }

    nav a.active {
        background: var(--color-sage);
        font-weight: 600;
    }

    nav a.danger {
        color: #b42318;
        border-top: 1px solid #0002;
        margin-top: 10px;
    }

    .settings-content {
        min-width: 0;
        border: 1px solid #0002;
        border-radius: 8px;
        padding: 30px;
    }

    @media (max-width: 800px) {
        .settings-layout {
            grid-template-columns: 1fr;
            gap: 20px;
        }

        .settings-page {
            padding: 35px 20px 60px;
        }

        .settings-content {
            padding: 20px;
        }
    }
</style>
