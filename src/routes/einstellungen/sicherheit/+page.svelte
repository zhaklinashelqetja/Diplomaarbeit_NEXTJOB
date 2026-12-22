<script>
    import {
        ShieldCheck,
        LockKeyhole,
        Mail,
        ArrowUpRight
    } from '@lucide/svelte';

    import { API_URL } from '$lib/api.js';
    import { logout } from '$lib/auth.js';
    import { goto } from '$app/navigation';

    let showForm = $state(false);
    let currentPassword = $state('');
    let newPassword = $state('');
    let confirmPassword = $state('');
    let loading = $state(false);
    let error = $state('');
    let success = $state('');

    function resetForm() {
        currentPassword = '';
        newPassword = '';
        confirmPassword = '';
        error = '';
        showForm = false;
    }

    async function changePassword(event) {
        event.preventDefault();

        if (loading) return;

        error = '';
        success = '';

        if (newPassword.length < 8) {
            error = 'Das neue Passwort muss mindestens 8 Zeichen enthalten.';
            return;
        }

        if (newPassword !== confirmPassword) {
            error = 'Die neuen Passwörter stimmen nicht überein.';
            return;
        }

        if (currentPassword === newPassword) {
            error = 'Das neue Passwort muss unterschiedlich sein.';
            return;
        }

        const token = localStorage.getItem('token');

        if (!token) {
            await goto('/auth/login');
            return;
        }

        loading = true;

        try {
            const response = await fetch(
                `${API_URL}/api/auth/change-password`,
                {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        Authorization: `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        current_password: currentPassword,
                        new_password: newPassword
                    })
                }
            );

            if (response.status === 401) {
                await logout();
                await goto('/auth/login');
                return;
            }

            const data = await response.json();

            if (!response.ok) {
                error = data.code === 'wrong_password'
                    ? 'Das aktuelle Passwort ist falsch.'
                    : 'Das Passwort konnte nicht geändert werden.';
                return;
            }

            if (!data.changed || !data.token) {
                error = 'Die Passwortänderung konnte nicht bestätigt werden.';
                return;
            }

            localStorage.setItem('token', data.token);

            resetForm();
            success = 'Dein Passwort wurde erfolgreich geändert.';
        } catch {
            error = 'Ein Verbindungsfehler ist aufgetreten.';
        } finally {
            loading = false;
        }
    }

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

            {#if !showForm}
                <button
                    type="button"
                    onclick={() => {
                        success = '';
                        showForm = true;
                    }}
                >
                    Passwort ändern
                </button>
            {:else}
                <form class="password-form" onsubmit={changePassword}>
                    <label for="current-password">
                        Aktuelles Passwort
                    </label>

                    <input
                        id="current-password"
                        type="password"
                        autocomplete="current-password"
                        bind:value={currentPassword}
                        disabled={loading}
                        required
                    />

                    <label for="new-password">
                        Neues Passwort
                    </label>

                    <input
                        id="new-password"
                        type="password"
                        autocomplete="new-password"
                        bind:value={newPassword}
                        minlength="8"
                        disabled={loading}
                        required
                    />

                    <label for="confirm-password">
                        Neues Passwort bestätigen
                    </label>

                    <input
                        id="confirm-password"
                        type="password"
                        autocomplete="new-password"
                        bind:value={confirmPassword}
                        minlength="8"
                        disabled={loading}
                        required
                    />

                    <small>
                        Andere aktive Sitzungen werden nach
                        der Passwortänderung abgemeldet.
                    </small>

                    {#if error}
                        <p class="error-message" role="alert">
                            {error}
                        </p>
                    {/if}

                    <div class="form-actions">
                        <button type="submit" disabled={loading}>
                            {loading ? 'Wird gespeichert ...' : 'Passwort speichern'}
                        </button>

                        <button
                            type="button"
                            class="cancel-button"
                            onclick={resetForm}
                            disabled={loading}
                        >
                            Abbrechen
                        </button>
                    </div>
                </form>
            {/if}

            {#if success}
                <p class="success-message" role="status">
                    {success}
                </p>
            {/if}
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

    .password-form {
        display: flex;
        flex-direction: column;
        gap: 10px;
        max-width: 420px;
        margin-top: 22px;
    }

    .password-form label {
        font-size: 13px;
        font-weight: 500;
    }

    .password-form input {
        width: 100%;
        padding: 12px;
        border: 1px solid #0003;
        border-radius: 6px;
        background: var(--color-off-white);
        color: var(--color-charcoal);
    }

    .password-form input:focus {
        outline: 2px solid var(--color-sage);
        outline-offset: 2px;
    }

    .form-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }

    .cancel-button {
        background: transparent;
        color: var(--color-charcoal);
        border: 1px solid #0003;
    }

    .error-message {
        color: #b42318;
        opacity: 1;
    }

    .success-message {
        margin-top: 16px;
        padding: 12px;
        background: var(--color-sage);
        border-radius: 6px;
        opacity: 1;
    }

    .card-content {
        min-width: 0;
    }

</style>
