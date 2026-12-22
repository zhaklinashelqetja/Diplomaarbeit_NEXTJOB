<script>
    import {
        Trash2,
        TriangleAlert,
        ShieldCheck,
        X
    } from '@lucide/svelte';

    let confirmation = $state('');
    let accepted = $state(false);
    let dialog = $state(null);

    let canContinue = $derived(
        confirmation === 'LÖSCHEN' && accepted
    );

    function openDialog(event) {
        event.preventDefault();

        if (canContinue) {
            dialog?.showModal();
        }
    }

    function closeDialog() {
        if (loading) return;
        dialog?.close();
        resetDialog();
    }

    import { API_URL } from '$lib/api.js';
    import { isLoggedIn, currentUser } from '$lib/auth.js';
    import { goto } from '$app/navigation';

    let password = $state('');
    let loading = $state(false);
    let error = $state('');

    function resetDialog() {
        password = '';
        error = '';
    }

    async function deleteAccount(event) {
        event.preventDefault();

        if (loading || !canContinue || !password) return;

        error = '';

        const token = localStorage.getItem('token');

        if (!token) {
            await goto('/auth/login');
            return;
        }

        loading = true;

        try {
            const response = await fetch(
                `${API_URL}/api/users/me`,
                {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        Authorization: `Bearer ${token}`
                    },
                    body: JSON.stringify({ password })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                if (data.code === 'wrong_password') {
                    error = 'Das eingegebene Passwort ist falsch.';
                } else if (data.code === 'admin_account') {
                    error = 'Admin-Konten können hier nicht gelöscht werden.';
                } else if (response.status === 401) {
                    error = 'Deine Sitzung ist abgelaufen. Bitte melde dich erneut an.';
                } else {
                    error = 'Das Konto konnte nicht gelöscht werden.';
                }
                return;
            }

            if (!data.deleted) {
                error = 'Die Kontolöschung konnte nicht bestätigt werden.';
                return;
            }

            localStorage.removeItem('token');
            isLoggedIn.set(false);
            currentUser.set(null);

            password = '';
            confirmation = '';
            accepted = false;

            dialog?.close();

            await goto('/', { replaceState: true });

        } catch {
            error = 'Die Anfrage konnte nicht bestätigt werden. Bitte prüfe deine Verbindung.';
        } finally {
            loading = false;
        }
    }

</script>

<svelte:head>
    <title>Konto löschen | NextJob</title>
</svelte:head>

