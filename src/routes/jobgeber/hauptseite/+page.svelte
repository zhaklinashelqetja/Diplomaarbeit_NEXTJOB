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

    async function cancelJob(item) {
        if (!confirm(`„${item.title}" stornieren?`)) return;

        try {
            await api(`/api/problems/${item.problem_id}`, 'DELETE');
            message = 'Auftrag storniert.';
            await invalidateAll();
        } catch (error) {
            message = error.message;
        }
    }

    // Bezahlung pro Auftrag über Paysera (Ziel 19), kein Abo
    async function payJob(item) {
        try {
            const result = await api('/api/payments/paysera', 'POST', { problem_id: item.problem_id });
            location.href = result.redirect_url;
        } catch {
            message = 'Die Bezahlung über Paysera ist noch nicht verfügbar.';
        }
    }

    // ---------- Beiträge ----------

    let post = $state({ title: '', caption: '', hashtags: '' });
    let postImage = $state(null);
    let postEditId = $state(null);

    function hashtags(text) {
        return (text ?? '')
            .split(/[\s,]+/)
            .filter(Boolean)
            .map((tag) => `#${tag.replace(/^#+/, '')}`);
    }

    function editPost(item) {
        post = { title: item.title, caption: item.caption ?? '', hashtags: item.hashtags ?? '' };
        postEditId = item.post_id;
        postImage = null;
        scrollTo({ top: 0 });
    }

    function resetPost() {
        post = { title: '', caption: '', hashtags: '' };
        postEditId = null;
        postImage = null;
    }

    async function savePost(event) {
        event.preventDefault();
        saving = true;

        try {
            const form = new FormData();
            form.append('title', post.title);
            form.append('caption', post.caption);
            form.append('hashtags', hashtags(post.hashtags).join(' '));
            if (postImage) form.append('image', postImage);

            if (postEditId) {
                await api(`/api/posts/${postEditId}`, 'PUT', form);
            } else {
                await api('/api/posts', 'POST', form);
            }

            message = 'Beitrag gespeichert.';
            resetPost();
            await invalidateAll();
        } catch (error) {
            message = error.message;
        } finally {
            saving = false;
        }
    }

    async function deletePost(item) {
        if (!confirm(`Beitrag „${item.title}" löschen?`)) return;

        try {
            await api(`/api/posts/${item.post_id}`, 'DELETE');
            await invalidateAll();
        } catch (error) {
            message = error.message;
        }
    }
</script>

<svelte:head>
    <title>Jobgeber | NextJob</title>
</svelte:head>

