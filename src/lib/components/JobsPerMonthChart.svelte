
<script>
    import { getLocale } from '$lib/paraglide/runtime.js';
    import * as m from '$lib/paraglide/messages.js';
    import { formatNumber as formatLocalizedNumber } from '$lib/l10n.js';

    let { data = [] } = $props();

    const chartWidth = 900;
    const chartHeight = 400;

    const padding = {
        top: 35,
        right: 35,
        bottom: 90,
        left: 70
    };

    const chartLeft = padding.left;
    const chartRight = chartWidth - padding.right;
    const chartTop = padding.top;
    const chartBottom = chartHeight - padding.bottom;

    const localeMap = {
        de: 'de-AT',
        sq: 'sq-AL',
        en: 'en-GB'
    };

    function getMonthName(monthIndex) {
        return new Intl.DateTimeFormat(
            localeMap[getLocale()] ?? 'de-AT',
            {
                month: 'short',
                timeZone: 'UTC'
            }
        ).format(new Date(Date.UTC(2000, monthIndex, 1)));
    }

    const formatNumber = (value) =>
        formatLocalizedNumber(Number(value ?? 0));

    const getValue = (item, ...keys) => {
        for (const key of keys) {
            if (item?.[key] !== undefined && item?.[key] !== null) {
                return Number(item[key]) || 0;
            }
        }

        return 0;
    };

    function formatMonth(monthString) {
        if (!monthString) return '';

        const [, month] = String(monthString).split('-');
        const monthIndex = Number(month) - 1;

        if (monthIndex < 0 || monthIndex > 11) {
            return monthString;
        }

        return getMonthName(monthIndex);
    }

    const chartData = $derived(
        (data ?? []).map((month) => ({
            month: String(month.month ?? ''),
            posted: getValue(
                month,
                'posted',
                'posted_jobs',
                'total_posted'
            ),
            completed: getValue(
                month,
                'completed',
                'completed_jobs',
                'total_completed'
            ),
            cancelled: getValue(
                month,
                'cancelled',
                'cancelled_jobs',
                'total_cancelled'
            )
        }))
    );

    const maxValue = $derived(
        Math.max(
            5,
            ...chartData.flatMap((item) => [
                item.posted,
                item.completed,
                item.cancelled
            ])
        )
    );

    const step = $derived(
        Math.max(1, Math.ceil(maxValue / 5))
    );

    const axisMax = $derived(step * 5);

    const ticks = $derived(
        Array.from({ length: 6 }, (_, index) => (5 - index) * step)
    );

    const xPosition = (index) => {
        if (chartData.length <= 1) {
            return (chartLeft + chartRight) / 2;
        }

        return chartLeft +
            (index / (chartData.length - 1)) *
            (chartRight - chartLeft);
    };

    const yPosition = (value) => {
        return chartBottom -
            (value / axisMax) *
            (chartBottom - chartTop);
    };

    const createPoints = (key) => {
        return chartData
            .map((item, index) =>
                `${xPosition(index)},${yPosition(item[key])}`
            )
            .join(' ');
    };
</script>

<div class="w-full">
    <!-- Legend -->
    <div class="mb-8 flex flex-wrap gap-x-8 gap-y-4">
        <div class="flex items-center gap-3">
            <span class="h-3 w-3 bg-[#8FB0C4]"></span>
            <span class="text-base font-medium text-[#2A2E38]/75">
                {m.admin_chart_published()}
            </span>
        </div>

        <div class="flex items-center gap-3">
            <span class="h-3 w-3 bg-[#62AA97]"></span>
            <span class="text-base font-medium text-[#2A2E38]/75">
                {m.admin_chart_completed()}
            </span>
        </div>

        <div class="flex items-center gap-3">
            <span class="h-3 w-3 bg-[#D6B59C]"></span>
            <span class="text-base font-medium text-[#2A2E38]/75">
                {m.admin_chart_cancelled()}
            </span>
        </div>
    </div>

    {#if chartData.length > 0}
        <div class="w-full overflow-x-auto">
            <svg
                viewBox={`0 0 ${chartWidth} ${chartHeight}`}
                class="h-auto min-w-[650px] w-full"
                role="img"
                aria-label={m.admin_chart_jobs_aria()}
            >
                <!-- Horizontal grid lines and Y-axis labels -->
                {#each ticks as tick}
                    <line
                        x1={chartLeft}
                        y1={yPosition(tick)}
                        x2={chartRight}
                        y2={yPosition(tick)}
                        stroke="#2A2E38"
                        stroke-opacity="0.12"
                        stroke-dasharray="5 6"
                    />

                    <text
                        x={chartLeft - 15}
                        y={yPosition(tick) + 5}
                        text-anchor="end"
                        font-size="15"
                        fill="#2A2E38"
                        opacity="0.65"
                    >
                        {formatNumber(tick)}
                    </text>
                {/each}

                <!-- X-axis -->
                <line
                    x1={chartLeft}
                    y1={chartBottom}
                    x2={chartRight}
                    y2={chartBottom}
                    stroke="#2A2E38"
                    stroke-opacity="0.25"
                />

                <!-- Published jobs -->
                <polyline
                    points={createPoints('posted')}
                    fill="none"
                    stroke="#8FB0C4"
                    stroke-width="4"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                />

                <!-- Completed jobs -->
                <polyline
                    points={createPoints('completed')}
                    fill="none"
                    stroke="#62AA97"
                    stroke-width="4"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                />

                <!-- Cancelled jobs -->
                <polyline
                    points={createPoints('cancelled')}
                    fill="none"
                    stroke="#D6B59C"
                    stroke-width="4"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                />

                <!-- Data points and month labels -->
                {#each chartData as item, index}
                    <circle
                        cx={xPosition(index)}
                        cy={yPosition(item.posted)}
                        r="6"
                        fill="#8FB0C4"
                    />

                    <circle
                        cx={xPosition(index)}
                        cy={yPosition(item.completed)}
                        r="6"
                        fill="#62AA97"
                    />

                    <circle
                        cx={xPosition(index)}
                        cy={yPosition(item.cancelled)}
                        r="6"
                        fill="#D6B59C"
                    />

                    <!-- Month -->
                    <text
                        x={xPosition(index)}
                        y={chartHeight - 45}
                        text-anchor="middle"
                        font-size="14"
                        fill="#2A2E38"
                        opacity="0.75"
                    >
                        {formatMonth(item.month)}
                    </text>

                    <!-- Year: shown when a new year begins -->
                    {#if index === 0 || chartData[index - 1].month.split('-')[0] !== item.month.split('-')[0]}
                        <text
                            x={xPosition(index)}
                            y={chartHeight - 18}
                            text-anchor="middle"
                            font-size="12"
                            fill="#2A2E38"
                            opacity="0.65"
                        >
                            {item.month.split('-')[0]}
                        </text>
                    {/if}
                {/each}
            </svg>
        </div>
    {:else}
        <div class="py-12 text-center">
            <p class="text-base leading-7 text-[#2A2E38]/55">
                {m.admin_chart_no_jobs()}
            </p>
        </div>
    {/if}
</div>
