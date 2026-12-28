
<script>
    import { onMount } from 'svelte';
    import { formatNumber } from '$lib/l10n.js';
    import * as m from '$lib/paraglide/messages.js';
    import { API_URL, localizedUrl } from '$lib/api.js';

    import {
        Search,
        ArrowUpRight,
        ArrowRight,
        ArrowLeft,
        MapPin,
        Euro,
        Tag,
        Bookmark
    } from '@lucide/svelte';

    let { data } = $props();

    let selectedCategory = $state('Alle');
    let search = $state('');
    let currentPage = $state(1);

    let followingIds = $state([]);
    let followLoadingIds = $state([]);
    let followError = $state('');

    let employerDetails = $state({});

    const categories = [
        'Alle',
        'Plumber',
        'Electrician',
        'Painter',
        'Carpenter',
        'Mason',
        'Roofer',
        'Gardener',
        'Cleaner'
    ];

    const categoryLabels = {
        Alle: m.worker_category_all,
        Plumber: m.worker_category_Plumber,
        Electrician: m.worker_category_Electrician,
        Painter: m.worker_category_Painter,
        Carpenter: m.worker_category_Carpenter,
        Mason: m.worker_category_Mason,
        Roofer: m.worker_category_Roofer,
        Gardener: m.worker_category_Gardener,
        Cleaner: m.worker_category_Cleaner
    };

    const pageSize = $derived(data.pageSize ?? 6);

    // TOKEN UND BENUTZER

    function getToken() {
        if (typeof localStorage === 'undefined') return null;

        return (
            localStorage.getItem('token') ||
            localStorage.getItem('access_token') ||
            localStorage.getItem('accessToken')
        );
    }

    function getCurrentUserId() {
        return (
            data.user?.user_id ??
            data.user?.id ??
            data.user?.userId ??
            null
        );
    }

    // JOBGEBER-DATEN

    function getJobId(job) {
        return Number(job.problem_id ?? job.id);
    }

    function getEmployer(job) {
        const jobId = getJobId(job);
        return employerDetails[jobId] ?? job;
    }

    function getEmployerId(job) {
        const employer = getEmployer(job);

        return (
            employer.customer_id ??
            employer.employer_id ??
            employer.jobgeber_id ??
            employer.customer?.user_id ??
            employer.customer?.id ??
            employer.employer?.user_id ??
            employer.employer?.id ??
            null
        );
    }

    function getEmployerName(job) {
        const employer = getEmployer(job);

        const firstName =
            employer.first_name ??
            employer.firstname ??
            '';

        const lastName =
            employer.last_name ??
            employer.lastname ??
            '';

        const fullName = `${firstName} ${lastName}`.trim();

        return (
            employer.customer_name ??
            employer.employer_name ??
            employer.jobgeber_name ??
            (fullName || m.public_profile_employer())
        );
    }

    async function loadEmployerDetails() {
        const token = getToken();
        const jobs = data.jobs ?? [];

        if (!token || jobs.length === 0) return;

        const results = await Promise.all(
            jobs.map(async (job) => {
                const problemId = getJobId(job);

                if (!Number.isFinite(problemId) || problemId <= 0) {
                    return null;
                }

                try {
                    const response = await fetch(
                        localizedUrl(`${API_URL}/api/problems/${problemId}`),
                        {
                            method: 'GET',
                            headers: {
                                Authorization: `Bearer ${token}`,
                                Accept: 'application/json'
                            },
                            credentials: 'include'
                        }
                    );

                    if (!response.ok) {
                        console.error(
                            `Auftragsdetails ${problemId} konnten nicht geladen werden:`,
                            response.status
                        );
                        return null;
                    }

                    const details = await response.json();

                    return {
                        id: problemId,
                        details
                    };
                } catch (error) {
                    console.error(
                        `Fehler beim Laden von Auftrag ${problemId}:`,
                        error
                    );
                    return null;
                }
            })
        );

        const updatedDetails = {};

        for (const result of results) {
            if (result?.id && result.details) {
                updatedDetails[result.id] = result.details;
            }
        }

        employerDetails = updatedDetails;
    }

    // FOLLOW SYSTEM

    function isFollowing(userId) {
        return followingIds.includes(Number(userId));
    }

    function isFollowLoading(userId) {
        return followLoadingIds.includes(Number(userId));
    }

    function loadFollowing() {
        const users = data.user?.following ?? [];

        followingIds = users
            .map((user) => {
                if (typeof user === 'object' && user !== null) {
                    return Number(
                        user.user_id ??
                        user.id ??
                        user.following_id ??
                        user.followed_user_id
                    );
                }

                return Number(user);
            })
            .filter((id) => Number.isFinite(id));
    }

    async function toggleFollow(job) {
        const employerId = getEmployerId(job);
        const token = getToken();

        if (!token) {
            followError = m.profile_login_again();
            return;
        }

        if (!employerId) {
            followError = m.worker_follow_missing_id();
            return;
        }

        const numericId = Number(employerId);
        const currentUserId = Number(getCurrentUserId());

        if (
            !Number.isFinite(numericId) ||
            numericId <= 0 ||
            numericId === currentUserId
        ) {
            return;
        }

        if (isFollowLoading(numericId)) return;

        followError = '';

        const currentlyFollowing = isFollowing(numericId);

        followLoadingIds = [
            ...followLoadingIds,
            numericId
        ];

        try {
            const response = await fetch(
                localizedUrl(`${API_URL}/api/users/${numericId}/follow`),
                {
                    method: currentlyFollowing ? 'DELETE' : 'POST',
                    headers: {
                        Authorization: `Bearer ${token}`,
                        Accept: 'application/json'
                    },
                    credentials: 'include'
                }
            );

            const result = await response.json().catch(() => ({}));

            if (!response.ok) {
                throw new Error(
                    result.error ??
                    result.message ??
                    m.worker_follow_failed()
                );
            }

            if (currentlyFollowing) {
                followingIds = followingIds.filter(
                    (id) => id !== numericId
                );
            } else {
                followingIds = [
                    ...followingIds,
                    numericId
                ];
            }
        } catch (error) {
            console.error('Follow-Fehler:', error);
            followError = error.message;
        } finally {
            followLoadingIds = followLoadingIds.filter(
                (id) => id !== numericId
            );
        }
    }

    onMount(() => {
        loadFollowing();
        loadEmployerDetails();
    });

    // SUCHE UND KATEGORIEN

    function getCategory(job) {
        if (typeof job.category === 'string') {
            return job.category;
        }

        return job.category?.name ?? job.category_name ?? '';
    }

    function normalizeText(value) {
        return String(value ?? '')
            .toLocaleLowerCase()
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .trim();
    }

    function getSearchableText(job) {
        return normalizeText(
            [
                job.title_localized ?? job.title,
                job.description_localized ?? job.description,
                job.location,
                getCategory(job)
            ]
                .filter(Boolean)
                .join(' ')
        );
    }

    function getWords(text) {
        return normalizeText(text)
            .split(/[\s,.;:!?/\\()[\]{}_-]+/)
            .filter(Boolean);
    }

    function editDistance(first, second) {
        if (first === second) return 0;
        if (!first.length) return second.length;
        if (!second.length) return first.length;

        const rows = first.length + 1;
        const columns = second.length + 1;

        const matrix = Array.from(
            { length: rows },
            () => Array(columns).fill(0)
        );

        for (let i = 0; i < rows; i++) {
            matrix[i][0] = i;
        }

        for (let j = 0; j < columns; j++) {
            matrix[0][j] = j;
        }

        for (let i = 1; i < rows; i++) {
            for (let j = 1; j < columns; j++) {
                const cost =
                    first[i - 1] === second[j - 1] ? 0 : 1;

                matrix[i][j] = Math.min(
                    matrix[i - 1][j] + 1,
                    matrix[i][j - 1] + 1,
                    matrix[i - 1][j - 1] + cost
                );

                if (
                    i > 1 &&
                    j > 1 &&
                    first[i - 1] === second[j - 2] &&
                    first[i - 2] === second[j - 1]
                ) {
                    matrix[i][j] = Math.min(
                        matrix[i][j],
                        matrix[i - 2][j - 2] + 1
                    );
                }
            }
        }

        return matrix[first.length][second.length];
    }

    function wordMatches(term, word) {
        if (word.includes(term) || term.includes(word)) {
            return true;
        }

        if (term.length < 4 || word.length < 4) {
            return false;
        }

        const maxDistance = term.length >= 8 ? 2 : 1;

        if (Math.abs(term.length - word.length) > maxDistance) {
            return false;
        }

        return editDistance(term, word) <= maxDistance;
    }

    function matchesSearch(job, searchText) {
        const terms = getWords(searchText);

        if (terms.length === 0) return true;

        const words = getWords(getSearchableText(job));

        return terms.every((term) =>
            words.some((word) => wordMatches(term, word))
        );
    }

    let filteredJobs = $derived(
        (data.jobs ?? []).filter((job) => {
            const matchesText = matchesSearch(job, search);

            const category = normalizeText(getCategory(job));
            const selected = normalizeText(selectedCategory);

            const matchesCategory =
                selectedCategory === 'Alle' ||
                category === selected;

            return matchesText && matchesCategory;
        })
    );

    let totalPages = $derived(
        Math.max(1, Math.ceil(filteredJobs.length / pageSize))
    );

    let paginatedJobs = $derived(
        filteredJobs.slice(
            (currentPage - 1) * pageSize,
            currentPage * pageSize
        )
    );

    let pageNumbers = $derived(
        Array.from(
            { length: totalPages },
            (_, index) => index + 1
        )
    );

    function updateSearch(value) {
        search = value;
        currentPage = 1;
    }

    function updateCategory(category) {
        selectedCategory = category;
        currentPage = 1;
    }

    function goToPage(page) {
        if (page >= 1 && page <= totalPages) {
            currentPage = page;
        }
    }

    function resetFilters() {
        search = '';
        selectedCategory = 'Alle';
        currentPage = 1;
    }
