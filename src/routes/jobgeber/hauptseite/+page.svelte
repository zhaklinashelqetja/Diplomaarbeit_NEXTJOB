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

    async function saveJob(event) {
        event.preventDefault();
        saving = true;

        try {
            const body = { ...job, budget: job.budget || null, preferred_date: job.preferred_date || null };
            let id = editId;

            if (editId) {
                await api(`/api/problems/${editId}`, 'PUT', body);
            } else {
                id = (await api('/api/problems', 'POST', body)).problem_id;
            }

            // Fotos gehen über den Upload-Endpunkt (Medienverarbeitung)
            if (photos.length) {
                const form = new FormData();
                for (const photo of photos) form.append('photos', photo);
                await api(`/api/problems/${id}/photos`, 'POST', form);
            }

            message = editId ? 'Auftrag gespeichert.' : 'Auftrag veröffentlicht.';
            showJobForm = false;
            await invalidateAll();
        } catch (error) {
            message = error.message;
        } finally {
            saving = false;
        }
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

                            <label class="block">
                                <span class="field-label">Beschreibung</span>
                                <textarea class="field-control rounded-lg" rows="5" bind:value={job.description} maxlength="2000" placeholder="Was soll gemacht werden?" required></textarea>
                            </label>

                            <div class="grid gap-5 sm:grid-cols-3">
                                <label class="block">
                                    <span class="field-label">Budget (Lek)</span>
                                    <input class="field-control rounded-lg" type="number" min="1" bind:value={job.budget} placeholder="optional" />
                                </label>
                                <label class="block">
                                    <span class="field-label">Wunschtermin</span>
                                    <input class="field-control rounded-lg" type="date" bind:value={job.preferred_date} />
                                </label>
                                <label class="block">
                                    <span class="field-label">Telefon</span>
                                    <input class="field-control rounded-lg" type="tel" bind:value={job.contact_phone} required />
                                </label>
                            </div>

                            <label class="block">
                                <span class="field-label">Dringlichkeit</span>
                                <select class="field-control rounded-lg sm:w-60" bind:value={job.urgency}>
                                    <option value="low">Kann warten</option>
                                    <option value="normal">Normal</option>
                                    <option value="high">Bald</option>
                                    <option value="emergency">Notfall</option>
                                </select>
                            </label>

                            <label class="block">
                                <span class="field-label">Fotos</span>
                                <input type="file" accept="image/png,image/jpeg,image/webp" multiple onchange={(e) => (photos = [...e.currentTarget.files])} class="text-sm text-ink/60 file:mr-3 file:cursor-pointer file:rounded-lg file:border-0 file:bg-cream file:px-4 file:py-2 file:font-semibold file:text-ink" />
                            </label>

                            <div class="flex justify-end gap-3 border-t border-ink/10 pt-5">
                                <button type="button" onclick={() => (showJobForm = false)} class="rounded-lg border border-ink/20 px-5 py-2.5 text-sm font-semibold hover:bg-cream">Abbrechen</button>
                                <button disabled={saving} class="rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-dark disabled:opacity-50">
                                    {editId ? 'Speichern' : 'Veröffentlichen'}
                                </button>
                            </div>
                        </form>
                    {/if}

