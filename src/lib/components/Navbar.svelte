<script>
    import { goto } from '$app/navigation';
    import { saveEmailLanguage } from '$lib/emailLanguage.js';
    import {
        showDesktopNotificationOnce
    } from '$lib/desktopNotifications.js';

    import { API_URL, localizedUrl } from '$lib/api.js';
    import { resolve } from '$app/paths';
    import { page } from '$app/state';
    import * as m from '$lib/paraglide/messages.js';
    import { getLocale, setLocale } from '$lib/paraglide/runtime.js';
    import { isLoggedIn, currentUser, logout } from '$lib/auth.js';

    import {
        House, BriefcaseBusiness, MessageCircle, Bell,
        UserRound, Menu, X, ChevronDown, ArrowUpRight,
        LogOut, Search, Info, ShieldCheck, Settings
    } from '@lucide/svelte';


    let unreadNotifications = $state(0);
    let unreadMessages = $state(0);

    $effect(() => {
        const loggedIn = $isLoggedIn;
        const userId = $currentUser?.user_id;

        let active = true;
        let pending = false;
        let refreshAgain = false;

        unreadMessages = 0;

        if (!loggedIn || !userId || $currentUser?.is_admin) return;

        async function refreshMessages() {
            if (!active) return;

            if (pending) {
                refreshAgain = true;
                return;
            }

            pending = true;

            try {
                const token = localStorage.getItem('token');
                if (!token) return;

                const response = await fetch(
                    `${API_URL}/api/messages/conversations`,
                    {
                        headers: {
                            Authorization: `Bearer ${token}`
                        },
                        cache: 'no-store'
                    }
                );

                if (!response.ok) return;

                const data = await response.json();

                if (active && Array.isArray(data)) {
                    unreadMessages = data.reduce(
                        (total, conversation) =>
                            total + (Number(conversation.unread) || 0),
                        0
                    );
                }
            } catch (error) {
                console.error('Message refresh failed:', error);
            } finally {
                pending = false;

                if (active && refreshAgain) {
                    refreshAgain = false;
                    refreshMessages();
                }
            }
        }

        refreshMessages();

        const timer = setInterval(refreshMessages, 15000);

        window.addEventListener(
            'messages-updated',
            refreshMessages
        );

        return () => {
            active = false;
            clearInterval(timer);

            window.removeEventListener(
                'messages-updated',
                refreshMessages
            );
        };
    });

    $effect(() => {
        const loggedIn = $isLoggedIn;
        const userId = $currentUser?.user_id;
        let active = true;
        let pending = false;

        unreadNotifications = 0;

        if (!loggedIn || !userId || $currentUser?.is_admin) return;

        let initialized = false;
        let latestNotificationId = 0;

        async function refreshNotifications() {
            if (pending) return;
            pending = true;

            try {
                const token = localStorage.getItem('token');
                if (!token) return;

                const response = await fetch(
                    `${API_URL}/api/notifications?unread=1`,
                    {
                        headers: {
                            Authorization: `Bearer ${token}`
                        },
                        cache: 'no-store'
                    }
                );

                if (!response.ok) return;

                const data = await response.json();

                if (active && Array.isArray(data)) {
                    unreadNotifications = data.length;

                    const newestId = Math.max(
                        latestNotificationId,
                        ...data.map(item =>
                            Number(item.notification_id) || 0
                        )
                    );

                    if (initialized) {
                        const newNotifications = data.filter(item =>
                            Number(item.notification_id) >
                                latestNotificationId
                        );

                        newNotifications.sort(
                            (a, b) => Number(a.notification_id) -
                                      Number(b.notification_id)
                        );

                        for (const item of newNotifications) {
                            if (!active) break;
                            const senderId = Number(item.sender_id);

                            const isMessage =
                                item.type === 'message' &&
                                Number.isSafeInteger(senderId) &&
                                senderId > 0;

                            const targetPath = isMessage
                                ? `/chat/${senderId}`
                                : '/benachrichtigungen';

                            if (
                                isMessage &&
                                page.url.pathname === targetPath &&
                                document.visibilityState === 'visible' &&
                                document.hasFocus()
                            ) {
                                continue;
                            }

                            await showDesktopNotificationOnce(
                                userId,
                                item.notification_id,
                                'NextJob',
                                item.message_localized ??
                                    item.message ??
                                    'Neue Benachrichtigung',
                                () => {
                                    if (
                                        $currentUser?.user_id === userId
                                    ) {
                                        goto(resolve(targetPath));
                                    }
                                }
                            );
                        }
                    }

                    latestNotificationId = newestId;
                    initialized = true;
                }
            } catch (error) {
                console.error('Notification refresh failed:', error);
            } finally {
                pending = false;
            }
        }

        refreshNotifications();

        const timer = setInterval(refreshNotifications, 15000);

        window.addEventListener(
            'notifications-updated',
            refreshNotifications
        );

        return () => {
            active = false;
            clearInterval(timer);

            window.removeEventListener(
                'notifications-updated',
                refreshNotifications
            );
        };
    });

    let menuOpen = $state(false);
    let profileOpen = $state(false);
    let searchQuery = $state('');
    let searchCategory = $state('all');
    let searchOpen = $state(false);
    let selectedLocale = $state(getLocale());

    let accountType = $derived($currentUser?.account_type);

    let areaRoute = $derived(
        accountType === 'jobnehmer'
            ? '/jobnehmer/hauptseite'
            : accountType === 'jobgeber'
                ? '/jobgeber/hauptseite'
                : null
    );

    let profileRoute = $derived(
        accountType === 'jobnehmer'
            ? '/jobnehmer/profil'
            : accountType === 'jobgeber'
                ? null
                : null
    );

    let settingsLabel = $derived(
        selectedLocale === 'sq'
            ? 'Cilësimet'
            : selectedLocale === 'en'
                ? 'Settings'
                : 'Einstellungen'
    );

    let isAdmin = $derived(
        $isLoggedIn &&
        Boolean($currentUser?.is_admin) &&
        $currentUser?.email?.toLowerCase() === 'admin@nextjob.al'
    );

    let emailUnverified = $derived(
        $isLoggedIn &&
        $currentUser &&
        $currentUser.is_verified === false
    );

    let profileName = $derived(
        `${$currentUser?.first_name ?? ''} ${$currentUser?.last_name ?? ''}`.trim() ||
        $currentUser?.name ||
        $currentUser?.username ||
        $currentUser?.email?.split('@')[0] ||
        'NextJob'
    );

    let profileInitial = $derived(
        profileName.charAt(0).toUpperCase()
    );

    let profileAvatar = $derived.by(() => {
        const image = $currentUser?.avatar_path ||
            $currentUser?.profile_image ||
            $currentUser?.profile_picture ||
            $currentUser?.avatar || '';

        if (!image) return '';

        try {
            return new URL(image, API_URL).href;
        } catch {
            return '';
        }
    });

    let failedAvatar = $state('');

    function closeMenu() {
        menuOpen = false;
        profileOpen = false;
    }

    async function handleLogout() {
        const success = await logout();

        if (!success) {
            console.error('Server logout failed.');
        }

        closeMenu();
        await goto(resolve('/'));
    }

    function isActive(path) {
        return page.url.pathname === resolve(path);
    }


    let liveUsers = $state([]);
    let liveJobs = $state([]);
    let liveLoading = $state(false);
    let liveError = $state(false);

    const normalizeSearch = (value) =>
        String(value ?? '')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLocaleLowerCase()
            .trim();

    function userName(user) {
        return [user.first_name, user.last_name]
            .filter(Boolean).join(' ');
    }

    function avatarUrl(user) {
        try {
            return user.avatar_path
                ? new URL(user.avatar_path, API_URL).href
                : '';
        } catch {
            return '';
        }
    }

    function resultUrl(term, type) {
        const params = new URLSearchParams({
            q: term,
            type
        });

        return `${resolve('/suche')}?${params.toString()}`;
    }

    $effect(() => {
        const term = searchQuery.trim();
        const type = searchCategory;
        const opened = searchOpen;
        const loggedIn = $isLoggedIn;
        const locale = selectedLocale;

        liveUsers = [];
        liveJobs = [];
        liveError = false;
        liveLoading = false;

        if (!opened || term.length < 2 || isAdmin) return;

        const controller = new AbortController();
        liveLoading = true;

        async function loadUsers() {
            if (!loggedIn || type === 'jobs') return [];

            const token = localStorage.getItem('token');
            if (!token) return [];

            const url = new URL('/api/users', API_URL);
            url.searchParams.set('q', term);
            url.searchParams.set('per_page', '5');

            const response = await fetch(url, {
                headers: {
                    Authorization: `Bearer ${token}`
                },
                signal: controller.signal,
                cache: 'no-store'
            });

            if (!response.ok) throw new Error('Users');

            const data = await response.json();
            return (data.items ?? []).slice(0, 5);
        }

        async function loadJobs() {
            if (type === 'users') return [];

            const response = await fetch(
                localizedUrl(`${API_URL}/api/problems`),
                { signal: controller.signal }
            );

            if (!response.ok) throw new Error('Jobs');

            const data = await response.json();
            const jobs = Array.isArray(data)
                ? data : data.items ?? [];

            return jobs.filter(job =>
                normalizeSearch([
                    job.title_localized ?? job.title,
                    job.category_localized ?? job.category,
                    job.neighborhood
                ].join(' ')).includes(normalizeSearch(term))
            ).slice(0, 5);
        }

        const timer = setTimeout(async () => {
            const results = await Promise.allSettled([
                loadUsers(),
                loadJobs()
            ]);

            if (controller.signal.aborted) return;

            liveUsers = results[0].status === 'fulfilled'
                ? results[0].value : [];

            liveJobs = results[1].status === 'fulfilled'
                ? results[1].value : [];

            liveError = results.some(
                result => result.status === 'rejected'
            );

            liveLoading = false;
        }, 300);

        return () => {
            clearTimeout(timer);
            controller.abort();
        };
    });

    $effect(() => {
        page.url.href;
        searchOpen = false;
    });

    function closeSearchOutside(event) {
        if (
            event.target instanceof Element &&
            !event.target.closest('.search-wrapper')
        ) {
            searchOpen = false;
        }
    }

    function handleSearchKey(event) {
        if (event.key === 'Escape') {
            searchOpen = false;
        }
    }

    function submitSearch(event) {
        event.preventDefault();

        const query = searchQuery.trim();
        if (!query) return;

        const params = new URLSearchParams({
            q: query,
            type: searchCategory
        });

        searchOpen = false;
        goto(`${resolve('/suche')}?${params.toString()}`);
    }

    function selectCategory(category) {
        searchCategory = category;
    }

    function changeLanguage(locale) {
        if (selectedLocale === locale) return;

        void saveEmailLanguage(locale);
        setLocale(locale);
        selectedLocale = locale;
        searchOpen = false;
    }