</script>

<svelte:head>
    <title>{m.worker_page_title()} | NextJob</title>
    <meta
        name="description"
        content={m.worker_meta_description()}
    />
</svelte:head>

<div class="min-h-screen overflow-hidden bg-[#F5F1EE] px-4 py-6 text-[#2A2E38] sm:px-6 sm:py-8 lg:px-12 xl:px-20">

    <!-- HERO -->
    <section class="mx-auto mb-16 grid max-w-7xl grid-cols-1 gap-5 lg:grid-cols-[1.65fr_0.75fr]">

        <div class="flex min-h-[330px] flex-col justify-between border border-[#2A2E38]/10 bg-white/60 p-7 sm:p-10 lg:min-h-[400px] lg:p-14">

            <p class="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.15em] text-[#398875]">
                <span class="h-2 w-2 rounded-full bg-[#62AA97]"></span>
                {m.worker_for_you()}
            </p>

            <div class="my-10">
                <h1 class="max-w-4xl break-words text-5xl font-medium leading-[0.98] tracking-[-0.06em] sm:text-6xl lg:text-8xl">
                    {m.worker_welcome()}
                    <span class="text-[#398875]">
                        {data.user?.first_name ?? ''}
                    </span><span class="text-[#62AA97]">.</span>
                </h1>

                <p class="mt-6 max-w-2xl text-sm leading-7 text-[#2A2E38]/60 sm:text-base sm:leading-8">
                    {m.worker_intro()}
                </p>
            </div>

            <div class="flex items-center justify-between gap-4 border-t border-[#2A2E38]/10 pt-5">
                <p class="flex items-center gap-2 text-sm">
                    <MapPin size={17} strokeWidth={1.5} />
                    Shkodër
                </p>

                <span class="text-[10px] tracking-[0.15em] text-[#2A2E38]/40 sm:text-xs">
                    01 — NEXTJOB
                </span>
            </div>
        </div>

        <div class="flex min-h-[260px] flex-col justify-between bg-[#2A2E38] p-7 text-white sm:p-9 lg:min-h-[400px]">

            <div class="flex items-center justify-between">
                <span class="text-xs tracking-[0.15em] text-[#A8B79E]">01</span>
                <ArrowUpRight size={36} strokeWidth={1.2} />
            </div>

            <div class="my-8">
                <p class="mb-3 text-xs uppercase tracking-[0.15em] text-white/50">
                    {m.worker_matching_jobs()}
                </p>

                <div class="flex items-end gap-4">
                    <span class="text-7xl font-normal leading-none tracking-[-0.07em] text-[#A8B79E] sm:text-8xl">
                        {filteredJobs.length}
                    </span>

                    <span class="mb-2 text-sm text-white/60">
                        {filteredJobs.length === 1
                            ? m.worker_job_singular()
                            : m.worker_job_plural()}
                    </span>
                </div>
            </div>

            <div class="flex items-center gap-2 border-t border-white/15 pt-5 text-xs text-white/60">
                <span class="h-2 w-2 rounded-full bg-[#62AA97]"></span>
                {m.worker_recommendations()}
            </div>
        </div>
    </section>

    <!-- ERROR -->
    {#if data.error}
        <div class="mx-auto mb-8 max-w-7xl border border-[#8FB0C4]/50 bg-[#8FB0C4]/20 p-5" role="status">
            <p class="font-medium">{data.error}</p>
        </div>
    {/if}

    {#if followError}
        <div class="mx-auto mb-8 max-w-7xl border border-red-300 bg-red-50 p-4 text-sm text-red-700" role="alert">
            {followError}
        </div>
    {/if}

    <!-- KATEGORIEN -->
    <section class="mx-auto mb-16 max-w-7xl">
        <div class="mt-8 border-[#2A2E38]/10 pt-6">

            <div class="mb-5 flex items-center justify-between gap-3">
                <p class="text-xs font-bold uppercase tracking-[0.15em] text-[#398875]">
                    02 — {m.worker_page_title()}
                </p>

                <span class="text-xs text-[#2A2E38]/40">
                    {categories.length} {m.worker_categories_label()}
                </span>
            </div>

            <div class="flex flex-nowrap gap-2 overflow-x-auto pb-3 scrollbar-thin">
                {#each categories as category}
                    <button
                        type="button"
                        onclick={() => updateCategory(category)}
                        aria-pressed={selectedCategory === category}
                        class={`shrink-0 border px-4 py-3 text-sm transition duration-200 ${
                            selectedCategory === category
                                ? 'border-[#2A2E38] bg-[#2A2E38] text-white'
                                : 'border-[#2A2E38]/10 bg-transparent text-[#2A2E38] hover:border-[#62AA97]'
                        }`}
                    >
                        {categoryLabels[category]?.() ?? category}
                    </button>
                {/each}
            </div>
        </div>
    </section>

    <!-- AUFTRÄGE UND SIDEBAR -->
    <section class="mx-auto grid max-w-7xl grid-cols-1 items-start gap-8 lg:grid-cols-[minmax(0,1fr)_290px] lg:gap-10">

        <!-- AUFTRAGSLISTE -->
        <div class="min-w-0">

            <div class="mb-8 flex flex-wrap items-end justify-between gap-5">
                <div>
                    <p class="text-xs font-bold uppercase tracking-[0.15em] text-[#398875]">
                        03 — NEXTJOB
                    </p>

                    <h2 class="mt-4 text-3xl font-medium tracking-[-0.045em] sm:text-5xl">
                        {m.worker_matching_jobs()}
                    </h2>

                    <p class="mt-3 text-sm leading-7 text-[#2A2E38]/50">
                        {m.worker_recommendations()}
                    </p>
                </div>

                <div class="flex items-center gap-3 pb-1">
                    <span class="text-4xl font-medium tracking-[-0.05em]">
                        {filteredJobs.length}
                    </span>

                    <span class="text-xs text-[#2A2E38]/50">
                        {filteredJobs.length === 1
                            ? m.worker_job_singular()
                            : m.worker_job_plural()}
                    </span>
                </div>
            </div>

            {#if paginatedJobs.length > 0}

                <div class="grid grid-cols-1 gap-5 sm:grid-cols-2">

                    {#each paginatedJobs as job, index (`${job.problem_id ?? job.id ?? index}`)}

                        {@const employerId = getEmployerId(job)}
                        {@const employerName = getEmployerName(job)}

                        <article class="flex min-w-0 flex-col border border-[#2A2E38]/10 bg-white/60 p-5 transition duration-300 hover:-translate-y-1 hover:border-[#62AA97]/50 hover:bg-white sm:p-6">

                            <!-- STATUS: OHNE ICON UND OHNE LEEREN PLATZ -->
                            <div class="mb-4 flex items-center">
                                {#if job.urgency === 'high' || job.urgency === 'emergency'}
                                    <span class="rounded-full bg-[#62AA97]/15 px-3 py-1.5 text-xs font-semibold text-[#398875]">
                                        {m.worker_urgent()}
                                    </span>
                                {:else}
                                    <span class="rounded-full bg-[#8FB0C4]/20 px-3 py-1.5 text-xs font-medium text-[#2A2E38]">
                                        {m.worker_open()}
                                    </span>
                                {/if}
                            </div>
                            <!-- JOBGEBER UND FOLLOW -->
                            <div class="mb-4 flex items-center justify-between gap-3 border-b border-[#2A2E38]/10 pb-4">

                                <div class="min-w-0">
                                    <p class="text-[10px] font-bold uppercase tracking-[0.12em] text-[#2A2E38]/40">
                                        {m.public_profile_employer()}
                                    </p>

                                    <p class="mt-1 truncate text-sm font-semibold">
                                        {employerName}
                                    </p>
                                </div>

                                {#if employerId && Number(employerId) !== Number(getCurrentUserId())}
                                    <button
                                        type="button"
                                        onclick={() => toggleFollow(job)}
                                        disabled={isFollowLoading(employerId)}
                                        class={`shrink-0 border px-4 py-2 text-xs font-semibold transition duration-200 disabled:cursor-wait disabled:opacity-50 ${
                                            isFollowing(employerId)
                                                ? 'border-[#62AA97] bg-[#62AA97]/15 text-[#398875] hover:border-red-400 hover:bg-red-50 hover:text-red-600'
                                                : 'border-[#2A2E38] bg-[#2A2E38] text-white hover:border-[#398875] hover:bg-[#398875]'
                                        }`}
                                    >
                                        {#if isFollowLoading(employerId)}
                                            {m.worker_follow_wait()}
                                        {:else if isFollowing(employerId)}
                                            {m.worker_unfollow()}
                                        {:else}
                                            {m.worker_follow()}
                                        {/if}
                                    </button>
                                {/if}
                            </div>

                            <!-- AUFTRAG -->
                            <p class="mb-2 text-[10px] tracking-[0.15em] text-[#2A2E38]/40">
                                {m.worker_job_singular().toLocaleUpperCase()} — {String(index + 1).padStart(2, '0')}
                            </p>

                            <h3 class="break-words text-2xl font-medium leading-snug tracking-[-0.04em]">
                                {job.title_localized ?? job.title ?? m.worker_no_title()}
                            </h3>

                            <p class="mt-3 line-clamp-4 break-words text-sm leading-7 text-[#2A2E38]/60">
                                {job.description_localized ?? job.description ?? m.worker_no_description()}
                            </p>

                            <!-- AUFTRAGSDETAILS -->
                            <div class="mt-5 flex flex-col gap-3 border-t border-[#2A2E38]/10 pt-4">

                                {#if job.location || job.neighborhood}
                                    <div class="flex items-start gap-3 text-sm">
                                        <MapPin size={17} strokeWidth={1.5} class="shrink-0 text-[#398875]" />
                                        <span class="break-words">{job.location ?? job.neighborhood}</span>
                                    </div>
                                {/if}

                                {#if job.budget != null && job.budget !== ''}
                                    <div class="flex items-start gap-3 text-sm">
                                        <Euro size={17} strokeWidth={1.5} class="shrink-0 text-[#398875]" />
                                        <span class="break-words">{formatNumber(job.budget)} Lek</span>
                                    </div>
                                {/if}

                                {#if getCategory(job)}
                                    <div class="flex items-start gap-3 text-sm">
                                        <Tag size={17} strokeWidth={1.5} class="shrink-0 text-[#398875]" />
                                        <span class="break-words">{job.category_localized ?? getCategory(job)}</span>
                                    </div>
                                {/if}
                            </div>

                            <!-- AUFTRAG ANSEHEN -->
                            <div class="mt-5 border-t border-[#2A2E38]/10 pt-4">
                                <a
                                    href={`/jobs/${job.problem_id ?? job.id}`}
                                    class="flex items-center justify-between gap-3 text-sm font-semibold text-[#2A2E38] transition hover:text-[#398875]"
                                >
                                    {m.worker_view_job()}
                                    <ArrowUpRight size={20} strokeWidth={1.5} />
                                </a>
                            </div>

                        </article>
                    {/each}
                </div>

                <!-- PAGINATION -->
                {#if totalPages > 1}
                    <nav
                        class="mt-10 flex flex-wrap items-center justify-center gap-2"
                        aria-label={m.worker_pagination()}
                    >

                        <button
                            type="button"
                            onclick={() => goToPage(currentPage - 1)}
                            disabled={currentPage === 1}
                            class="flex items-center gap-2 border border-[#2A2E38]/10 px-4 py-3 text-sm transition hover:border-[#62AA97] disabled:cursor-not-allowed disabled:opacity-30"
                        >
                            <ArrowLeft size={18} />
                            {m.worker_previous()}
                        </button>

                        <div class="flex flex-wrap gap-2">
                            {#each pageNumbers as page}
                                <button
                                    type="button"
                                    onclick={() => goToPage(page)}
                                    aria-label={`${m.worker_page()} ${page}`}
                                    aria-current={currentPage === page ? 'page' : undefined}
                                    class={`min-h-10 min-w-10 border px-3 text-sm transition ${
                                        currentPage === page
                                            ? 'border-[#2A2E38] bg-[#2A2E38] text-white'
                                            : 'border-[#2A2E38]/10 bg-transparent hover:border-[#62AA97]'
                                    }`}
                                >
                                    {page}
                                </button>
                            {/each}
                        </div>

                        <button
                            type="button"
                            onclick={() => goToPage(currentPage + 1)}
                            disabled={currentPage === totalPages}
                            class="flex items-center gap-2 border border-[#2A2E38]/10 px-4 py-3 text-sm transition hover:border-[#62AA97] disabled:cursor-not-allowed disabled:opacity-30"
                        >
                            {m.worker_next()}
                            <ArrowRight size={18} />
                        </button>
                    </nav>

                    <p class="mt-4 text-center text-xs text-[#2A2E38]/50">
                        {m.worker_page()} {currentPage} {m.worker_of()} {totalPages}
                    </p>
                {/if}

            {:else}

                <!-- LEERER ZUSTAND -->
                <div class="border border-dashed border-[#2A2E38]/20 bg-white/50 px-6 py-14 text-center sm:py-20">

                    <div class="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-[#A8B79E]/25">
                        <Search size={36} strokeWidth={1.3} />
                    </div>

                    <p class="text-xs font-bold uppercase tracking-[0.15em] text-[#398875]">
                        NEXTJOB — 03
                    </p>

                    <h3 class="mt-5 text-2xl font-medium tracking-[-0.04em]">
                        {search.trim() || selectedCategory !== 'Alle'
                            ? m.worker_no_results()
                            : m.worker_no_jobs()}
                    </h3>

                    <p class="mx-auto mt-3 max-w-md text-sm leading-7 text-[#2A2E38]/50">
                        {search.trim() || selectedCategory !== 'Alle'
                            ? m.worker_try_again()
                            : m.worker_check_later()}
                    </p>

                    {#if search.trim() || selectedCategory !== 'Alle'}
                        <button
                            type="button"
                            onclick={resetFilters}
                            class="mt-6 inline-flex items-center gap-3 bg-[#62AA97] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#398875]"
                        >
                            {m.worker_reset()}
                            <ArrowRight size={18} />
                        </button>
                    {/if}
                </div>
            {/if}
        </div>

        <!-- SIDEBAR -->
        <aside class="flex flex-col gap-5">

            <!-- PROFIL -->
            <section class="bg-[#2A2E38] p-6 text-white sm:p-7">

                <div class="flex items-center justify-between gap-3">
                    <p class="text-xs font-bold uppercase tracking-[0.15em] text-[#A8B79E]">
                        04 — {m.worker_role()}
                    </p>

                    <ArrowUpRight size={23} strokeWidth={1.4} />
                </div>

                <div class="mt-8 flex h-16 w-16 items-center justify-center rounded-full bg-[#A8B79E] text-2xl font-medium text-[#2A2E38]">
                    {data.user?.first_name?.charAt(0) ?? 'U'}
                </div>

                <h3 class="mt-5 break-words text-2xl font-medium tracking-[-0.04em]">
                    {data.user?.first_name ?? ''}
                    {data.user?.last_name ?? ''}
                </h3>

                <p class="mt-2 text-sm text-white/50">
                    {m.worker_role()}
                </p>

                <a
                    href="/jobnehmer/profil"
                    class="mt-6 flex items-center justify-between gap-3 bg-[#A8B79E] px-4 py-4 text-sm font-semibold text-[#2A2E38] transition hover:bg-[#c0cbb8]"
                >
                    {m.worker_view_profile()}
                    <ArrowRight size={18} />
                </a>
            </section>

            <!-- GESPEICHERTE AUFTRÄGE -->
            <section class="border border-[#2A2E38]/10 bg-white/60 p-6">

                <div class="flex items-start gap-4">
                    <div class="flex h-11 w-11 shrink-0 items-center justify-center bg-[#A8B79E]/30">
                        <Bookmark size={21} strokeWidth={1.5} />
                    </div>

                    <div>
                        <h3 class="font-semibold">
                            {m.worker_saved_jobs()}
                        </h3>

                        <p class="mt-2 text-xs leading-5 text-[#2A2E38]/50">
                            {m.worker_saved_description()}
                        </p>
                    </div>
                </div>

                <div class="mt-6 flex items-end gap-3">
                    <span class="text-4xl font-medium tracking-[-0.05em]">
                        {data.savedJobs?.length ?? 0}
                    </span>

                    <span class="mb-1 text-xs text-[#2A2E38]/50">
                        {m.worker_saved_jobs()}
                    </span>
                </div>

                <a
                    href="/jobnehmer/saved"
                    class="mt-5 flex items-center justify-between gap-3 border-t border-[#2A2E38]/10 pt-5 text-sm font-semibold text-[#398875] transition hover:text-[#2A2E38]"
                >
                    {m.worker_saved_jobs()}
                    <ArrowUpRight size={19} />
                </a>
            </section>
        </aside>
    </section>

    <!-- FOOTER -->
    <section class="mx-auto mt-20 flex max-w-7xl items-center justify-between gap-6 border-y border-[#2A2E38]/15 py-10">

        <div>
            <p class="text-xs font-bold uppercase tracking-[0.15em] text-[#398875]">
                NEXTJOB — SHKODËR
            </p>

            <h2 class="mt-5 text-4xl font-medium leading-tight tracking-[-0.06em] sm:text-5xl lg:text-6xl">
                {m.worker_footer_skills()}<br />
                {m.worker_footer_opportunities()}
            </h2>
        </div>

        <ArrowUpRight
            size={55}
            strokeWidth={1.2}
            class="shrink-0 text-[#398875]"
        />
    </section>

</div>
