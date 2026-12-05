<script>
    import { isOnline } from '$lib/pwa.js';
    import { WifiOff } from '@lucide/svelte';
    import { slide } from 'svelte/transition';
</script>

<div role="status" aria-live="polite">
    {#if !$isOnline}
        <div class="offline-banner" transition:slide={{ duration: 200 }}>
            <WifiOff size={22} strokeWidth={1.7} />

            <div>
                <strong>Keine Verbindung zu NextJob</strong>
                <p>
                    NextJob ist momentan nicht erreichbar.
                    Bitte überprüfe deine Internetverbindung.
                </p>
            </div>
        </div>
    {/if}
</div>

<style>
    .offline-banner {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 14px;
        padding: 14px 24px;
        background: var(--color-sage);
        color: var(--color-charcoal);
        border-bottom: 1px solid #0001;
    }

    .offline-banner :global(svg) {
        flex-shrink: 0;
    }

    strong {
        font-size: 14px;
        font-weight: 600;
    }

    p {
        font-size: 12px;
        line-height: 1.5;
        margin-top: 3px;
    }

    @media (max-width: 600px) {
        .offline-banner {
            justify-content: flex-start;
            padding: 12px 18px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .offline-banner {
            scroll-behavior: auto;
        }
    }
</style>
