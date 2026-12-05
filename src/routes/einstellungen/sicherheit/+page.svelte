<script>
    import {
        ShieldCheck,
        LockKeyhole,
        Mail,
        ArrowUpRight
    } from '@lucide/svelte';
</script>

<svelte:head>
    <title>Sicherheit | NextJob</title>
</svelte:head>

<section class="security-page">
    <header>
        <h2>Sicherheit</h2>
        <p>Verwalte die Sicherheit deines NextJob-Kontos.</p>
    </header>

    <article class="security-card">
        <div class="card-icon">
            <LockKeyhole size={24} strokeWidth={1.5} />
        </div>

        <div class="card-content">
            <h3>Passwort ändern</h3>
            <p>Aktualisiere regelmäßig dein Passwort,
                um dein Konto zu schützen.</p>

            <button disabled>
                Passwort ändern
            </button>

            <small>
                Diese Funktion wird in Kürze verfügbar sein.
            </small>
        </div>
    </article>

    <article class="security-card">
        <div class="card-icon">
            <Mail size={24} strokeWidth={1.5} />
        </div>

        <div class="card-content">
            <h3>Passwort zurücksetzen</h3>
            <p>Fordere einen Link per E-Mail an,
                um dein Passwort zurückzusetzen.</p>

            <a href="/auth/passwort-vergessen">
                Passwort zurücksetzen
                <ArrowUpRight size={16} />
            </a>
        </div>
    </article>

    <div class="security-tip">
        <ShieldCheck size={24} strokeWidth={1.5} />
        <div>
            <strong>Sicherheitshinweis</strong>
            <p>Verwende ein langes, einzigartiges Passwort
                mit mindestens acht Zeichen und teile
                es niemals mit anderen Personen.</p>
        </div>
    </div>
</section>

<style>
    .security-page {
        color: var(--color-charcoal);
    }

    header {
        margin-bottom: 28px;
    }

    h2 {
        font-size: 26px;
        margin-bottom: 10px;
    }

    h3 {
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    p {
        font-size: 14px;
        line-height: 1.6;
        opacity: 0.75;
    }

    .security-card {
        display: flex;
        align-items: flex-start;
        gap: 18px;
        padding: 24px;
        margin-bottom: 18px;
        border: 1px solid #0002;
        border-radius: 8px;
    }

    .card-icon {
        display: grid;
        place-items: center;
        width: 48px;
        height: 48px;
        flex-shrink: 0;
        border-radius: 50%;
        background: var(--color-sage);
    }

    .card-content {
        flex: 1;
    }

    button, a {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 12px 18px;
        margin-top: 18px;
        border-radius: 6px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        font-size: 13px;
        text-decoration: none;
    }

    button:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }

    small {
        display: block;
        margin-top: 10px;
        font-size: 12px;
        opacity: 0.65;
    }

    .security-tip {
        display: flex;
        align-items: flex-start;
        gap: 14px;
        padding: 20px;
        background: var(--color-sage);
        border-radius: 8px;
        margin-top: 24px;
    }

    .security-tip :global(svg) {
        flex-shrink: 0;
    }

    .security-tip p {
        margin-top: 5px;
    }

    @media (max-width: 480px) {
        .security-card {
            flex-direction: column;
            padding: 18px;
        }
    }
</style>
