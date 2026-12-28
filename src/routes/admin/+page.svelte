
<script>
    import RegistrationGrowthChart from '$lib/components/RegistrationGrowthChart.svelte';
    import { formatNumber } from '$lib/l10n.js';
    import JobsPerMonthChart from '$lib/components/JobsPerMonthChart.svelte';
    import { goto } from '$app/navigation';
    import * as m from '$lib/paraglide/messages.js';
    import { localizedField } from '$lib/api.js';

    let { data } = $props();

    const stats = $derived([
        {
            title: m.admin_stat_users(),
            value: data.stats?.totalUsers ?? 0,
            description: m.admin_stat_registered_users(),
            color: '#A8B79E'
        },
        {
            title: m.admin_stat_active_jobs(),
            value: data.stats?.activeJobs ?? 0,
            description: m.admin_stat_current_jobs(),
            color: '#8FB0C4'
        },
        {
            title: m.admin_stat_offers(),
            value: data.stats?.totalOffers ?? 0,
            description: m.admin_stat_submitted_offers(),
            color: '#62AA97'
        },
        {
            title: m.admin_stat_reported_content(),
            value: data.stats?.reportedContent ?? 0,
            description: m.admin_stat_flagged_reviews(),
            color: '#D6B59C'
        }
    ]);

    const jobsPerMonth = $derived(data.jobsPerMonth ?? []);
    const categoryDemand = $derived(data.categoryDemand ?? []);
    const neighborhoodDemand = $derived(data.neighborhoodDemand ?? []);
    const topSearches = $derived(data.topSearches ?? []);
    const registrationGrowth = $derived(data.registrationGrowth ?? []);
    const topProblems = $derived(data.topProblems ?? []);
    const topWorkers = $derived(data.topWorkers ?? []);

    const number = (value) =>
        formatNumber(Number(value ?? 0));

    const percent = (value) =>
        `${formatNumber(Number(value ?? 0), { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;

    const sectionLabel =
        'text-sm font-semibold uppercase tracking-[0.14em] text-[#2A2E38]/55';

    const sectionTitle =
        'mt-2 text-3xl font-semibold leading-tight tracking-tight';

    const scrollArea =
        'h-[360px] w-full overflow-y-auto overflow-x-hidden border border-[#2A2E38]/10 bg-white p-6';

    const rowDivider =
        'border-b border-[#2A2E38]/10 pb-5';

    const getValue = (item, ...keys) => {
        for (const key of keys) {
            if (item?.[key] !== undefined && item?.[key] !== null) {
                return Number(item[key]) || 0;
            }
        }

        return 0;
    };

    const getName = (item, ...keys) => {
        for (const key of keys) {
            if (item?.[key]) return item[key];
        }

        return 'Worker';
    };
</script>

<svelte:head>
    <title>{m.admin_page_title()} | NextJob</title>
    <meta
        name="description"
        content={m.admin_meta_description()}
    />
</svelte:head>

<div class="min-h-screen bg-[#F5F1EE] text-[#2A2E38]">
    <main class="mx-auto w-full max-w-7xl px-5 py-10 sm:px-8 sm:py-14">

        <!-- Header -->
        <section class="border-b border-[#2A2E38]/15 pb-10">
            <div class="flex flex-col justify-between gap-8 md:flex-row md:items-end">
                <div class="min-w-0">
                    <p class={sectionLabel}>
                        {m.admin_breadcrumb()}
                    </p>

                    <h1 class="mt-4 text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
                        {m.admin_overview_title()}<span class="text-[#62AA97]">.</span>
                    </h1>

                    <p class="mt-5 max-w-2xl break-words text-base leading-8 text-[#2A2E38]/65">
                        {m.admin_overview_description()}
                    </p>
                </div>

                <div class="shrink-0 border-l-2 border-[#A8B79E] pl-5">
                    <p class="text-sm uppercase leading-6 tracking-[0.12em] text-[#2A2E38]/50">
                        {m.admin_dashboard_label()}
                    </p>

                    <p class="mt-2 text-base font-semibold leading-6">
                        {m.admin_management_area()}
                    </p>

                    <p class="mt-1 text-sm leading-6 text-[#2A2E38]/50">
                        NextJob Admin
                    </p>
                </div>
            </div>
        </section>

        <!-- Error -->
        {#if data.error}
            <div class="mt-7 border-l-4 border-red-400 bg-red-50 px-6 py-5 text-base leading-7 text-red-700">
                {data.error}
            </div>
        {/if}

        <!-- Statistics -->
        <section class="mt-12">
            <div class="mb-8 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p class={sectionLabel}>
                        {m.admin_section_statistics()}
                    </p>

                    <h2 class={sectionTitle}>
                        {m.admin_statistics_title()}
                    </h2>
                </div>

                <p class="text-sm leading-6 text-[#2A2E38]/50">
                    {m.admin_current_overview()}
                </p>
            </div>

            <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
                {#each stats as stat}
                    <article class="group relative min-w-0 overflow-hidden border border-[#2A2E38]/10 bg-white p-7 transition duration-200 hover:border-[#62AA97]/50">
                        <p class="break-words text-base leading-6 text-[#2A2E38]/65">
                            {stat.title}
                        </p>

                        <p class="mt-6 text-5xl font-semibold leading-none tracking-tight">
                            {number(stat.value)}
                        </p>

                        <p class="mt-4 break-words text-sm leading-6 text-[#2A2E38]/50">
                            {stat.description}
                        </p>

                        <div
                            class="absolute bottom-0 left-0 h-1 w-full transition-all duration-300 group-hover:h-1.5"
                            style={`background-color: ${stat.color}`}
                        ></div>
                    </article>
                {/each}
            </div>
        </section>

        <!-- Administration -->
        <section class="mt-14">
            <div class="mb-7">
                <p class={sectionLabel}>
                    {m.admin_section_management()}
                </p>

                <h2 class={sectionTitle}>
                    {m.admin_control_platform()}
                </h2>
            </div>

            <div class="border border-[#2A2E38]/10 bg-[#E8EAE4] p-7 sm:p-9">
                <div class="flex flex-col gap-7 md:flex-row md:items-center md:justify-between">
                    <div class="min-w-0 max-w-2xl">
                        <p class="text-sm leading-6 tracking-[0.12em] text-[#2A2E38]/50">
                            {m.admin_management_label()}
                        </p>

                        <h3 class="mt-2 break-words text-2xl font-semibold leading-tight">
                            {m.admin_users_jobs()}
                        </h3>

                        <p class="mt-4 break-words text-base leading-7 text-[#2A2E38]/65">
                            {m.admin_management_description()}
                        </p>
                    </div>

                    <button
                        type="button"
                        onclick={() => goto('/admin/verwaltung')}
                        class="flex w-full shrink-0 items-center justify-center gap-5 bg-[#2A2E38] px-7 py-5 text-base font-semibold leading-6 text-white transition duration-200 hover:bg-[#62AA97] md:w-auto"
                    >
                        {m.admin_open_management()}
                    </button>
                </div>
            </div>
        </section>

        <!-- Platform activity -->
        <section class="mt-16">
            <div class="mb-10">
                <p class={sectionLabel}>
                    {m.admin_section_activity()}
                </p>

                <h2 class={sectionTitle}>
                    {m.admin_activity_title()}
                </h2>

                <p class="mt-4 max-w-2xl break-words text-base leading-7 text-[#2A2E38]/60">
                    {m.admin_activity_description()}
                </p>
            </div>

            <!-- Jobs per month -->
            <div class="mb-14 border-t border-[#2A2E38]/15 pt-8">
                <div class="mb-7">
                    <p class={sectionLabel}>
                        {m.admin_monthly_development()}
                    </p>

                    <h3 class={sectionTitle}>
                        {m.admin_jobs_per_month()}
                    </h3>

                    <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                        {m.admin_jobs_monthly_comparison()}
                    </p>
                </div>

                <div class="min-w-0 border border-[#2A2E38]/10 bg-white p-5 sm:p-8">
                    <JobsPerMonthChart data={jobsPerMonth} />
                </div>
            </div>

            <!-- Category and neighborhood demand -->
            <div class="grid min-w-0 grid-cols-1 gap-10 lg:grid-cols-2">

                <!-- Category demand -->
                <div class="min-w-0 border-t border-[#2A2E38]/15 pt-7">
                    <div class="mb-6">
                        <h3 class="text-2xl font-semibold leading-7">
                            {m.admin_category_demand()}
                        </h3>

                        <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                            {m.admin_category_demand_intro()}
                        </p>
                    </div>

                    <div class={scrollArea}>
                        {#if categoryDemand.length > 0}
                            <div class="space-y-7">
                                {#each categoryDemand as category, index}
                                    <div class="min-w-0 border-b border-[#2A2E38]/10 pb-6">
                                        <div class="mb-3 flex items-start justify-between gap-4">
                                            <div class="min-w-0">
                                                <p class="text-base font-semibold leading-6 text-[#62AA97]">
                                                    {index + 1}.
                                                </p>

                                                <p class="mt-1 min-w-0 break-words text-lg font-semibold leading-7">
                                                    {localizedField(category, 'name')}
                                                </p>
                                            </div>

                                            <p class="shrink-0 whitespace-nowrap text-base font-semibold leading-6">
                                                {number(category.open_problems)} {m.admin_open_jobs()}
                                            </p>
                                        </div>

                                        <div class="grid grid-cols-2 gap-4 text-base leading-6 text-[#2A2E38]/65">
                                            <p>
                                                {m.admin_total_jobs()}
                                                <strong class="text-[#2A2E38]">{number(category.total_problems)}</strong>
                                            </p>

                                            <p>
                                                {m.admin_workers()}:
                                                <strong class="text-[#2A2E38]">{number(category.workers_offering)}</strong>
                                            </p>
                                        </div>

                                        <div class="mt-4 h-2.5 w-full overflow-hidden bg-[#2A2E38]/5">
                                            <div
                                                class="h-full bg-[#62AA97] transition-all duration-500"
                                                style={`width: ${Math.min(Number(category.open_problems || 0) * 10, 100)}%`}
                                            ></div>
                                        </div>
                                    </div>
                                {/each}
                            </div>
                        {:else}
                            <p class="py-4 text-base leading-7 text-[#2A2E38]/50">
                                {m.admin_no_category_data()}
                            </p>
                        {/if}
                    </div>
                </div>

                <!-- Neighborhood demand -->
                <div class="min-w-0 border-t border-[#2A2E38]/15 pt-7">
                    <div class="mb-6">
                        <h3 class="text-2xl font-semibold leading-7">
                            {m.admin_neighborhood_demand()}
                        </h3>

                        <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                            {m.admin_neighborhood_intro()}
                        </p>
                    </div>

                    <div class={scrollArea}>
                        {#if neighborhoodDemand.length > 0}
                            <div class="space-y-6">
                                {#each neighborhoodDemand as neighborhood, index}
                                    <div class={rowDivider}>
                                        <div class="flex min-w-0 items-center justify-between gap-5">
                                            <div class="min-w-0">
                                                <p class="text-base font-semibold leading-6 text-[#62AA97]">
                                                    {index + 1}.
                                                </p>

                                                <p class="mt-1 break-words text-lg font-semibold leading-7">
                                                    {localizedField(neighborhood, 'name')}
                                                </p>

                                                <p class="mt-2 text-base leading-6 text-[#2A2E38]/55">
                                                    {number(neighborhood.workers_serving)} {m.admin_workers()}
                                                </p>

                                                <p class="mt-1 text-base leading-6 text-[#2A2E38]/55">
                                                    {m.admin_total_jobs()} {number(neighborhood.total_problems)}
                                                </p>
                                            </div>

                                            <div class="shrink-0 text-right">
                                                <p class="text-2xl font-semibold leading-7">
                                                    {number(neighborhood.open_problems)}
                                                </p>

                                                <p class="mt-1 text-sm leading-6 text-[#2A2E38]/55">
                                                    {m.admin_open_jobs()}
                                                </p>
                                            </div>
                                        </div>
                                    </div>
                                {/each}
                            </div>
                        {:else}
                            <p class="py-4 text-base leading-7 text-[#2A2E38]/50">
                                {m.admin_no_neighborhood_data()}
                            </p>
                        {/if}
                    </div>
                </div>
            </div>

            <!-- Top searches -->
            <div class="mt-14 border-t border-[#2A2E38]/15 pt-7">
                <div class="mb-6">
                    <h3 class="text-2xl font-semibold leading-7">
                        {m.admin_top_searches()}
                    </h3>

                    <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                        {m.admin_search_terms()}
                    </p>
                </div>

                <div class={scrollArea}>
                    {#if topSearches.length > 0}
                        <div>
                            {#each topSearches as search, index}
                                <div class="flex min-w-0 items-center justify-between gap-5 border-b border-[#2A2E38]/10 py-5">
                                    <div class="flex min-w-0 items-start gap-4">
                                        <span class="shrink-0 text-base font-semibold leading-6 text-[#62AA97]">
                                            {index + 1}.
                                        </span>

                                        <span class="min-w-0 break-words text-lg font-medium leading-7">
                                            {search.keyword}
                                        </span>
                                    </div>

                                    <span class="shrink-0 whitespace-nowrap text-base leading-6 text-[#2A2E38]/60">
                                        {Number(search.search_count) === 1 ? m.admin_search_one() : m.admin_searches_count({ count: number(search.search_count) })}
                                    </span>
                                </div>
                            {/each}
                        </div>
                    {:else}
                        <p class="py-4 text-base leading-7 text-[#2A2E38]/50">
                            {m.admin_no_search_data()}
                        </p>
                    {/if}
                </div>
            </div>

            <!-- Top problems -->
            <div class="mt-14 border-t border-[#2A2E38]/15 pt-7">
                <div class="mb-6">
                    <h3 class="text-2xl font-semibold leading-7">
                        {m.admin_top_jobs()}
                    </h3>

                    <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                        {m.admin_top_jobs_intro()}
                    </p>
                </div>

                <div class={scrollArea}>
                    {#if topProblems.length > 0}
                        <div class="space-y-6">
                            {#each topProblems as problem, index}
                                <div class="border-b border-[#2A2E38]/10 pb-6">
                                    <p class="text-base font-semibold leading-6 text-[#62AA97]">
                                        {index + 1}.
                                    </p>

                                    <p class="mt-2 break-words text-lg font-semibold leading-7">
                                        {problem.title_localized ?? getName(problem, 'title', 'problem_title', 'name')}
                                    </p>

                                    <div class="mt-5 grid grid-cols-1 gap-5 sm:grid-cols-3">
                                        <div>
                                            <p class="text-sm leading-6 text-[#2A2E38]/55">
                                                {m.admin_views()}
                                            </p>

                                            <p class="mt-1 text-2xl font-semibold">
                                                {number(getValue(problem, 'views', 'view_count'))}
                                            </p>
                                        </div>

                                        <div>
                                            <p class="text-sm leading-6 text-[#2A2E38]/55">
                                                {m.admin_stat_offers()}
                                            </p>

                                            <p class="mt-1 text-2xl font-semibold">
                                                {number(getValue(problem, 'offers', 'offer_count', 'total_offers'))}
                                            </p>
                                        </div>

                                        <div>
                                            <p class="text-sm leading-6 text-[#2A2E38]/55">
                                                {m.admin_offer_rate()}
                                            </p>

                                            <p class="mt-1 text-2xl font-semibold">
                                                {percent(getValue(problem, 'offer_rate', 'offerRate'))}
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            {/each}
                        </div>
                    {:else}
                        <p class="py-4 text-base leading-7 text-[#2A2E38]/50">
                            {m.admin_no_top_jobs()}
                        </p>
                    {/if}
                </div>
            </div>

            <!-- Top workers -->
            <div class="mt-14 border-t border-[#2A2E38]/15 pt-7">
                <div class="mb-6">
                    <h3 class="text-2xl font-semibold leading-7">
                        {m.admin_top_workers()}
                    </h3>

                    <p class="mt-3 text-base leading-7 text-[#2A2E38]/55">
                        {m.admin_top_workers_intro()}
                    </p>
                </div>

                <div class={scrollArea}>
                    {#if topWorkers.length > 0}
                        <div class="space-y-5">
                            {#each topWorkers as worker, index}
                                <div class="flex min-w-0 items-center gap-5 border-b border-[#2A2E38]/10 pb-5">
                                    <span class="flex h-11 w-11 shrink-0 items-center justify-center bg-[#A8B79E]/30 text-lg font-semibold">
                                        {index + 1}
                                    </span>

                                    <div class="min-w-0 flex-1">
                                        <p class="break-words text-lg font-semibold leading-7">
                                            {getName(worker, 'full_name', 'name', 'worker_name') !== 'Worker'
                                                ? getName(worker, 'full_name', 'name', 'worker_name')
                                                : `${worker.first_name ?? ''} ${worker.last_name ?? ''}`.trim() || m.public_profile_worker()}
                                        </p>

                                        <p class="mt-1 break-words text-base leading-6 text-[#2A2E38]/55">
                                            {localizedField(worker, 'category') || worker.profession || ''}
                                        </p>
                                    </div>

                                    <div class="shrink-0 text-right">
                                        <p class="text-xl font-semibold leading-7">
                                            {number(getValue(worker, 'score', 'points', 'completed_jobs', 'total_jobs'))}
                                        </p>

                                        <p class="text-sm leading-6 text-[#2A2E38]/55">
                                            {worker.score !== undefined || worker.points !== undefined
                                                ? m.leaderboard_points()
                                                : m.admin_jobs_label()}
                                        </p>
                                    </div>
                                </div>
                            {/each}
                        </div>
                    {:else}
                        <p class="py-4 text-base leading-7 text-[#2A2E38]/50">
                            {m.admin_no_top_workers()}
                        </p>
                    {/if}
                </div>
            </div>
        </section>

        <!-- Registration growth -->
        <section class="mt-16">
            <div class="mb-8">
                <p class={sectionLabel}>
                    {m.admin_section_growth()}
                </p>

                <h2 class={sectionTitle}>
                    {m.admin_user_growth()}
                </h2>

                <p class="mt-4 max-w-2xl break-words text-base leading-7 text-[#2A2E38]/60">
                    {m.admin_growth_description()}
                </p>
            </div>

            <div class="min-w-0 border border-[#2A2E38]/10 bg-white p-5 sm:p-8">
                <RegistrationGrowthChart data={registrationGrowth} />
            </div>
        </section>

    </main>
</div>