<div class="min-h-[70vh] bg-white">
    {#if !user || data.error}
        <div class="mx-auto max-w-md px-6 py-24 text-center">
            <h1 class="font-display text-3xl font-medium tracking-tight normal-case">{data.error ?? 'Bitte einloggen.'}</h1>
            <a href={resolve('/auth/login')} class="mt-8 inline-flex rounded-lg bg-teal px-5 py-3 text-sm font-semibold text-white hover:bg-teal-dark">Zum Login</a>
        </div>
    {:else}
        <div class="mx-auto grid max-w-7xl gap-10 px-6 py-10 lg:grid-cols-[260px_1fr]">
            <!-- Profil links (wie Fiverr) -->
            <aside class="space-y-4 lg:sticky lg:top-24 lg:self-start">
                <section class="rounded-xl border border-ink/10 p-6 text-center">
                    <div class="mx-auto grid size-20 place-items-center rounded-full bg-sage font-display text-2xl">{initials}</div>
                    <h1 class="mt-4 font-display text-xl font-medium tracking-tight normal-case">{name}</h1>
                    <p class="mt-1 flex items-center justify-center gap-1 text-sm text-ink/60">
                        Jobgeber {#if user.neighborhood}· <MapPin size={13} /> {user.neighborhood}{/if}
                    </p>

                    <button onclick={newJob} class="mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-teal py-2.5 text-sm font-semibold text-white hover:bg-teal-dark">
                        <Plus size={17} /> Auftrag erstellen
                    </button>
                    <button onclick={() => (tab = 'posts')} class="mt-2 w-full rounded-lg border border-ink/20 py-2.5 text-sm font-semibold hover:bg-cream">
                        Beitrag schreiben
                    </button>

                    <dl class="mt-6 divide-y divide-ink/10 border-t border-ink/10 text-left text-sm">
                        <div class="flex justify-between py-3"><dt class="text-ink/60">Offene Aufträge</dt><dd class="font-semibold">{openJobs.length}</dd></div>
                        <div class="flex justify-between py-3"><dt class="text-ink/60">Angebote erhalten</dt><dd class="font-semibold">{offerCount}</dd></div>
                        <div class="flex justify-between pt-3"><dt class="text-ink/60">Beiträge</dt><dd class="font-semibold">{data.posts.length}</dd></div>
                    </dl>
                </section>

                <section class="rounded-xl border border-ink/10 p-5 text-sm">
                    <h2 class="font-display text-base font-medium normal-case">Bezahlung pro Auftrag</h2>
                    <p class="mt-1 leading-6 text-ink/60">Du zahlst sicher über Paysera, erst wenn ein Auftrag vergeben ist. Kein Abo.</p>
                </section>
            </aside>

            <main>
                <h2 class="font-display text-3xl font-medium tracking-tight normal-case">Hallo, {user.first_name}</h2>
                <p class="mt-1 text-ink/60">
                    {offerCount ? `${offerCount} Angebote warten auf deine Antwort.` : 'Hier verwaltest du deine Aufträge und Beiträge.'}
                </p>

                <div class="mt-6 flex gap-7 border-b border-ink/10">
                    {#each [['jobs', 'Aufträge'], ['posts', 'Beiträge']] as [key, label] (key)}
                        <button
                            onclick={() => (tab = key)}
                            class="-mb-px border-b-2 pb-3 font-semibold {tab === key ? 'border-teal text-ink' : 'border-transparent text-ink/45 hover:text-ink'}"
                        >{label}</button>
                    {/each}
                </div>

                {#if message}
                    <p class="mt-5 flex justify-between rounded-lg bg-sky/25 px-4 py-3 text-sm">
                        {message} <button onclick={() => (message = '')}><X size={16} /></button>
                    </p>
                {/if}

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

                    {#if data.jobs.length}
                        <div class="mt-6 overflow-hidden rounded-xl border border-ink/10">
                            <div class="hidden grid-cols-[1fr_120px_110px_170px] gap-4 bg-cream px-5 py-3 text-xs font-semibold text-ink/50 md:grid">
                                <span>Auftrag</span><span>Budget</span><span>Status</span><span></span>
                            </div>

                            {#each data.jobs as item (item.problem_id)}
                                <div class="grid items-center gap-3 border-t border-ink/10 px-5 py-4 first:border-t-0 md:grid-cols-[1fr_120px_110px_170px] md:gap-4 md:first:border-t">
                                    <div class="flex min-w-0 items-center gap-4">
                                        <div class="grid h-12 w-16 shrink-0 place-items-center overflow-hidden rounded-md bg-sage/40 font-display">
                                            {#if item.cover_photo}
                                                <img src={imageUrl(item.cover_photo)} alt="" class="h-full w-full object-cover" />
                                            {:else}
                                                {categoryName(item.category).charAt(0)}
                                            {/if}
                                        </div>
                                        <div class="min-w-0">
                                            <h3 class="truncate font-semibold">{item.title}</h3>
                                            <p class="truncate text-sm text-ink/50">{categoryName(item.category)} · {item.neighborhood} · {item.offer_count ?? 0} Angebote</p>
                                        </div>
                                    </div>
                                    <span class="text-sm">{formatPrice(item.budget)}</span>
                                    <span class="text-sm font-semibold {item.status === 'open' ? 'text-teal-dark' : 'text-ink/55'}">{statusLabels[item.status]}</span>
                                    <div class="flex gap-4 text-sm font-semibold text-ink/60 md:justify-end">
                                        {#if item.status === 'open'}
                                            <button onclick={() => editJob(item.problem_id)} class="hover:text-ink">Bearbeiten</button>
                                        {/if}
                                        {#if ['assigned', 'in_progress', 'completed'].includes(item.status)}
                                            <button onclick={() => payJob(item)} class="hover:text-ink">Bezahlen</button>
                                        {/if}
                                        {#if !['completed', 'cancelled'].includes(item.status)}
                                            <button onclick={() => cancelJob(item)} class="hover:text-ink">Stornieren</button>
                                        {/if}
                                    </div>
                                </div>
                            {/each}
                        </div>
                    {:else if !showJobForm}
                        <div class="mt-6 rounded-xl border border-ink/10 px-6 py-12 text-center">
                            <img src="/images/carpenter-workshop.jpg" alt="" class="mx-auto aspect-[3/2] w-56 rounded-lg object-cover" />
                            <h3 class="mt-5 font-display text-xl font-medium">Noch kein Auftrag</h3>
                            <p class="mx-auto mt-2 max-w-sm text-sm text-ink/60">Beschreib, was zu tun ist. Jobnehmer aus deiner Nähe schicken dir Angebote.</p>
                            <button onclick={newJob} class="mt-5 rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-dark">Ersten Auftrag erstellen</button>
                        </div>
                    {/if}

                <!-- ================= Beiträge ================= -->
                {:else}
                    <form onsubmit={savePost} class="mt-6 rounded-xl border border-ink/10 p-5">
                        <div class="flex gap-4">
                            <div class="grid size-10 shrink-0 place-items-center rounded-full bg-sage text-sm font-semibold">{initials}</div>
                            <div class="flex-1 space-y-1">
                                <input bind:value={post.title} maxlength="100" required placeholder="Worüber möchtest du berichten?" class="w-full border-0 p-1 text-lg font-semibold placeholder:text-ink/40 focus:ring-0" />
                                <textarea bind:value={post.caption} maxlength="600" rows="3" placeholder="Erzähl mehr dazu …" class="w-full resize-none border-0 p-1 placeholder:text-ink/40 focus:ring-0"></textarea>
                                <input bind:value={post.hashtags} placeholder="#hashtags" class="w-full border-0 p-1 text-sm text-teal-dark placeholder:text-ink/40 focus:ring-0" />
                            </div>
                        </div>
                        <div class="mt-3 flex items-center justify-between border-t border-ink/10 pt-3">
                            <label class="flex cursor-pointer items-center gap-2 text-sm font-semibold text-ink/60 hover:text-ink">
                                <ImagePlus size={18} /> {postImage ? postImage.name : 'Foto'}
                                <input type="file" accept="image/png,image/jpeg,image/webp" class="hidden" onchange={(e) => (postImage = e.currentTarget.files[0])} />
                            </label>
                            <div class="flex gap-2">
                                {#if postEditId}
                                    <button type="button" onclick={resetPost} class="rounded-lg border border-ink/20 px-4 py-2 text-sm font-semibold">Abbrechen</button>
                                {/if}
                                <button disabled={saving} class="rounded-lg bg-teal px-5 py-2 text-sm font-semibold text-white hover:bg-teal-dark disabled:opacity-50">
                                    {postEditId ? 'Speichern' : 'Posten'}
                                </button>
                            </div>
                        </div>
                    </form>

                    <div class="mt-4 space-y-4">
                        {#each data.posts as item (item.post_id)}
                            <article class="overflow-hidden rounded-xl border border-ink/10">
                                <div class="p-5">
                                    <div class="flex items-center gap-3">
                                        <div class="grid size-10 place-items-center rounded-full bg-sage text-sm font-semibold">{initials}</div>
                                        <div>
                                            <p class="text-sm font-semibold">{name}</p>
                                            <p class="text-xs text-ink/50">{new Date(item.created_at).toLocaleDateString('de-DE')}</p>
                                        </div>
                                        <div class="ml-auto flex gap-4 text-sm font-semibold text-ink/55">
                                            <button onclick={() => editPost(item)} class="hover:text-ink">Bearbeiten</button>
                                            <button onclick={() => deletePost(item)} class="hover:text-ink">Löschen</button>
                                        </div>
                                    </div>
                                    <h3 class="mt-4 font-display text-lg font-medium">{item.title}</h3>
                                    {#if item.caption}<p class="mt-1 whitespace-pre-wrap leading-7">{item.caption}</p>{/if}
                                    {#if item.hashtags}<p class="mt-2 text-sm font-semibold text-teal-dark">{hashtags(item.hashtags).join(' ')}</p>{/if}
                                </div>
                                {#if item.image_path}
                                    <img src={imageUrl(item.image_path)} alt="" class="max-h-[480px] w-full object-cover" />
                                {/if}
                            </article>
                        {:else}
                            <p class="py-10 text-center text-sm text-ink/50">Noch keine Beiträge.</p>
                        {/each}
                    </div>
                {/if}
            </main>
        </div>
    {/if}
</div>
