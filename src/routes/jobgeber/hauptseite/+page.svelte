<script>
    import { invalidateAll } from '$app/navigation';
    import { resolve } from '$app/paths';
    import { API_URL } from '$lib/api.js';
    import * as m from '$lib/paraglide/messages.js';
    import { ImagePlus, MapPin, Plus, X } from '@lucide/svelte';

    let { data } = $props();

    let tab = $state('jobs'); // 'jobs' | 'posts'
    let message = $state('');
    let saving = $state(false);

    const user = $derived(data.user);
    const name = $derived([user?.first_name, user?.last_name].filter(Boolean).join(' '));
    const initials = $derived(((user?.first_name?.[0] ?? '') + (user?.last_name?.[0] ?? '')).toUpperCase());

    const statusLabels = {
        open: 'Offen',
        assigned: 'Vergeben',
        in_progress: 'In Arbeit',
        completed: 'Abgeschlossen',
        cancelled: 'Storniert'
    };

    const openJobs = $derived(data.jobs.filter((job) => job.status === 'open'));
    const offerCount = $derived(openJobs.reduce((sum, job) => sum + Number(job.offer_count ?? 0), 0));

    // Kategorien kommen englisch aus der Datenbank, z. B. "Plumber"
    function categoryName(name) {
        const label = m[`worker_category_${name}`];
        return typeof label === 'function' ? label() : name;
    }

    function formatPrice(value) {
        return value ? `${Number(value).toLocaleString('de-DE')} Lek` : 'Nach Absprache';
    }

    function imageUrl(path) {
        return path ? `${API_URL}${path}` : '';
    }

    // Eine Anfrage an die API mit dem Login-Token
    async function api(path, method, body) {
        const isForm = body instanceof FormData;
        const response = await fetch(`${API_URL}${path}`, {
            method,
            headers: {
                Authorization: `Bearer ${localStorage.getItem('token')}`,
                ...(body && !isForm ? { 'Content-Type': 'application/json' } : {})
            },
            body: body && !isForm ? JSON.stringify(body) : body
        });

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(result.error ?? 'Das hat leider nicht geklappt.');
        }

        return result;
    }

    // ---------- Aufträge ----------

    let showJobForm = $state(false);
    let editId = $state(null);
    let job = $state({});
    let photos = $state([]);

    function newJob() {
        job = {
            title: '',
            category_id: '',
            description: '',
            neighborhood_id: '',
            budget: '',
            preferred_date: '',
            urgency: 'normal',
            contact_phone: user?.phone ?? ''
        };
        editId = null;
        photos = [];
        showJobForm = true;
        tab = 'jobs';
        message = '';
    }

    async function editJob(id) {
        const full = await api(`/api/problems/${id}`, 'GET');
        job = {
            title: full.title,
            category_id: full.category_id,
            description: full.description,
            neighborhood_id: full.neighborhood_id,
            budget: full.budget ? Math.round(full.budget) : '',
            preferred_date: full.preferred_date?.slice(0, 10) ?? '',
            urgency: full.urgency,
            contact_phone: full.contact_phone ?? ''
        };
        editId = id;
        photos = [];
        showJobForm = true;
        scrollTo({ top: 0 });
    }

                <!-- ================= Aufträge ================= -->
                {#if tab === 'jobs'}
                    {#if showJobForm}
                        <form onsubmit={saveJob} class="mt-6 space-y-5 rounded-xl border border-ink/10 p-6">
                            <h3 class="font-display text-xl font-medium">{editId ? 'Auftrag bearbeiten' : 'Neuer Auftrag'}</h3>

                            <label class="block">
                                <span class="field-label">Titel</span>
                                <input class="field-control rounded-lg" bind:value={job.title} maxlength="150" placeholder="Wasserhahn in der Küche tropft" required />
                            </label>

                            <div class="grid gap-5 sm:grid-cols-2">
                                <label class="block">
                                    <span class="field-label">Kategorie</span>
                                    <select class="field-control rounded-lg" bind:value={job.category_id} required>
                                        <option value="" disabled>Bitte auswählen</option>
                                        {#each data.categories as c (c.category_id)}
                                            <option value={c.category_id}>{categoryName(c.name)}</option>
                                        {/each}
                                    </select>
                                </label>
                                <label class="block">
                                    <span class="field-label">Stadtteil</span>
                                    <select class="field-control rounded-lg" bind:value={job.neighborhood_id} required>
                                        <option value="" disabled>Bitte auswählen</option>
                                        {#each data.neighborhoods as n (n.neighborhood_id)}
                                            <option value={n.neighborhood_id}>{n.name}</option>
                                        {/each}
                                    </select>
                                </label>
                            </div>

