<script>
    import * as m from '$lib/paraglide/messages.js';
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
            error = m.security_error_min_length();
            return;
        }

        if (newPassword !== confirmPassword) {
            error = m.security_error_mismatch();
            return;
        }

        if (currentPassword === newPassword) {
            error = m.security_error_same_password();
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
                    ? m.security_error_wrong_password()
                    : m.security_error_change_failed();
                return;
            }

            if (!data.changed || !data.token) {
                error = m.security_error_confirmation();
                return;
            }

            localStorage.setItem('token', data.token);

            resetForm();
            success = m.security_password_changed();
        } catch {
            error = m.security_error_connection();
        } finally {
            loading = false;
        }
    }

</script>

<svelte:head>
    <title>{m.settings_security()} | NextJob</title>
</svelte:head>

<section class="security-page">
    <header>
        <h2>{m.settings_security()}</h2>
        <p>{m.security_description()}</p>
    </header>

    <article class="security-card">
        <div class="card-icon">
            <LockKeyhole size={24} strokeWidth={1.5} />
        </div>

        <div class="card-content">
            <h3>{m.security_change_password()}</h3>
            <p>{m.security_change_description()}</p>

            {#if !showForm}
                <button
                    type="button"
                    onclick={() => {
                        success = '';
                        showForm = true;
                    }}
                >
                    {m.security_change_password()}
                </button>
            {:else}
                <form class="password-form" onsubmit={changePassword}>
                    <label for="current-password">
                        {m.security_current_password()}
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
                        {m.security_new_password()}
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
                        {m.security_confirm_password()}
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
                        {m.security_sessions_notice()}
                    </small>

                    {#if error}
                        <p class="error-message" role="alert">
                            {error}
                        </p>
                    {/if}

                    <div class="form-actions">
                        <button type="submit" disabled={loading}>
                            {loading ? m.security_saving() : m.security_save_password()}
                        </button>

                        <button
                            type="button"
                            class="cancel-button"
                            onclick={resetForm}
                            disabled={loading}
                        >
                            {m.security_cancel()}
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
            <h3>{m.security_reset_password()}</h3>
            <p>{m.security_reset_description()}</p>

            <a href="/auth/passwort-vergessen">
                {m.security_reset_password()}
                <ArrowUpRight size={16} />
            </a>
        </div>
    </article>

    <div class="security-tip">
        <ShieldCheck size={24} strokeWidth={1.5} />
        <div>
            <strong>{m.security_tip_title()}</strong>
            <p>{m.security_tip_description()}</p>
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
