<script>
    import * as m from '$lib/paraglide/messages.js';
    import { getLocale } from '$lib/paraglide/runtime.js';
    let { embedded = false } = $props();
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { API_URL, localizedUrl } from '$lib/api.js';
    import {
        Crown, BriefcaseBusiness, Check,
        RefreshCw, ShieldCheck, Clock, X, AlertCircle
    } from '@lucide/svelte';

    let plans = $state([]);
    let membership = $state(null);
    let loading = $state(true);
    let error = $state('');

    let confirmationDialog = $state(null);
    let selectedPlan = $state(null);
    let action = $state('upgrade');
    let submitting = $state(false);
    let refreshing = false;
    let active = false;
    let actionError = $state('');
    let success = $state('');

    function openConfirmation(type, plan = null) {
        if (submitting || refreshing) return;
        actionError = '';
        success = '';
        action = type;
        selectedPlan = plan;
        confirmationDialog?.showModal();
    }

    function closeConfirmation() {
        if (!submitting) {
            confirmationDialog?.close();
        }
    }

    async function confirmSubscription() {
        if (submitting || refreshing) return;

        submitting = true;
        actionError = '';
        success = '';

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                confirmationDialog?.close();
                await goto('/auth/login');
                return;
            }

            const upgrading = action === 'upgrade';

            const response = await fetch(
                localizedUrl('/api/users/me/subscription'),
                {
                    method: upgrading ? 'POST' : 'DELETE',
                    headers: {
                        Authorization: `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    ...(upgrading
                        ? { body: JSON.stringify({ plan: 'premium' }) }
                        : {})
                }
            );

            if (response.status === 401) {
                confirmationDialog?.close();
                await goto('/auth/login');
                return;
            }

            if (response.status === 403) {
                actionError = m.subscription_verify_email();
                return;
            }

            if (response.status === 409) {
                actionError = m.subscription_already_owned();
                return;
            }

            if (!response.ok) {
                throw new Error('Subscription request failed');
            }

            membership = await response.json();

            success = upgrading
                ? m.subscription_request_saved()
                : action === 'withdraw'
                    ? m.subscription_request_withdrawn()
                    : m.subscription_cancelled();

            confirmationDialog?.close();

        } catch (e) {
            actionError = m.subscription_action_error();
            console.error(e);
        } finally {
            submitting = false;
        }
    }

    async function loadSubscription() {
        loading = true;
        error = '';

        try {
            const token = localStorage.getItem('token');

            if (!token) {
                await goto('/auth/login');
                return;
            }

            const [plansResponse, membershipResponse] =
                await Promise.all([
                    fetch(localizedUrl('/api/plans'), {
                        cache: 'no-store'
                    }),
                    fetch(localizedUrl('/api/users/me/subscription'), {
                        headers: {
                            Authorization: `Bearer ${token}`
                        },
                        cache: 'no-store'
                    })
                ]);

            if (!plansResponse.ok || !membershipResponse.ok) {
                throw new Error('API request failed');
            }

            plans = await plansResponse.json();
            membership = await membershipResponse.json();

        } catch (e) {
            error = m.subscription_load_error();
            console.error(e);
        } finally {
            loading = false;
        }
    }

    function formattingLocale() {
        return {
            de: 'de-DE',
            sq: 'sq-AL',
            en: 'en-GB'
        }[getLocale()] ?? 'de-DE';
    }

    function formatPrice(price) {
        return new Intl.NumberFormat(formattingLocale()).format(price);
    }

    function formatDate(value) {
        if (!value) return '';
        const date = new Date(value);
        return Number.isNaN(date.getTime())
            ? value
            : date.toLocaleDateString(formattingLocale());
    }

    async function refreshMembership() {
        if (
            !active ||
            refreshing ||
            loading ||
            submitting ||
            confirmationDialog?.open ||
            document.visibilityState !== 'visible'
        ) return;

        const token = localStorage.getItem('token');
        if (!token) return;

        refreshing = true;

        try {
            const response = await fetch(
                localizedUrl('/api/users/me/subscription'),
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    },
                    cache: 'no-store'
                }
            );

            if (!response.ok) return;

            const data = await response.json();

            if (
                !active ||
                submitting ||
                localStorage.getItem('token') !== token ||
                !data?.plan
            ) return;

            const wasPending = Boolean(membership?.pending);
            const previousPlan = membership?.plan?.code;

            membership = data;

            if (
                wasPending &&
                previousPlan !== 'premium' &&
                data.plan.code === 'premium'
            ) {
                success = m.subscription_activated();
            } else if (
                previousPlan === 'premium' &&
                data.plan.code === 'basic'
            ) {
                success = m.subscription_expired();
            }

        } catch (e) {
            console.error('Subscription refresh failed', e);
        } finally {
            refreshing = false;
        }
    }

    onMount(() => {
        active = true;
        loadSubscription();

        const timer = setInterval(refreshMembership, 15000);

        window.addEventListener('online', refreshMembership);

        document.addEventListener(
            'visibilitychange', refreshMembership
        );

        return () => {
            active = false;
            clearInterval(timer);

            window.removeEventListener(
                'online', refreshMembership
            );

            document.removeEventListener(
                'visibilitychange', refreshMembership
            );
        };
    });
</script>

<svelte:head>
    <title>{m.settings_subscription()} | NextJob</title>
</svelte:head>

<section class="subscription-page" class:embedded>
    <header class="page-header">
        <div>
            <span class="eyebrow">NEXTJOB / {m.subscription_membership()}</span>
            <h1>{m.subscription_your_plan()}</h1>
            <p>{m.subscription_description()}</p>
        </div>

        <button
            class="refresh-button"
            onclick={loadSubscription}
            disabled={loading}
            aria-label={m.subscription_refresh()}
        >
            <RefreshCw size={20} />
        </button>
    </header>

    {#if loading}
        <p class="notice">{m.subscription_loading()}</p>
    {:else if error}
        <p class="error" role="alert">{error}</p>
    {:else if membership}

        <div class="current-plan">
            <ShieldCheck size={30} strokeWidth={1.5} />

            <div>
                <small>{m.subscription_current_heading()}</small>
                <h3>{membership.plan?.name_localized
                    ?? membership.plan?.name}</h3>

                {#if membership.subscription?.ends_at}
                    <p>
                        {m.subscription_valid_until()}
                        {formatDate(membership.subscription.ends_at)}
                    </p>
                {/if}

                {#if membership.subscription?.status === 'canceled'}
                    <p>{m.subscription_cancelled_notice()}</p>
                {/if}
            </div>
        </div>

        {#if membership.pending}
            <div class="pending-notice">
                <Clock size={20} />
                <div class="pending-content">
                    <span>
                        {m.subscription_pending_notice()}
                    </span>
                    <button
                        class="text-button"
                        onclick={() => openConfirmation('withdraw')}
                    >
                        {m.subscription_withdraw()}
                    </button>
                </div>
            </div>
        {/if}

        <div class="plans-grid">
            {#each plans as plan (plan.plan_id)}
                <article
                    class="plan-card"
                    class:premium={plan.code === 'premium'}
                >
                    <div class="plan-icon">
                        {#if plan.code === 'premium'}
                            <Crown size={26} strokeWidth={1.5} />
                        {:else}
                            <BriefcaseBusiness size={26} strokeWidth={1.5} />
                        {/if}
                    </div>

                    <h2>{plan.name_localized ?? plan.name}</h2>

                    <div class="price">
                        {formatPrice(plan.price_lek)} ALL
                    </div>

                    <p class="billing">
                        {plan.billing_period === 'month'
                            ? m.subscription_per_month()
                            : plan.billing_period === 'year'
                                ? m.subscription_per_year()
                                : m.subscription_free()}
                    </p>

                    <div class="description">
                        <Check size={19} />
                        <p>
                            {plan.description_localized
                                ?? plan.description}
                        </p>
                    </div>

                    <div class="plan-footer">
                        {#if membership.plan?.code === plan.code}
                            <span class="current-label">
                                <Check size={17} />
                                {m.subscription_current_plan()}
                            </span>
                        {:else if membership.pending?.plan_code === plan.code}
                            <span class="current-label">
                                {m.subscription_pending()}
                            </span>
                        {:else}
                            <button
                                class="plan-button"
                                disabled={
                                    Boolean(membership.pending) ||
                                    membership.subscription?.status === 'canceled'
                                }
                                onclick={() => openConfirmation(
                                    plan.code === 'premium'
                                        ? 'upgrade'
                                        : 'cancel',
                                    plan
                                )}
                            >
                                {plan.code === 'premium'
                                    ? m.subscription_request_premium()
                                    : m.subscription_switch_basic()}
                            </button>
                        {/if}
                    </div>
                </article>
            {/each}
        </div>

        {#if success}
            <p class="success-message" role="status">
                <Check size={18} />
                {success}
            </p>
        {/if}

        <p class="footnote">
            {m.subscription_payment_note()}
        </p>
    {/if}
    <dialog
        bind:this={confirmationDialog}
        class="confirmation-dialog"
        aria-labelledby="confirmation-title"
        oncancel={(event) => {
            if (submitting) event.preventDefault();
        }}
    >
        <div class="dialog-header">
            <div class="dialog-icon">
                {#if action === 'upgrade'}
                    <Crown size={26} />
                {:else}
                    <AlertCircle size={26} />
                {/if}
            </div>

            <button
                class="close-button"
                onclick={closeConfirmation}
                disabled={submitting}
                aria-label={m.subscription_close()}
            >
                <X size={22} />
            </button>
        </div>

        <h2 id="confirmation-title">
            {action === 'upgrade'
                ? m.subscription_request_premium()
                : action === 'withdraw'
                    ? m.subscription_withdraw()
                    : m.subscription_cancel()}
        </h2>

        {#if action === 'upgrade'}
            <p>
                {m.subscription_premium_description()}
            </p>

            {#if selectedPlan}
                <div class="order-summary">
                    <span>{selectedPlan.name_localized ?? selectedPlan.name}</span>
                    <strong>
                        {formatPrice(selectedPlan.price_lek)} ALL
                    </strong>
                    <small>
                        {selectedPlan.billing_period === 'year'
                            ? m.subscription_per_year()
                            : m.subscription_per_month()}
                    </small>
                </div>
            {/if}

            <p>
                {m.subscription_activation_note()}
            </p>

        {:else if action === 'withdraw'}
            <p>
                {m.subscription_withdraw_question()}
            </p>

        {:else}
            <p>
                {m.subscription_cancel_question()}
            </p>

            {#if membership?.subscription?.ends_at}
                <div class="order-summary">
                    <span>{m.subscription_premium_until()}</span>
                    <strong>
                        {formatDate(membership.subscription.ends_at)}
                    </strong>
                </div>
            {/if}
        {/if}

        {#if action === 'upgrade'}
            <div class="availability-notice">
                <AlertCircle size={18} />
                <span>
                    {m.subscription_no_charge()}
                </span>
            </div>
        {/if}

        {#if actionError}
            <p class="error" role="alert">{actionError}</p>
        {/if}

        <div class="dialog-actions">
            <button
                class="secondary-button"
                onclick={closeConfirmation}
                disabled={submitting}
                autofocus
            >
                {m.subscription_abort()}
            </button>

            <button
                class="plan-button"
                onclick={confirmSubscription}
                disabled={submitting}
            >
                {submitting
                    ? m.subscription_processing()
                    : action === 'upgrade'
                        ? m.subscription_request_premium()
                        : action === 'withdraw'
                            ? m.subscription_withdraw()
                            : m.subscription_confirm_cancel()}
            </button>
        </div>
    </dialog>
</section>

<style>
    .subscription-page {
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
        font-size: 14px;
        opacity: 0.65;
    }

    .refresh-button {
        padding: 12px;
        border: 1px solid #0002;
        border-radius: 6px;
        cursor: pointer;
    }

    .refresh-button:hover:not(:disabled) {
        background: var(--color-sage);
    }

    .current-plan {
        display: flex;
        align-items: center;
        gap: 20px;
        padding: 24px;
        border-radius: 8px;
        background: var(--color-sage);
        margin-bottom: 28px;
    }

    .current-plan small {
        font-size: 11px;
        letter-spacing: 0.12em;
    }

    .current-plan h3 {
        font-size: 24px;
        margin: 5px 0;
    }

    .current-plan p {
        font-size: 13px;
    }

    .plans-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 24px;
    }

    .plan-card {
        display: flex;
        flex-direction: column;
        padding: 32px;
        border: 1px solid #0002;
        border-radius: 8px;
        background: var(--color-off-white);
    }

    .plan-card.premium {
        border-color: var(--color-fresh);
        background: color-mix(
            in srgb,
            var(--color-sage) 20%,
            var(--color-off-white)
        );
    }

    .plan-icon {
        display: grid;
        place-items: center;
        width: 52px;
        height: 52px;
        border-radius: 50%;
        background: var(--color-sage);
        margin-bottom: 24px;
    }

    h2 {
        font-size: 24px;
        margin-bottom: 16px;
    }

    .price {
        font-family: var(--font-display);
        font-size: clamp(28px, 4vw, 40px);
        font-weight: 700;
    }

    .billing {
        font-size: 13px;
        opacity: 0.65;
        margin-top: 5px;
    }

    .description {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        margin: 25px 0;
        padding-top: 24px;
        border-top: 1px solid #0002;
        font-size: 14px;
        line-height: 1.6;
    }

    .description :global(svg) {
        flex-shrink: 0;
    }

    .plan-footer {
        margin-top: auto;
        padding-top: 15px;
    }

    .plan-button,
    .current-label {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        width: 100%;
        padding: 14px;
        border-radius: 6px;
        font-size: 14px;
        font-weight: 600;
    }

    .plan-button {
        background: var(--color-charcoal);
        color: var(--color-off-white);
    }

    .current-label {
        background: var(--color-sage);
    }

    button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .pending-notice {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 16px;
        margin-bottom: 24px;
        border: 1px solid var(--color-sage);
        border-radius: 6px;
        font-size: 14px;
    }

    .notice,
    .footnote {
        padding: 24px 0;
        font-size: 13px;
        opacity: 0.65;
        text-align: center;
    }

    .error {
        color: #b42318;
        padding: 20px 0;
    }

    @media (max-width: 650px) {
        .subscription-page {
            padding: 35px 20px 60px;
        }

        .plans-grid {
            grid-template-columns: 1fr;
        }

        .plan-card {
            padding: 24px;
        }
    }

    .subscription-page.embedded {
        padding: 0;
        min-height: auto;
        max-width: none;
    }

    .embedded h1 {
        font-size: 26px;
    }

    .embedded .plans-grid {
        grid-template-columns: repeat(
            auto-fit, minmax(min(240px, 100%), 1fr)
        );
    }

    .confirmation-dialog {
        position: fixed;
        inset: 0;
        margin: auto;
        width: min(460px, calc(100% - 32px));
        max-height: calc(100dvh - 32px);
        overflow-y: auto;
        padding: 30px;
        border: 1px solid #0002;
        border-radius: 12px;
        background: var(--color-off-white);
        color: var(--color-charcoal);
        box-shadow: 0 20px 60px #0003;
    }

    .confirmation-dialog::backdrop {
        background: #2a2e3870;
        backdrop-filter: blur(4px);
    }

    .dialog-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 20px;
    }

    .dialog-icon {
        display: grid;
        place-items: center;
        width: 52px;
        height: 52px;
        border-radius: 50%;
        background: var(--color-sage);
    }

    .close-button {
        padding: 6px;
        cursor: pointer;
    }

    .confirmation-dialog p {
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 16px;
    }

    .order-summary {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 20px;
        margin: 20px 0;
        border-radius: 8px;
        background: var(--color-sage);
    }

    .order-summary strong {
        font-size: 24px;
    }

    .success-message {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 16px;
        margin-top: 20px;
        background: color-mix(
            in srgb,
            var(--color-sage) 30%,
            transparent
        );
        border-radius: 6px;
        font-size: 14px;
    }

    .availability-notice {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        padding: 14px;
        border: 1px solid #0002;
        border-radius: 6px;
        font-size: 12px;
        line-height: 1.5;
    }

    .availability-notice :global(svg) {
        flex-shrink: 0;
    }

    .dialog-actions {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-top: 24px;
    }

    .secondary-button {
        padding: 14px;
        border: 1px solid #0003;
        border-radius: 6px;
        font-size: 14px;
        cursor: pointer;
    }

    .pending-content {
        display: flex;
        flex-direction: column;
        gap: 8px;
    }

    .text-button {
        text-align: left;
        text-decoration: underline;
        font-size: 13px;
        cursor: pointer;
    }

    @media (max-width: 480px) {
        .confirmation-dialog {
            padding: 22px;
        }

        .dialog-actions {
            grid-template-columns: 1fr;
        }
    }
</style>
