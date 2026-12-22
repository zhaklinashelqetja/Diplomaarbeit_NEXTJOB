<script>
    import * as m from '$lib/paraglide/messages.js';
    import { currentUser, authLoading } from '$lib/auth.js';
    import { API_URL } from '$lib/api.js';
    import {
        UserRound, Mail, ShieldCheck,
        AlertCircle, ArrowUpRight
    } from '@lucide/svelte';

    let user = $derived($currentUser);

    let fullName = $derived(
        `${user?.first_name ?? ''} ${user?.last_name ?? ''}`.trim()
    );

    let initials = $derived(
        `${user?.first_name?.charAt(0) ?? ''}${user?.last_name?.charAt(0) ?? ''}`.toUpperCase()
    );

    let avatar = $derived.by(() => {
        if (!user?.avatar_path) return '';

        try {
            return new URL(user.avatar_path, API_URL).href;
        } catch {
            return '';
        }
    });

    let failedAvatar = $state('');
</script>

<svelte:head>
    <title>{m.settings_my_account()} | NextJob</title>
</svelte:head>

<div class="account-page">
    <header>
        <h2>{m.settings_my_account()}</h2>
        <p>{m.settings_account_description()}</p>
    </header>

    {#if $authLoading}
        <p class="notice">{m.settings_account_loading()}</p>
    {:else if user}
        <div class="profile-summary">
            <div class="avatar">
                {#if avatar && failedAvatar !== avatar}
                    <img
                        src={avatar}
                        alt={m.profile_image_alt()}
                        onerror={() => failedAvatar = avatar}
                    />
                {:else if initials}
                    {initials}
                {:else}
                    <UserRound size={32} />
                {/if}
            </div>

            <div>
                <h3>{fullName}</h3>
                <p>
                    {user.account_type === 'jobnehmer'
                        ? m.public_profile_worker()
                        : user.account_type === 'jobgeber'
                            ? m.public_profile_employer()
                            : m.settings_user()}
                </p>
            </div>
        </div>

        <div class="account-details">
            <div class="field">
                <span class="field-label">{m.settings_first_name()}</span>
                <p>{user.first_name || '–'}</p>
            </div>

            <div class="field">
                <span class="field-label">{m.settings_last_name()}</span>
                <p>{user.last_name || '–'}</p>
            </div>

            <div class="field full-width">
                <span class="field-label">{m.settings_email_address()}</span>
                <p class="email">
                    <Mail size={17} />
                    {user.email || '–'}
                </p>
            </div>

            <div class="field full-width">
                <span class="field-label">{m.settings_email_verification()}</span>

                {#if user.is_verified}
                    <div class="verified">
                        <ShieldCheck size={19} />
                        {m.settings_email_verified()}
                    </div>
                {:else}
                    <div class="unverified">
                        <AlertCircle size={19} />
                        {m.settings_email_unverified()}
                    </div>

                    <a
                        href="/auth/verifizierung"
                        class="verify-link"
                    >
                        {m.settings_verify_now()}
                        <ArrowUpRight size={16} />
                    </a>
                {/if}
            </div>
        </div>

        {#if user.account_type === 'jobnehmer'}
            <a
                href="/jobnehmer/profil"
                class="profile-button"
            >
                {m.settings_edit_profile()}
                <ArrowUpRight size={18} />
            </a>
        {/if}
    {:else}
        <p class="notice" role="status">
            {m.settings_account_unavailable()}
        </p>
    {/if}
</div>

<style>
    header {
        margin-bottom: 30px;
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

    .profile-summary {
        display: flex;
        align-items: center;
        gap: 20px;
        padding: 24px;
        background: color-mix(
            in srgb,
            var(--color-sage) 35%,
            transparent
        );
        border-radius: 8px;
        margin-bottom: 30px;
    }

    .avatar {
        display: grid;
        place-items: center;
        width: 76px;
        height: 76px;
        flex-shrink: 0;
        border-radius: 50%;
        overflow: hidden;
        background: var(--color-sage);
        font-size: 26px;
        font-weight: 600;
    }

    .avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    h3 {
        font-size: 22px;
        overflow-wrap: anywhere;
    }

    .profile-summary p {
        font-size: 13px;
        margin-top: 5px;
        opacity: 0.7;
    }

    .account-details {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 24px;
    }

    .field {
        min-width: 0;
        padding-bottom: 20px;
        border-bottom: 1px solid #0002;
    }

    .full-width {
        grid-column: 1 / -1;
    }

    .field-label {
        display: block;
        font-size: 12px;
        opacity: 0.65;
        margin-bottom: 10px;
    }

    .field p {
        font-size: 15px;
        overflow-wrap: anywhere;
    }

    .email,
    .verified,
    .unverified {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
    }

    .verified {
        color: #286b58;
    }

    .unverified {
        color: #a16207;
    }

    .verify-link {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        margin-top: 12px;
        font-size: 13px;
        text-decoration: underline;
    }

    .profile-button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 15px;
        margin-top: 28px;
        padding: 13px 20px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        border-radius: 6px;
        text-decoration: none;
        font-size: 14px;
        transition: background 0.2s;
    }

    .profile-button:hover {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    .notice {
        padding: 30px 0;
        font-size: 14px;
        opacity: 0.65;
    }

    @media (max-width: 500px) {
        .account-details {
            grid-template-columns: 1fr;
        }

        .profile-summary {
            padding: 16px;
            gap: 12px;
        }

        .avatar {
            width: 60px;
            height: 60px;
        }

        h3 {
            font-size: 18px;
        }
    }
</style>
