<script>
    import { invalidateAll } from '$app/navigation';
    import { formatNumber, formatDate } from '$lib/l10n.js';
    import { resolve } from '$app/paths';
    import { API_URL, localizedUrl } from '$lib/api.js';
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
        open: m.worker_open(),
        assigned: m.job_status_assigned(),
        in_progress: m.admin_manage_status_progress(),
        completed: m.admin_manage_status_completed(),
        cancelled: m.job_status_cancelled()
    };

    const openJobs = $derived(data.jobs.filter((job) => job.status === 'open'));
    const offerCount = $derived(openJobs.reduce((sum, job) => sum + Number(job.offer_count ?? 0), 0));

    // Kategorien kommen englisch aus der Datenbank, z. B. "Plumber"
    function categoryName(name) {
        const label = m[`worker_category_${name}`];
        return typeof label === 'function' ? label() : name;
    }

    function formatPrice(value) {
        return value ? `${formatNumber(Number(value))} Lek` : m.employer_price_negotiable();
    }

    function imageUrl(path) {
        return path ? `${API_URL}${path}` : '';
    }

    // Eine Anfrage an die API mit dem Login-Token
    async function api(path, method, body) {
        const isForm = body instanceof FormData;
        const response = await fetch(method === 'GET' ? localizedUrl(path) : `${API_URL}${path}`, {
            method,
            headers: {
                Authorization: `Bearer ${localStorage.getItem('token')}`,
                ...(body && !isForm ? { 'Content-Type': 'application/json' } : {})
            },
            body: body && !isForm ? JSON.stringify(body) : body
        });

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(result.error ?? m.common_error());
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

            message = editId ? m.employer_job_saved() : m.employer_job_published();
            showJobForm = false;
            await invalidateAll();
        } catch (error) {
            message = error.message;
        } finally {
            saving = false;
        }
    }

    async function cancelJob(item) {
        if (!confirm(m.employer_cancel_confirm({ title: item.title_localized ?? item.title }))) return;

        try {
            await api(`/api/problems/${item.problem_id}`, 'DELETE');
            message = m.employer_job_cancelled();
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
            message = m.employer_paysera_unavailable();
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

            message = m.employer_post_saved();
            resetPost();
            await invalidateAll();
        } catch (error) {
            message = error.message;
        } finally {
            saving = false;
        }
    }

    async function deletePost(item) {
        if (!confirm(m.employer_delete_post_confirm({ title: item.title }))) return;

        try {
            await api(`/api/posts/${item.post_id}`, 'DELETE');
            await invalidateAll();
        } catch (error) {
            message = error.message;
        }
    }
</script>

<svelte:head>
    <title>{m.public_profile_employer()} | NextJob</title>
</svelte:head>

