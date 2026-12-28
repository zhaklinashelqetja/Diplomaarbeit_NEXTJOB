
<script>
    import { saveEmailLanguage } from '$lib/emailLanguage.js';
    import * as m from '$lib/paraglide/messages.js';
    import { getLocale, setLocale } from '$lib/paraglide/runtime.js';
    import { currentUser, isLoggedIn } from '$lib/auth.js';
    import { Globe, Mail, MapPin } from '@lucide/svelte';

    let selectedLocale = $state(getLocale());

    function changeLanguage(event) {
        const locale = event.currentTarget.value;

        if (selectedLocale === locale) return;

        void saveEmailLanguage(locale);
        setLocale(locale);
        selectedLocale = locale;
    }

    const linkClass =
        'w-fit text-sm text-[#2A2E38]/70 transition-colors duration-200 hover:text-[#62AA97] hover:underline underline-offset-4';
</script>

<footer
    class="border-t border-[#2A2E38]/10 bg-[#F5F1EE] text-[#2A2E38]"
    style="font-family: var(--font-body);"
>
    <div class="mx-auto max-w-7xl px-6 lg:px-8">

        <!-- Footer navigation -->
        <div class="grid grid-cols-1 gap-10 py-12 sm:grid-cols-2 lg:grid-cols-4">

            <!-- Plattform -->
            <div class="flex flex-col gap-3">
                <h2 class="mb-2 text-sm font-bold">
                    {m.landing_footer_platform()}
                </h2>

                <a href="/suche?type=jobs" class={linkClass}>
                    {m.nav_jobs()}
                </a>

                <a href="/suche?type=users" class={linkClass}>
                    {m.footer_find_people()}
                </a>

                {#if $currentUser?.account_type === 'jobgeber'}
                    <a href="/jobgeber/hauptseite" class={linkClass}>
                        {m.nav_my_area()}
                    </a>
                {:else if $currentUser?.account_type === 'jobnehmer'}
                    <a href="/jobnehmer/hauptseite" class={linkClass}>
                        {m.nav_my_area()}
                    </a>

                    <a href="/jobnehmer/saved" class={linkClass}>
                        {m.footer_saved_jobs()}
                    </a>
                {/if}

                <a href="/leaderboard" class={linkClass}>
                    {m.landing_footer_leaderboard()}
                </a>

                <a href="/abonnement" class={linkClass}>
                    {m.footer_subscriptions()}
                </a>
            </div>

            <!-- Informationen -->
            <div class="flex flex-col gap-3">
                <h2 class="mb-2 text-sm font-bold">
                    {m.landing_footer_information()}
                </h2>

                <a href="/landing#how-it-works" class={linkClass}>
                    {m.landing_footer_how()}
                </a>

                <a href="/landing#categories" class={linkClass}>
                    {m.landing_footer_services()}
                </a>

                <a href="/landing#jobgeber" class={linkClass}>
                    {m.footer_for_employers()}
                </a>

                <a href="/landing#jobnehmer" class={linkClass}>
                    {m.footer_for_workers()}
                </a>

                <a href="/landing#faq" class={linkClass}>
                    {m.footer_faq()}
                </a>
            </div>

            <!-- Account -->
            <div class="flex flex-col gap-3">
                <h2 class="mb-2 text-sm font-bold">
                    {m.landing_footer_account()}
                </h2>

                {#if $isLoggedIn}
                    <a href="/einstellungen" class={linkClass}>
                        {m.footer_settings()}
                    </a>

                    {#if $currentUser?.account_type !== 'admin'}
                        <a href="/chat" class={linkClass}>
                            {m.nav_messages()}
                        </a>

                        <a href="/benachrichtigungen" class={linkClass}>
                            {m.nav_notifications()}
                        </a>
                    {/if}

                    <a href="/einstellungen/sicherheit" class={linkClass}>
                        {m.footer_security()}
                    </a>

                    <a href="/einstellungen/installation" class={linkClass}>
                        {m.footer_install_app()}
                    </a>
                {:else}
                    <a href="/auth/login" class={linkClass}>
                        {m.nav_login()}
                    </a>

                    <a href="/auth/register" class={linkClass}>
                        {m.nav_register()}
                    </a>

                    <a href="/auth/passwort-vergessen" class={linkClass}>
                        {m.footer_forgot_password()}
                    </a>
                {/if}
            </div>

            <!-- Kontakt -->
            <div class="flex min-w-0 flex-col gap-4">
                <h2 class="mb-1 text-sm font-bold">
                    {m.footer_kontakt()}
                </h2>

                <p class="text-sm leading-relaxed text-[#2A2E38]/65">
                    {m.landing_footer_text()}
                </p>

                <a
                    href="mailto:nextjob.team26@gmail.com"
                    class="flex items-center gap-2 break-all text-sm text-[#2A2E38]/70 transition-colors hover:text-[#62AA97]"
                >
                    <Mail size={16} class="shrink-0" />
                    nextjob.team26@gmail.com
                </a>

                <div class="flex items-center gap-2 text-sm text-[#2A2E38]/70">
                    <MapPin size={16} />
                    Shkodër, Shqipëri
                </div>
            </div>

        </div>

        <!-- Bottom bar -->
        <div class="flex flex-col gap-5 border-t border-[#2A2E38]/15 py-6 md:flex-row md:items-center md:justify-between">

            <div class="flex flex-wrap items-center gap-x-5 gap-y-3">
                <a href="/" aria-label={m.nav_home_aria()}>
                    <img
                        src="/images/nextjob-logo.png"
                        alt="NextJob"
                        class="h-9 w-auto object-contain"
                    />
                </a>

                <div class="text-xs leading-relaxed text-[#2A2E38]/60">
                    <p>© {new Date().getFullYear()} NextJob</p>
                    <p>{m.footer_rights()}</p>
                </div>
            </div>

            <div class="flex flex-wrap items-center gap-6">

                <!-- Instagram -->
                <a
                    href="https://www.instagram.com/nextjob_htl/"
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label="NextJob Instagram"
                    class="flex h-10 w-10 items-center justify-center rounded-full border border-[#2A2E38]/15 transition-colors hover:border-[#62AA97] hover:bg-[#62AA97]/10 hover:text-[#62AA97]"
                >
                    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="20"
        height="20"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.7"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
    >
        <rect x="2" y="2" width="20" height="20" rx="5" />
        <circle cx="12" cy="12" r="4" />
        <circle cx="18" cy="6" r="1" fill="currentColor" stroke="none" />
    </svg>
                </a>

                <!-- Language selector -->
                <div class="flex items-center gap-2">
                    <Globe size={19} strokeWidth={1.7} />

                    <select
                        value={selectedLocale}
                        onchange={changeLanguage}
                        aria-label={m.nav_language_label()}
                        class="cursor-pointer rounded-md bg-transparent py-2 pr-2 text-sm font-medium outline-none transition-colors hover:text-[#62AA97] focus-visible:ring-2 focus-visible:ring-[#62AA97]"
                    >
                        <option value="de">Deutsch</option>
                        <option value="sq">Shqip</option>
                        <option value="en">English</option>
                    </select>
                </div>

            </div>
        </div>
    </div>
</footer>