</script>

<svelte:head>
    <meta name="theme-color" content="#F5F1EE" />
</svelte:head>

<svelte:window
    onclick={closeSearchOutside}
    onkeydown={handleSearchKey}
/>

<nav class="nextjob-nav">
    <div class="nav-container">

        <!-- Logo -->
        <a
            href={resolve('/')}
            class="brand"
            onclick={closeMenu}
            aria-label={m.nav_home_aria()}
        >
            <img
                src="/images/nextjob-logo.png"
                alt="NextJob Logo"
                class="brand-logo"
            />
            <span class="brand-name">NEXTJOB</span>
        </a>

        <!-- Suche -->
        {#if !isAdmin}
        <div class="search-wrapper">
            <form
                class="nav-search"
                role="search"
                onsubmit={submitSearch}
            >
                <Search
                    size={19}
                    strokeWidth={1.8}
                    class="search-icon"
                    aria-hidden="true"
                />

                <input
                    type="search"
                    bind:value={searchQuery}
                    onfocus={() => (searchOpen = true)}
                    oninput={() => (searchOpen = true)}
                    placeholder={m.search_jobs()}
                    aria-label={m.search_jobs()}
                />

                {#if searchQuery}
                    <button
                        type="button"
                        class="search-clear"
                        onclick={() => (searchQuery = '')}
                        aria-label={m.nav_search_clear()}
                    >
                        <X size={16} />
                    </button>
                {/if}

                <button
                    type="submit"
                    class="search-submit"
                    disabled={!searchQuery.trim()}
                    aria-label={m.nav_search_submit()}
                >
                    <ArrowUpRight size={19} />
                </button>
            </form>

            {#if searchOpen}
                <div class="search-panel">
                    <div class="search-panel-header">
                        <span>{m.nav_search_filter_heading()}</span>
                        <button
                            type="button"
                            onclick={() => (searchOpen = false)}
                            aria-label={m.nav_search_filter_close()}
                        >
                            <X size={15} />
                        </button>
                    </div>

                    <div class="search-filters">
                        <button
                            type="button"
                            class:chosen={searchCategory === 'all'}
                            onclick={() => selectCategory('all')}
                        >
                            {m.search_all()}
                        </button>

                        <button
                            type="button"
                            class:chosen={searchCategory === 'jobs'}
                            onclick={() => selectCategory('jobs')}
                        >
                            <BriefcaseBusiness size={15} />
                            {m.nav_jobs_short()}
                        </button>

                        <button
                            type="button"
                            class:chosen={searchCategory === 'users'}
                            onclick={() => selectCategory('users')}
                        >
                            <UserRound size={15} />
                            {m.search_users()}
                        </button>
                    </div>


                    <div class="live-results" aria-live="polite">
                        {#if searchQuery.trim().length < 2}
                            <p class="search-help">
                                {m.public_profile_minimum_hint()}
                            </p>
                        {:else if liveLoading}
                            <p class="search-help">
                                {m.search_loading()}
                            </p>
                        {:else}
                            {#if liveError}
                                <p class="search-help">
                                    {m.search_load_error()}
                                </p>
                            {/if}

                            {#if !$isLoggedIn && searchCategory !== 'jobs'}
                                <p class="search-help">
                                    {m.public_profile_login_hint()}
                                </p>
                            {/if}

                            {#if liveUsers.length > 0}
                                <div class="live-heading">
                                    {m.public_profile_people()}
                                </div>

                                {#each liveUsers as user}
                                    <a
                                        class="live-result"
                                        href={resultUrl(userName(user), 'users')}
                                        onclick={() => searchOpen = false}
                                    >
                                        <span class="live-avatar">
                                            {#if avatarUrl(user)}
                                                <img
                                                    src={avatarUrl(user)}
                                                    alt=""
                                                />
                                            {:else}
                                                {(user.first_name || '?').charAt(0)}{(user.last_name || '').charAt(0)}
                                            {/if}
                                        </span>

                                        <span class="live-result-text">
                                            <strong>{userName(user)}</strong>
                                            <small>
                                                {user.account_type === 'jobgeber'
                                                    ? m.public_profile_employer()
                                                    : m.public_profile_worker()}
                                            </small>
                                        </span>

                                        <ArrowUpRight size={15} />
                                    </a>
                                {/each}
                            {/if}

                            {#if liveJobs.length > 0}
                                <div class="live-heading">
                                    {m.search_jobs()}
                                </div>

                                {#each liveJobs as job}
                                    <a
                                        class="live-result"
                                        href={resultUrl(job.title_localized ?? job.title, 'jobs')}
                                        onclick={() => searchOpen = false}
                                    >
                                        <span class="live-avatar">
                                            <BriefcaseBusiness size={19} />
                                        </span>

                                        <span class="live-result-text">
                                            <strong>
                                                {job.title_localized ?? job.title}
                                            </strong>
                                            <small>
                                                {job.neighborhood || 'Shkodër'}
                                            </small>
                                        </span>

                                        <ArrowUpRight size={15} />
                                    </a>
                                {/each}
                            {/if}

                            {#if !liveError && liveUsers.length === 0 && liveJobs.length === 0}
                                <p class="search-help">
                                    {m.search_empty_title()}
                                </p>
                            {/if}

                            <a
                                class="live-all-results"
                                href={resultUrl(searchQuery.trim(), searchCategory)}
                                onclick={() => searchOpen = false}
                            >
                                {m.search_button()}
                                <ArrowUpRight size={16} />
                            </a>
                        {/if}
                    </div>

                </div>
            {/if}
        </div>

        {/if}

        <!-- Desktop Navigation -->
        <div class="desktop-navigation">
            {#if isAdmin}
                <a title={m.nav_start()} aria-label={m.nav_start()}
                    href={resolve('/')}
                    class="nav-icon-link"
                    class:active={isActive('/')}
                >
                    <House size={21} strokeWidth={1.7} />
                    
                </a>

                <a title="Administrationspanel" aria-label="Administrationspanel"
                    href={resolve('/admin')}
                    class="nav-icon-link"
                    class:active={page.url.pathname.startsWith(resolve('/admin'))}
                    onclick={closeMenu}
                >
                    <ShieldCheck size={21} strokeWidth={1.7} />
                    
                </a>
            {:else}
            <a title={m.nav_how_nextjob_works()} aria-label={m.nav_how_nextjob_works()}
                href={resolve('/landing')}
                class="nav-icon-link how-link"
                class:active={isActive('/landing')}
                onclick={closeMenu}
            >
                <Info size={21} strokeWidth={1.7} />
                
            </a>

            {#if $isLoggedIn}
                <a title={m.nav_start()} aria-label={m.nav_start()}
                    href={resolve('/')}
                    class="nav-icon-link"
                    class:active={isActive('/')}
                    aria-current={isActive('/') ? 'page' : undefined}
                >
                    <House size={21} strokeWidth={1.7} />
                    
                </a>

                <a title={m.nav_jobs_short()} aria-label={m.nav_jobs_short()}
                    href={resolve('/jobs')}
                    class="nav-icon-link"
                    class:active={isActive('/jobs')}
                    aria-current={isActive('/jobs') ? 'page' : undefined}
                >
                    <BriefcaseBusiness size={21} strokeWidth={1.7} />
                    
                </a>

                {#if areaRoute && !$currentUser?.is_admin}
                    <a title={m.nav_my_area()} aria-label={m.nav_my_area()}
                        href={resolve(areaRoute)}
                        class="nav-icon-link"
                        class:active={isActive(areaRoute)}
                    >
                        <UserRound size={21} strokeWidth={1.7} />
                        
                    </a>
                {/if}

                <a title={m.nav_messages()} aria-label={m.nav_messages()}
                    href={resolve('/chat')}
                    class="nav-icon-link"
                    class:active={isActive('/chat')}
                >
                    <span class="notification-bell">
                        <MessageCircle size={21} strokeWidth={1.7} />
                        {#if unreadMessages > 0}
                            <span class="notification-badge">
                                {unreadMessages > 99
                                    ? '99+'
                                    : unreadMessages}
                            </span>
                        {/if}
                    </span>
                    
                </a>

                <a title={m.nav_notifications()} aria-label={m.nav_notifications()}
                    href={resolve('/benachrichtigungen')}
                    class="nav-icon-link"
                    class:active={isActive('/benachrichtigungen')}
                >
                    
                    <span class="notification-bell">
                        <Bell size={21} strokeWidth={1.7} />
                        {#if unreadNotifications > 0}
                            <span class="notification-badge">
                                {unreadNotifications >= 50
                                    ? '50+'
                                    : unreadNotifications}
                            </span>
                        {/if}
                    </span>

                    
                </a>
            {:else}
                <a title={m.nav_start()} aria-label={m.nav_start()}
                    href={resolve('/')}
                    class="nav-icon-link"
                    class:active={isActive('/')}
                >
<House size={21} strokeWidth={1.7} />
</a>

                <a title={m.nav_jobs_services()} aria-label={m.nav_jobs_services()}
                    href={resolve('/jobs')}
                    class="nav-icon-link"
                    class:active={isActive('/jobs')}
                >
<BriefcaseBusiness size={21} strokeWidth={1.7} />
</a>
            {/if}
            {/if}
        </div>

        <!-- Desktop Actions -->
        <div class="desktop-actions">

            <!-- Sprachwechsel -->
            <div class="language-switch" aria-label={m.nav_language_label()}>
                <button
                    type="button"
                    class:active={selectedLocale === 'de'}
                    aria-pressed={selectedLocale === 'de'}
                    onclick={() => changeLanguage('de')}
                >
                    DE
                </button>

                <span class="language-separator">|</span>

                <button
                    type="button"
                    class:active={selectedLocale === 'sq'}
                    aria-pressed={selectedLocale === 'sq'}
                    onclick={() => changeLanguage('sq')}
                >
                    SQ
                </button>

                <span class="language-separator">|</span>

                <button
                    type="button"
                    class:active={selectedLocale === 'en'}
                    aria-pressed={selectedLocale === 'en'}
                    onclick={() => changeLanguage('en')}
                >
                    EN
                </button>
            </div>

            {#if $isLoggedIn}
                <div class="profile-container">
                    <button
                        type="button"
                        class="profile-trigger"
                        onclick={() => (profileOpen = !profileOpen)}
                        aria-expanded={profileOpen}
                        aria-label={m.nav_profile_menu()}
                    >
                        <span class="avatar">
                            {#if profileAvatar && failedAvatar !== profileAvatar}
                                <img
                                    src={profileAvatar}
                                    alt=""
                                    onerror={() => failedAvatar = profileAvatar}
                                />
                            {:else}
                                {profileInitial}
                            {/if}
                        </span>

                        <ChevronDown size={15} strokeWidth={1.7} />
                    </button>

                    {#if profileOpen}
                        <div class="profile-dropdown">
                            <div class="profile-info">
                                <p class="profile-name">
                                    {profileName}
                                </p>
                                <p class="profile-email">
                                    {$currentUser?.email || ''}
                                </p>
                            </div>

                            {#if profileRoute && !$currentUser?.is_admin}
                                <a
                                    href={resolve(profileRoute)}
                                    onclick={closeMenu}
                                    class="dropdown-link"
                                >
                                    <UserRound size={17} />
                                    {m.nav_my_profile()}
                                </a>
                            {/if}

                            {#if !$currentUser?.is_admin}
                                <a
                                    href={resolve('/einstellungen')}
                                    onclick={closeMenu}
                                    class="dropdown-link"
                                >
                                    <Settings size={17} />
                                    {settingsLabel}
                                </a>
                            {/if}

                            <button
                                type="button"
                                class="dropdown-link logout-link"
                                onclick={handleLogout}
                            >
                                <LogOut size={17} />
                                {m.nav_logout()}
                            </button>
                        </div>
                    {/if}
                </div>
            {:else}
                <a
                    href={resolve('/auth/login')}
                    class="login-link"
                >
                    {m.nav_login()}
                </a>

                <a
                    href={resolve('/auth/register')}
                    class="register-button"
                >
                    {m.nav_register()}
                    <ArrowUpRight size={17} strokeWidth={1.8} />
                </a>
            {/if}
        </div>

        <!-- Mobile Menu Button -->
        <button
            type="button"
            class="mobile-toggle"
            onclick={() => (menuOpen = !menuOpen)}
            aria-expanded={menuOpen}
            aria-label={menuOpen ? m.nav_menu_close() : m.nav_menu_open()}
        >
            {#if menuOpen}
                <X size={25} strokeWidth={1.7} />
            {:else}
                <Menu size={25} strokeWidth={1.7} />
            {/if}
        </button>
    </div>

    <!-- Mobile Navigation -->
    {#if menuOpen}
        <div class="mobile-navigation">

            <!-- Sprachwechsel Mobile -->
            <div class="mobile-language-row">
                <span>{m.nav_language_label()}</span>

                <div class="language-switch">
                    <button
                        type="button"
                        class:active={selectedLocale === 'de'}
                        aria-pressed={selectedLocale === 'de'}
                        onclick={() => changeLanguage('de')}
                    >
                        DE
                    </button>

                    <span class="language-separator">|</span>

                    <button
                        type="button"
                        class:active={selectedLocale === 'sq'}
                        aria-pressed={selectedLocale === 'sq'}
                        onclick={() => changeLanguage('sq')}
                    >
                        SQ
                    </button>

                    <span class="language-separator">|</span>

                    <button
                        type="button"
                        class:active={selectedLocale === 'en'}
                        aria-pressed={selectedLocale === 'en'}
                        onclick={() => changeLanguage('en')}
                    >
                        EN
                    </button>
                </div>
            </div>

            {#if $isLoggedIn}
                <div class="mobile-profile">
                    <span class="avatar">
                            {#if profileAvatar && failedAvatar !== profileAvatar}
                                <img
                                    src={profileAvatar}
                                    alt=""
                                    onerror={() => failedAvatar = profileAvatar}
                                />
                            {:else}
                                {profileInitial}
                            {/if}
                        </span>

                    <div class="mobile-profile-text">
                        <strong>{profileName}</strong>
                        <small>{$currentUser?.email || ''}</small>
                    </div>
                </div>
            {/if}

            <a
                href={resolve('/')}
                onclick={closeMenu}
                class="mobile-link"
            >
                <House size={19} />
                {m.nav_start()}
            </a>

            {#if isAdmin}
                <a
                    href={resolve('/admin')}
                    onclick={closeMenu}
                    class="mobile-link"
                >
                    <ShieldCheck size={19} />
                    Administrationspanel
                </a>

                <button
                    type="button"
                    onclick={handleLogout}
                    class="mobile-logout"
                >
                    <LogOut size={19} />
                    {m.nav_logout()}
                </button>
            {:else}
            <a
                href={resolve('/jobs')}
                onclick={closeMenu}
                class="mobile-link"
            >
                <BriefcaseBusiness size={19} />
                {m.nav_jobs_services()}
            </a>

            <a
                href={resolve('/landing')}
                onclick={closeMenu}
                class="mobile-link"
            >
                <Info size={19} />
                {m.nav_how_nextjob_works()}
            </a>

            {#if $isLoggedIn}
                {#if areaRoute && !$currentUser?.is_admin}
                    <a
                        href={resolve(areaRoute)}
                        onclick={closeMenu}
                        class="mobile-link"
                    >
                        <UserRound size={19} />
                        {m.nav_my_area()}
                    </a>
                {/if}

                <a
                    href={resolve('/chat')}
                    onclick={closeMenu}
                    class="mobile-link"
                >
                    <span class="notification-bell">
                        <MessageCircle size={19} />
                        {#if unreadMessages > 0}
                            <span class="notification-badge">
                                {unreadMessages > 99
                                    ? '99+'
                                    : unreadMessages}
                            </span>
                        {/if}
                    </span>
                    {m.nav_messages()}
                </a>

                <a
                    href={resolve('/benachrichtigungen')}
                    onclick={closeMenu}
                    class="mobile-link"
                >
                    
                    <span class="notification-bell">
                        <Bell size={19} />
                        {#if unreadNotifications > 0}
                            <span class="notification-badge">
                                {unreadNotifications >= 50
                                    ? '50+'
                                    : unreadNotifications}
                            </span>
                        {/if}
                    </span>

                    {m.nav_notifications()}
                </a>

                {#if profileRoute && !$currentUser?.is_admin}
                    <a
                        href={resolve(profileRoute)}
                        onclick={closeMenu}
                        class="mobile-link"
                    >
                        <UserRound size={19} />
                        {m.nav_my_profile()}
                    </a>
                {/if}

                {#if !$currentUser?.is_admin}
                    <a
                        href={resolve('/einstellungen')}
                        onclick={closeMenu}
                        class="mobile-link"
                    >
                        <Settings size={19} />
                        {settingsLabel}
                    </a>
                {/if}

                <button
                    type="button"
                    onclick={handleLogout}
                    class="mobile-logout"
                >
                    <LogOut size={19} />
                    {m.nav_logout()}
                </button>
            {:else}
                <a
                    href={resolve('/auth/login')}
                    onclick={closeMenu}
                    class="mobile-link"
                >
                    <UserRound size={19} />
                    {m.nav_login()}
                </a>

                <a
                    href={resolve('/auth/register')}
                    onclick={closeMenu}
                    class="mobile-register"
                >
                    {m.nav_register()}
                    <ArrowUpRight size={19} />
                </a>
            {/if}
            {/if}
        </div>
    {/if}

    <!-- E-Mail Verification -->
    {#if emailUnverified}
        <div class="verification-notice">
            <span>{m.nav_verify_notice()}</span>

            <a href={resolve('/auth/verifizierung')}>
                {m.nav_verify_action()}
                <ArrowUpRight size={15} />
            </a>
        </div>
    {/if}
</nav>

<style>
    .nextjob-nav {
        position: sticky;
        top: 0;
        z-index: 50;
        background: var(--color-off-white);
        color: var(--color-charcoal);
        font-family: var(--font-body);
        border-bottom: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
    }

    .nav-container {
        max-width: 1600px;
        margin: 0 auto;
        padding: 0 clamp(24px, 4.2vw, 88px);
        min-height: 82px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
    }

    .brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        flex-shrink: 0;
        text-decoration: none;
        color: inherit;
    }

    .brand-logo {
        height: 42px;
        width: auto;
        object-fit: contain;
    }

    .brand-name {
        font-family: var(--font-display);
        font-size: 22px;
        font-weight: 700;
        letter-spacing: -0.035em;
    }

    /* Suche */
    .search-wrapper {
        position: relative;
        flex: 0 1 330px;
        min-width: 0;
    }

    .nav-search {
        display: flex;
        align-items: center;
        gap: 10px;
        width: 100%;
        min-height: 46px;
        padding: 0 7px 0 15px;
        border: 1px solid
            color-mix(in srgb, var(--color-charcoal) 13%, transparent);
        border-radius: 7px;
        background: transparent;
        transition: border-color 0.2s, background 0.2s;
    }

    .nav-search:focus-within {
        border-color: var(--color-fresh);
        background: var(--color-off-white);
    }

    .nav-search :global(.search-icon) {
        flex-shrink: 0;
        color: var(--color-charcoal);
        opacity: 0.6;
    }

    .nav-search input {
        flex: 1;
        width: 100%;
        min-width: 0;
        padding: 11px 0;
        border: 0;
        outline: 0;
        background: transparent;
        color: var(--color-charcoal);
        font-family: var(--font-body);
        font-size: 13px;
    }

    .nav-search input::placeholder {
        color: var(--color-charcoal);
        opacity: 0.55;
    }

    .nav-search input::-webkit-search-cancel-button {
        display: none;
    }

    .search-clear,
    .search-submit {
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        border: 0;
        cursor: pointer;
    }

    .search-clear {
        width: 26px;
        height: 30px;
        background: transparent;
        color: var(--color-charcoal);
        opacity: 0.65;
    }

    .search-submit {
        width: 32px;
        height: 32px;
        border-radius: 5px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        transition: background 0.2s;
    }

    .search-submit:hover:not(:disabled) {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    .search-submit:disabled {
        opacity: 0.35;
        cursor: not-allowed;
    }

    .search-panel {
        position: absolute;
        top: calc(100% + 10px);
        left: 0;
        width: 100%;
        min-width: 290px;
        padding: 16px;
        border: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
        border-radius: 8px;
        background: var(--color-off-white);
        box-shadow: 0 15px 35px
            color-mix(in srgb, var(--color-charcoal) 10%, transparent);
        z-index: 60;
    }

    .search-panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 15px;
    }

    .search-panel-header span {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.13em;
        opacity: 0.65;
    }

    .search-panel-header button {
        display: flex;
        align-items: center;
        justify-content: center;
        border: 0;
        background: transparent;
        color: var(--color-charcoal);
        cursor: pointer;
    }

    .search-filters {
        display: flex;
        gap: 7px;
    }

    .search-filters button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        padding: 9px 11px;
        border: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
        border-radius: 5px;
        background: transparent;
        color: var(--color-charcoal);
        font-family: var(--font-body);
        font-size: 12px;
        cursor: pointer;
        transition: background 0.2s;
    }

    .search-filters button:hover {
        background: var(--color-sage);
    }

    .search-filters button.chosen {
        border-color: var(--color-sage);
        background: var(--color-sage);
        font-weight: 600;
    }

    .search-help {
        margin: 14px 0 0;
        font-size: 11px;
        line-height: 1.5;
        opacity: 0.65;
    }

    /* Desktop Navigation */
    .desktop-navigation,
    .desktop-actions {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .desktop-navigation {
        margin-left: auto;
    }

    .public-link {
        display: inline-flex;
        align-items: center;
        padding: 12px 15px;
        font-size: 14px;
        font-weight: 500;
        color: var(--color-charcoal);
        text-decoration: none;
        transition: color 0.2s;
    }

    .public-link:hover,
    .public-link.active {
        color: var(--color-fresh);
    }

    .nav-icon-link {
        display: flex;
        min-width: 75px;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        gap: 6px;
        padding: 13px 9px 10px;
        border-bottom: 2px solid transparent;
        color: var(--color-charcoal);
        font-size: 11px;
        font-weight: 500;
        text-decoration: none;
        transition: color 0.2s, border-color 0.2s;
    }

    .nav-icon-link:hover,
    .nav-icon-link.active {
        color: var(--color-fresh);
        border-bottom-color: var(--color-fresh);
    }

    .login-link {
        padding: 11px 12px;
        color: var(--color-charcoal);
        font-size: 14px;
        font-weight: 500;
        text-decoration: none;
    }

    .login-link:hover {
        color: var(--color-fresh);
    }

    .register-button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 16px;
        min-height: 46px;
        padding: 12px 17px;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        font-size: 14px;
        font-weight: 600;
        text-decoration: none;
        transition: background 0.2s;
    }

    .register-button:hover {
        background: var(--color-fresh);
        color: var(--color-charcoal);
    }

    /* Sprachwechsel */
    .language-switch {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        margin-right: 8px;
        white-space: nowrap;
    }

    .language-switch button {
        border: 0;
        padding: 7px 3px;
        background: transparent;
        color: var(--color-charcoal);
        font-family: var(--font-body);
        font-size: 13px;
        font-weight: 600;
        opacity: 0.5;
        cursor: pointer;
        transition: opacity 0.2s, color 0.2s;
    }

    .language-switch button:hover {
        opacity: 1;
    }

    .language-switch button.active {
        opacity: 1;
        color: var(--color-fresh);
    }

    .language-separator {
        color: var(--color-charcoal);
        opacity: 0.3;
        font-size: 13px;
    }

    /* Profile */
    .profile-container {
        position: relative;
    }

    .profile-trigger {
        display: flex;
        align-items: center;
        gap: 7px;
        padding: 5px;
        border: 0;
        background: transparent;
        color: var(--color-charcoal);
        cursor: pointer;
    }

    .avatar {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 39px;
        height: 39px;
        flex-shrink: 0;
        background: var(--color-sage);
        color: var(--color-charcoal);
        font-family: var(--font-display);
        font-size: 17px;
        font-weight: 600;
    }

    .profile-dropdown {
        position: absolute;
        right: 0;
        top: calc(100% + 13px);
        width: 250px;
        padding: 8px;
        background: var(--color-off-white);
        border: 1px solid
            color-mix(in srgb, var(--color-charcoal) 15%, transparent);
        box-shadow: 0 15px 35px
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
        z-index: 70;
    }

    .profile-info {
        padding: 12px;
        margin-bottom: 7px;
        border-bottom: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
    }

    .profile-name {
        font-size: 14px;
        font-weight: 600;
        overflow-wrap: anywhere;
    }

    .profile-email {
        margin-top: 5px;
        font-size: 11px;
        opacity: 0.65;
        overflow-wrap: anywhere;
    }

    .dropdown-link {
        display: flex;
        align-items: center;
        gap: 11px;
        width: 100%;
        padding: 12px;
        border: 0;
        background: transparent;
        color: var(--color-charcoal);
        font-size: 13px;
        text-align: left;
        text-decoration: none;
        cursor: pointer;
    }

    .dropdown-link:hover {
        background: var(--color-sage);
    }

    .logout-link {
        font-weight: 600;
    }

    /* Mobile */
    .mobile-toggle {
        display: none;
        align-items: center;
        justify-content: center;
        width: 42px;
        height: 42px;
        border: 1px solid
            color-mix(in srgb, var(--color-charcoal) 20%, transparent);
        background: transparent;
        color: var(--color-charcoal);
        cursor: pointer;
    }

    .mobile-navigation {
        display: none;
        padding: 14px 24px 24px;
        background: var(--color-off-white);
        border-top: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
    }

    .mobile-language-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 12px 10px;
        border-bottom: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
        font-size: 13px;
        font-weight: 500;
    }

    .mobile-language-row .language-switch {
        margin-right: 0;
    }

    .mobile-link {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 14px 10px;
        color: var(--color-charcoal);
        font-size: 14px;
        font-weight: 500;
        text-decoration: none;
    }

    .mobile-link:hover {
        background: var(--color-sage);
    }

    .mobile-profile {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 10px 18px;
        margin-bottom: 8px;
        border-bottom: 1px solid
            color-mix(in srgb, var(--color-charcoal) 12%, transparent);
    }

    .mobile-profile-text {
        display: flex;
        flex-direction: column;
        min-width: 0;
        gap: 5px;
    }

    .mobile-profile-text strong {
        font-size: 14px;
    }

    .mobile-profile-text small {
        font-size: 11px;
        opacity: 0.65;
        overflow-wrap: anywhere;
    }

    .mobile-register,
    .mobile-logout {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        width: 100%;
        margin-top: 12px;
        padding: 15px;
        border: 0;
        background: var(--color-charcoal);
        color: var(--color-off-white);
        font-size: 14px;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }

    /* Verification */
    .verification-notice {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        padding: 12px 20px;
        background: var(--color-sage);
        font-size: 12px;
    }

    .verification-notice a {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        color: var(--color-charcoal);
        font-weight: 600;
        text-decoration: underline;
        text-underline-offset: 3px;
    }

    /* Responsive */
    @media (max-width: 1350px) and (min-width: 951px) {
    .nav-container {
        flex-wrap: nowrap;
        gap: 12px;
    }

    .search-wrapper {
        order: 0;
        flex: 1 1 220px;
        min-width: 150px;
        max-width: 330px;
    }
}
    @media (max-width: 1150px) {
        .brand-name {
            font-size: 19px;
        }

        .desktop-navigation,
        .desktop-actions {
            gap: 4px;
        }

        .nav-icon-link {
            min-width: 65px;
            padding-inline: 6px;
        }
    }

    @media (max-width: 767px) {
        .desktop-navigation,
        .desktop-actions {
            display: none;
        }

        .mobile-toggle,
        .mobile-navigation {
            display: flex;
        }

        .mobile-navigation {
            flex-direction: column;
        }

        .nav-container {
            min-height: 72px;
            flex-wrap: wrap;
            padding-block: 12px;
        }

        .search-wrapper {
            order: 3;
            flex: 1 0 100%;
            max-width: none;
        }
    }

    @media (max-width: 420px) {
        .brand-logo {
            height: 36px;
        }

        .brand-name {
            font-size: 19px;
        }

        .nav-container {
            padding-inline: 20px;
        }

        .search-panel {
            min-width: 0;
        }
    }

    .nav-search {
        border-radius: 24px;
        min-height: 42px;
        padding-inline: 15px 6px;
    }

    .nav-search:hover {
        border-color: var(--color-sage);
    }

    .nav-search:focus-within {
        background: rgba(255, 255, 255, 0.35);
        box-shadow: 0 0 0 3px rgba(98, 170, 151, 0.08);
    }

    .search-submit {
        border-radius: 50%;
        background: rgba(168, 183, 158, 0.25);
        color: var(--color-charcoal);
    }

    .avatar {
        border-radius: 50%;
        overflow: hidden;
    }

    .avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .how-link {
        max-width: 115px;
        text-align: center;
        line-height: 1.25;
    }

    @media (max-width: 767px) {
        .desktop-navigation,
        .desktop-actions {
            display: none;
        }

        .mobile-toggle {
            display: flex;
        }

        .mobile-navigation {
            display: flex;
            flex-direction: column;
        }
    }

    @media (min-width: 951px) and (max-width: 1350px) {
        .nav-container {
            padding-inline: 24px;
            gap: 8px;
        }

        .nav-icon-link {
            min-width: 52px;
            padding-inline: 5px;
            font-size: 10px;
        }

        .desktop-navigation,
        .desktop-actions {
            gap: 5px;
        }

        .search-wrapper {
            min-width: 100px;
            flex: 1 1 180px;
        }

        .how-link {
            max-width: 90px;
        }
    }

    @media (min-width: 768px) {
        .desktop-navigation,
        .desktop-actions {
            display: flex;
            gap: 5px;
        }

        .mobile-toggle,
        .mobile-navigation {
            display: none;
        }

        .nav-container {
            flex-wrap: nowrap;
            padding-inline: 24px;
            gap: 10px;
        }

        .nav-icon-link {
            min-width: 48px;
            padding-inline: 5px;
            font-size: 10px;
        }

        .search-wrapper {
            flex: 1 1 180px;
            min-width: 90px;
        }

        .brand-name {
            font-size: 19px;
        }

        .how-link {
            max-width: 90px;
        }
    }

    .notification-bell {
        position: relative;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }

    .notification-badge {
        position: absolute;
        top: -7px;
        right: -10px;
        min-width: 17px;
        height: 17px;
        padding: 0 4px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 20px;
        background: #dc2626;
        color: white;
        font-size: 10px;
        font-weight: 700;
        border: 2px solid var(--color-off-white);
    }

    .desktop-navigation .nav-icon-link {
        min-width: 40px;
        min-height: 44px;
        padding: 10px 8px;
        gap: 0;
        border-radius: 6px;
    }

    .desktop-navigation .nav-icon-link:hover {
        background: color-mix(
            in srgb,
            var(--color-sage) 25%,
            transparent
        );
    }

    .desktop-navigation .nav-icon-link:focus-visible {
        outline: 2px solid var(--color-fresh);
        outline-offset: 2px;
    }

    .live-results {
        max-height: 55vh;
        overflow-y: auto;
        margin-top: 14px;
        border-top: 1px solid #0002;
    }

    .live-heading {
        padding: 14px 8px 8px;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        opacity: 0.6;
    }

    .live-result {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 10px 8px;
        border-radius: 7px;
        color: inherit;
        text-decoration: none;
        transition: background 0.2s;
    }

    .live-result:hover,
    .live-result:focus-visible {
        background: color-mix(
            in srgb,
            var(--color-sage) 35%,
            transparent
        );
    }

    .live-avatar {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 37px;
        height: 37px;
        flex-shrink: 0;
        border-radius: 50%;
        overflow: hidden;
        background: var(--color-sage);
        font-size: 13px;
        font-weight: 600;
        text-transform: uppercase;
    }

    .live-avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .live-result-text {
        flex: 1;
        min-width: 0;
        display: flex;
        flex-direction: column;
        gap: 4px;
    }

    .live-result-text strong {
        font-size: 13px;
        font-weight: 600;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .live-result-text small {
        font-size: 11px;
        opacity: 0.65;
    }

    .live-all-results {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 8px;
        margin-top: 12px;
        padding: 13px;
        border-top: 1px solid #0002;
        color: var(--color-charcoal);
        font-size: 13px;
        font-weight: 600;
        text-decoration: none;
    }

    .live-all-results:hover {
        color: var(--color-fresh);
    }

    .search-panel {
        width: max(100%, 330px);
    }

    @media (max-width: 767px) {
        .search-panel {
            width: 100%;
            min-width: 0;
        }
    }

</style>