<div class="min-h-[70vh] bg-white">
    {#if !user || data.error}
        <div class="mx-auto max-w-md px-6 py-24 text-center">
            <h1 class="font-display text-3xl font-medium tracking-tight normal-case">{data.error ?? m.verify_login_required()}</h1>
            <a href={resolve('/auth/login')} class="mt-8 inline-flex rounded-lg bg-teal px-5 py-3 text-sm font-semibold text-white hover:bg-teal-dark">{m.employer_login_link()}</a>
        </div>
    {:else}
        <div class="mx-auto grid max-w-7xl gap-10 px-6 py-10 lg:grid-cols-[260px_1fr]">
            <!-- Profil links (wie Fiverr) -->
            <aside class="space-y-4 lg:sticky lg:top-24 lg:self-start">
                <section class="rounded-xl border border-ink/10 p-6 text-center">
                    <div class="mx-auto grid size-20 place-items-center rounded-full bg-sage font-display text-2xl">{initials}</div>
                    <h1 class="mt-4 font-display text-xl font-medium tracking-tight normal-case">{name}</h1>
                    <p class="mt-1 flex items-center justify-center gap-1 text-sm text-ink/60">
                        {m.public_profile_employer()} {#if user.neighborhood}· <MapPin size={13} /> {user.neighborhood}{/if}
                    </p>

                    <button onclick={newJob} class="mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-teal py-2.5 text-sm font-semibold text-white hover:bg-teal-dark">
                        <Plus size={17} /> {m.employer_create_job()}
                    </button>
                    <button onclick={() => (tab = 'posts')} class="mt-2 w-full rounded-lg border border-ink/20 py-2.5 text-sm font-semibold hover:bg-cream">
                        {m.employer_write_post()}
                    </button>

                    <dl class="mt-6 divide-y divide-ink/10 border-t border-ink/10 text-left text-sm">
                        <div class="flex justify-between py-3"><dt class="text-ink/60">{m.employer_open_jobs()}</dt><dd class="font-semibold">{openJobs.length}</dd></div>
                        <div class="flex justify-between py-3"><dt class="text-ink/60">{m.employer_offers_received()}</dt><dd class="font-semibold">{offerCount}</dd></div>
                        <div class="flex justify-between pt-3"><dt class="text-ink/60">{m.employer_posts()}</dt><dd class="font-semibold">{data.posts.length}</dd></div>
                    </dl>
                </section>

                <section class="rounded-xl border border-ink/10 p-5 text-sm">
                    <h2 class="font-display text-base font-medium normal-case">{m.employer_payment_title()}</h2>
                    <p class="mt-1 leading-6 text-ink/60">{m.employer_payment_text()}</p>
                </section>
            </aside>

            <main>
                <h2 class="font-display text-3xl font-medium tracking-tight normal-case">{m.employer_greeting({ name: user.first_name })}</h2>
                <p class="mt-1 text-ink/60">
                    {offerCount === 1
                        ? m.employer_one_waiting()
                        : offerCount > 1
                            ? m.employer_many_waiting({ count: offerCount })
                            : m.employer_manage_intro()}
                </p>

                <div class="mt-6 flex gap-7 border-b border-ink/10">
                    {#each [['jobs', m.employer_jobs()], ['posts', m.employer_posts()]] as [key, label] (key)}
                        <button
                            onclick={() => (tab = key)}
                            class="-mb-px border-b-2 pb-3 font-semibold {tab === key ? 'border-teal text-ink' : 'border-transparent text-ink/45 hover:text-ink'}"
                        >{label}</button>
                    {/each}
                </div>

                {#if message}
                    <p class="mt-5 flex justify-between rounded-lg bg-sky/25 px-4 py-3 text-sm">
                        {message} <button aria-label={m.employer_confirm_close()} onclick={() => (message = '')}><X size={16} /></button>
                    </p>
                {/if}

                <!-- ================= Aufträge ================= -->
                {#if tab === 'jobs'}
                    {#if showJobForm}
                        <form onsubmit={saveJob} class="mt-6 space-y-5 rounded-xl border border-ink/10 p-6">
                            <h3 class="font-display text-xl font-medium">{editId ? m.employer_edit_job() : m.employer_new_job()}</h3>

                            <label class="block">
                                <span class="field-label">{m.employer_title()}</span>
                                <input class="field-control rounded-lg" bind:value={job.title} maxlength="150" placeholder={m.employer_title_example()} required />
                            </label>

                            <div class="grid gap-5 sm:grid-cols-2">
                                <label class="block">
                                    <span class="field-label">{m.worker_category()}</span>
                                    <select class="field-control rounded-lg" bind:value={job.category_id} required>
                                        <option value="" disabled>{m.employer_select()}</option>
                                        {#each data.categories as c (c.category_id)}
                                            <option value={c.category_id}>{c.name_localized ?? categoryName(c.name)}</option>
                                        {/each}
                                    </select>
                                </label>
                                <label class="block">
                                    <span class="field-label">{m.employer_neighborhood()}</span>
                                    <select class="field-control rounded-lg" bind:value={job.neighborhood_id} required>
                                        <option value="" disabled>{m.employer_select()}</option>
                                        {#each data.neighborhoods as n (n.neighborhood_id)}
                                            <option value={n.neighborhood_id}>{n.name}</option>
                                        {/each}
                                    </select>
                                </label>
                            </div>

                            <label class="block">
                                <span class="field-label">{m.admin_manage_job_description()}</span>
                                <textarea class="field-control rounded-lg" rows="5" bind:value={job.description} maxlength="2000" placeholder={m.employer_description_hint()} required></textarea>
                            </label>

                            <div class="grid gap-5 sm:grid-cols-3">
                                <label class="block">
                                    <span class="field-label">{m.employer_budget()}</span>
                                    <input class="field-control rounded-lg" type="number" min="1" bind:value={job.budget} placeholder={m.employer_optional()} />
                                </label>
                                <label class="block">
                                    <span class="field-label">{m.employer_date()}</span>
                                    <input class="field-control rounded-lg" type="date" bind:value={job.preferred_date} />
                                </label>
                                <label class="block">
                                    <span class="field-label">{m.profile_phone()}</span>
                                    <input class="field-control rounded-lg" type="tel" bind:value={job.contact_phone} required />
                                </label>
                            </div>

                            <label class="block">
                                <span class="field-label">{m.employer_urgency()}</span>
                                <select class="field-control rounded-lg sm:w-60" bind:value={job.urgency}>
                                    <option value="low">{m.employer_low()}</option>
                                    <option value="normal">{m.employer_normal()}</option>
                                    <option value="high">{m.employer_high()}</option>
                                    <option value="emergency">{m.employer_emergency()}</option>
                                </select>
                            </label>

                            <label class="block">
                                <span class="field-label">{m.employer_photos()}</span>
                                <input type="file" accept="image/png,image/jpeg,image/webp" multiple onchange={(e) => (photos = [...e.currentTarget.files])} class="text-sm text-ink/60 file:mr-3 file:cursor-pointer file:rounded-lg file:border-0 file:bg-cream file:px-4 file:py-2 file:font-semibold file:text-ink" />
                            </label>

                            <div class="flex justify-end gap-3 border-t border-ink/10 pt-5">
                                <button type="button" onclick={() => (showJobForm = false)} class="rounded-lg border border-ink/20 px-5 py-2.5 text-sm font-semibold hover:bg-cream">{m.common_cancel()}</button>
                                <button disabled={saving} class="rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-dark disabled:opacity-50">
                                    {editId ? m.common_save() : m.employer_publish()}
                                </button>
                            </div>
                        </form>
                    {/if}

                    {#if data.jobs.length}
                        <div class="mt-6 overflow-hidden rounded-xl border border-ink/10">
                            <div class="hidden grid-cols-[1fr_120px_110px_170px] gap-4 bg-cream px-5 py-3 text-xs font-semibold text-ink/50 md:grid">
                                <span>{m.worker_job_singular()}</span><span>{m.employer_budget_label()}</span><span>{m.employer_status()}</span><span></span>
                            </div>

                            {#each data.jobs as item (item.problem_id)}
                                <div class="grid items-center gap-3 border-t border-ink/10 px-5 py-4 first:border-t-0 md:grid-cols-[1fr_120px_110px_170px] md:gap-4 md:first:border-t">
                                    <div class="flex min-w-0 items-center gap-4">
                                        <div class="grid h-12 w-16 shrink-0 place-items-center overflow-hidden rounded-md bg-sage/40 font-display">
                                            {#if item.cover_photo}
                                                <img src={imageUrl(item.cover_photo)} alt="" class="h-full w-full object-cover" />
                                            {:else}
                                                {(item.category_localized ?? categoryName(item.category)).charAt(0)}
                                            {/if}
                                        </div>
                                        <div class="min-w-0">
                                            <h3 class="truncate font-semibold">{item.title_localized ?? item.title}</h3>
                                            <p class="truncate text-sm text-ink/50">{(item.category_localized ?? categoryName(item.category))} · {item.neighborhood} · {Number(item.offer_count) === 1 ? m.employer_offer_one() : m.employer_offer_many({ count: item.offer_count ?? 0 })}</p>
                                        </div>
                                    </div>
                                    <span class="text-sm">{formatPrice(item.budget)}</span>
                                    <span class="text-sm font-semibold {item.status === 'open' ? 'text-teal-dark' : 'text-ink/55'}">{statusLabels[item.status]}</span>
                                    <div class="flex gap-4 text-sm font-semibold text-ink/60 md:justify-end">
                                        {#if item.status === 'open'}
                                            <button onclick={() => editJob(item.problem_id)} class="hover:text-ink">{m.common_edit()}</button>
                                        {/if}
                                        {#if ['assigned', 'in_progress', 'completed'].includes(item.status)}
                                            <button onclick={() => payJob(item)} class="hover:text-ink">{m.employer_pay()}</button>
                                        {/if}
                                        {#if !['completed', 'cancelled'].includes(item.status)}
                                            <button onclick={() => cancelJob(item)} class="hover:text-ink">{m.employer_cancel_job()}</button>
                                        {/if}
                                    </div>
                                </div>
                            {/each}
                        </div>
                    {:else if !showJobForm}
                        <div class="mt-6 rounded-xl border border-ink/10 px-6 py-12 text-center">
                            <img src="/images/carpenter-workshop.jpg" alt="" class="mx-auto aspect-[3/2] w-56 rounded-lg object-cover" />
                            <h3 class="mt-5 font-display text-xl font-medium">{m.employer_no_job()}</h3>
                            <p class="mx-auto mt-2 max-w-sm text-sm text-ink/60">{m.employer_no_job_hint()}</p>
                            <button onclick={newJob} class="mt-5 rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-dark">{m.employer_first_job()}</button>
                        </div>
                    {/if}

                <!-- ================= Beiträge ================= -->
                {:else}
                    <form onsubmit={savePost} class="mt-6 rounded-xl border border-ink/10 p-5">
                        <div class="flex gap-4">
                            <div class="grid size-10 shrink-0 place-items-center rounded-full bg-sage text-sm font-semibold">{initials}</div>
                            <div class="flex-1 space-y-1">
                                <input bind:value={post.title} maxlength="100" required placeholder={m.employer_post_topic()} class="w-full border-0 p-1 text-lg font-semibold placeholder:text-ink/40 focus:ring-0" />
                                <textarea bind:value={post.caption} maxlength="600" rows="3" placeholder={m.employer_post_body()} class="w-full resize-none border-0 p-1 placeholder:text-ink/40 focus:ring-0"></textarea>
                                <input bind:value={post.hashtags} placeholder="#hashtags" class="w-full border-0 p-1 text-sm text-teal-dark placeholder:text-ink/40 focus:ring-0" />
                            </div>
                        </div>
                        <div class="mt-3 flex items-center justify-between border-t border-ink/10 pt-3">
                            <label class="flex cursor-pointer items-center gap-2 text-sm font-semibold text-ink/60 hover:text-ink">
                                <ImagePlus size={18} /> {postImage ? postImage.name : m.common_photo()}
                                <input type="file" accept="image/png,image/jpeg,image/webp" class="hidden" onchange={(e) => (postImage = e.currentTarget.files[0])} />
                            </label>
                            <div class="flex gap-2">
                                {#if postEditId}
                                    <button type="button" onclick={resetPost} class="rounded-lg border border-ink/20 px-4 py-2 text-sm font-semibold">{m.common_cancel()}</button>
                                {/if}
                                <button disabled={saving} class="rounded-lg bg-teal px-5 py-2 text-sm font-semibold text-white hover:bg-teal-dark disabled:opacity-50">
                                    {postEditId ? m.common_save() : m.employer_post()}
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
                                            <p class="text-xs text-ink/50">{formatDate(item.created_at)}</p>
                                        </div>
                                        <div class="ml-auto flex gap-4 text-sm font-semibold text-ink/55">
                                            <button onclick={() => editPost(item)} class="hover:text-ink">{m.common_edit()}</button>
                                            <button onclick={() => deletePost(item)} class="hover:text-ink">{m.common_delete()}</button>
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
                            <p class="py-10 text-center text-sm text-ink/50">{m.employer_no_posts()}</p>
                        {/each}
                    </div>
                {/if}
            </main>
        </div>
    {/if}
</div>
