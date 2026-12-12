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