<section class="delete-page">
    <header>
        <h2>Konto löschen</h2>
        <p>Verwalte die Löschung deines NextJob-Kontos.</p>
    </header>

    <div class="warning">
        <TriangleAlert size={26} strokeWidth={1.5} />

        <div>
            <strong>Diese Aktion ist endgültig.</strong>
            <p>
                Nach der Kontolöschung kannst du dich
                nicht mehr mit deinem Konto anmelden.
            </p>
        </div>
    </div>

    <article class="delete-card">
        <div class="card-heading">
            <Trash2 size={24} strokeWidth={1.5} />
            <h3>NextJob-Konto löschen</h3>
        </div>

        <p>Eine Kontolöschung kann folgende Bereiche betreffen:</p>

        <ul>
            <li>Dein Benutzerkonto und Profil</li>
            <li>Deine veröffentlichten Inhalte</li>
            <li>Deine Nachrichten und Kontakte</li>
            <li>Deine gespeicherten Inhalte</li>
            <li>Deine Abonnements und Einstellungen</li>
        </ul>

        <form onsubmit={openDialog}>
            <label for="confirmation">
                Gib LÖSCHEN ein, um fortzufahren.
            </label>

            <input
                id="confirmation"
                type="text"
                bind:value={confirmation}
                placeholder="LÖSCHEN"
                autocomplete="off"
                required
            />

            <label class="checkbox-label">
                <input
                    type="checkbox"
                    bind:checked={accepted}
                    required
                />

                <span>
                    Ich verstehe die möglichen Folgen
                    einer endgültigen Kontolöschung.
                </span>
            </label>

            <button
                type="submit"
                class="danger-button"
                disabled={!canContinue}
            >
                <Trash2 size={18} />
                Konto löschen
            </button>
        </form>
    </article>

    <div class="security-note">
        <ShieldCheck size={22} strokeWidth={1.5} />

        <p>
            Zu deinem Schutz wird die endgültige
            Kontolöschung eine zusätzliche
            Identitätsbestätigung erfordern.
        </p>
    </div>

    <dialog
        bind:this={dialog}
        onclose={resetDialog}
        oncancel={(event) => {
            if (loading) event.preventDefault();
        }}
        aria-labelledby="delete-title"
    >
        <div class="dialog-header">
            <TriangleAlert size={32} />

            <button
                class="close-button" disabled={loading}
                onclick={closeDialog}
                aria-label="Schließen"
            >
                <X size={22} />
            </button>
        </div>

        <h3 id="delete-title">
            Konto endgültig löschen?
        </h3>

        <p>
            Dein Konto und die zugehörigen Daten werden
            unwiderruflich gelöscht.
        </p>

        <form class="delete-confirm-form" onsubmit={deleteAccount}>
            <label for="delete-password">
                Aktuelles Passwort
            </label>

            <input
                id="delete-password"
                type="password"
                autocomplete="current-password"
                bind:value={password}
                placeholder="Passwort eingeben"
                disabled={loading}
                required
            />

            {#if error}
                <p class="error-message" role="alert">
                    {error}
                </p>
            {/if}

            <div class="dialog-actions">
                <button
                    type="button"
                    class="secondary-button"
                    onclick={closeDialog}
                    disabled={loading}
                >
                    Abbrechen
                </button>

                <button
                    type="submit"
                    class="danger-button"
                    disabled={loading || !password || !canContinue}
                >
                    {loading ? 'Wird gelöscht ...' : 'Endgültig löschen'}
                </button>
            </div>
        </form>
    </dialog>
</section>

<style>
    .delete-page {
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
    }

    p {
        font-size: 14px;
        line-height: 1.7;
    }

    header p {
        opacity: 0.7;
    }

    .warning {
        display: flex;
        align-items: flex-start;
        gap: 14px;
        padding: 20px;
        margin-bottom: 24px;
        border: 1px solid #b4231840;
        border-radius: 8px;
        background: #b4231809;
        color: #b42318;
    }

    .warning :global(svg),
    .security-note :global(svg) {
        flex-shrink: 0;
    }

    .warning p {
        margin-top: 6px;
    }

    .delete-card {
        padding: 26px;
        border: 1px solid #b4231835;
        border-radius: 8px;
    }

    .card-heading {
        display: flex;
        align-items: center;
        gap: 12px;
        color: #b42318;
        margin-bottom: 18px;
    }

    ul {
        list-style: disc;
        padding-left: 22px;
        margin: 16px 0 26px;
        font-size: 14px;
        line-height: 2;
    }

    form {
        display: flex;
        flex-direction: column;
        gap: 14px;
        border-top: 1px solid #0002;
        padding-top: 24px;
    }

    label {
        font-size: 14px;
        font-weight: 500;
    }

    input[type="text"] {
        width: 100%;
        padding: 13px;
        border: 1px solid #0003;
        border-radius: 6px;
        background: var(--color-off-white);
        color: var(--color-charcoal);
    }

    input[type="text"]:focus {
        outline: 2px solid var(--color-sage);
        outline-offset: 2px;
    }

    .checkbox-label {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        font-size: 13px;
        line-height: 1.6;
    }

    input[type="checkbox"] {
        width: 17px;
        height: 17px;
        margin-top: 3px;
        flex-shrink: 0;
        accent-color: var(--color-charcoal);
    }

    .danger-button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 13px 18px;
        border-radius: 6px;
        background: #b42318;
        color: white;
        font-size: 14px;
        cursor: pointer;
    }

    form .danger-button {
        align-self: flex-start;
        margin-top: 8px;
    }

    button:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }

    .security-note {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        margin-top: 24px;
        padding: 18px;
        border-radius: 8px;
        background: var(--color-sage);
    }

    dialog {
        position: fixed;
        inset: 0;
        margin: auto;
        width: min(440px, calc(100% - 32px));
        max-height: calc(100dvh - 32px);
        overflow-y: auto;
        padding: 28px;
        border: 1px solid #0002;
        border-radius: 12px;
        background: var(--color-off-white);
        color: var(--color-charcoal);
        box-shadow: 0 20px 60px #0003;
    }

    dialog::backdrop {
        background: #2a2e3870;
        backdrop-filter: blur(4px);
    }

    .dialog-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        color: #b42318;
        margin-bottom: 20px;
    }

    .close-button {
        cursor: pointer;
        color: var(--color-charcoal);
    }

    dialog p {
        margin-top: 14px;
    }

    .dialog-actions {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-top: 24px;
    }

    .secondary-button {
        padding: 13px;
        border: 1px solid #0003;
        border-radius: 6px;
        font-size: 14px;
        cursor: pointer;
    }

    @media (max-width: 480px) {
        .delete-card {
            padding: 18px;
        }

        .dialog-actions {
            grid-template-columns: 1fr;
        }

        form .danger-button {
            width: 100%;
        }
    }

    .delete-confirm-form {
        margin-top: 20px;
        padding-top: 0;
        border-top: 0;
    }

    input[type="password"] {
        width: 100%;
        padding: 13px;
        border: 1px solid #0003;
        border-radius: 6px;
        background: var(--color-off-white);
        color: var(--color-charcoal);
    }

    input[type="password"]:focus {
        outline: 2px solid var(--color-sage);
        outline-offset: 2px;
    }

    .delete-confirm-form .dialog-actions {
        margin-top: 8px;
    }

    .delete-confirm-form .danger-button {
        width: 100%;
        margin-top: 0;
        align-self: stretch;
    }

    .error-message {
        color: #b42318;
        font-size: 13px;
    }

</style>
