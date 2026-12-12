<script>
    import { beforeNavigate } from '$app/navigation';
    import { API_URL } from '$lib/api.js';
    import * as m from '$lib/paraglide/messages.js';

    let { data } = $props();

    const languages = [
        { code: 'de', label: 'Deutsch' },
        { code: 'en', label: 'English' },
        { code: 'sq', label: 'Shqip' }
    ];

    // Nur der Hero (oben auf der Startseite) ist bearbeitbar
    const fields = [
        { key: 'home_hero_title1', label: 'Titel Zeile 1' },
        { key: 'home_hero_title2', label: 'Titel Zeile 2' },
        { key: 'home_hero_description1', label: 'Text Zeile 1' },
        { key: 'home_hero_description2', label: 'Text Zeile 2' }
    ];

    // Das Hero-Foto gilt für alle Sprachen (lang = 'all')
    const imageFallback = '/images/creative-work.jpg';

    let lang = $state('de');
    let values = $state({ de: {}, en: {}, sq: {}, all: {} }); // was im Formular steht
    let saved = $state({ de: {}, en: {}, sq: {}, all: {} }); // was in der Datenbank steht
    let message = $state('');
    let busy = $state(false);
    let showUrl = $state(false);

    // Standardtext aus Paraglide (wenn noch nichts gespeichert ist)
    function defaultText(key, code) {
        return m[key]({}, { locale: code });
    }

    // Formular einmal beim Laden füllen
    // svelte-ignore state_referenced_locally
    const loaded = data.content ?? {};

    for (const l of languages) {
        for (const field of fields) {
            const value = loaded[l.code]?.[field.key] ?? defaultText(field.key, l.code);
            values[l.code][field.key] = value;
            saved[l.code][field.key] = value;
        }
    }
    values.all.hero_image = loaded.de?.hero_image ?? imageFallback;
    saved.all.hero_image = values.all.hero_image;

    // Felder der aktuellen Sprache, die noch nicht gespeichert sind
    const changed = $derived(fields.filter((f) => values[lang][f.key] !== saved[lang][f.key]));

    // Gibt es irgendwo (alle Sprachen) ungespeicherte Änderungen?
    const anyChanges = $derived(
        languages.some((l) => fields.some((f) => values[l.code][f.key] !== saved[l.code][f.key]))
    );

    // Warnung, wenn man die Seite mit ungespeicherten Änderungen verlässt
    beforeNavigate(({ type, cancel }) => {
        if (!anyChanges) return;
        if (type === 'leave') cancel(); // Browser zeigt seine eigene Warnung
        else if (!confirm('Ungespeicherte Änderungen verwerfen?')) cancel();
    });

    async function putContent(key, saveLang, value) {
        const response = await fetch(`${API_URL}/api/content/${key}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                Authorization: `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({ lang: saveLang, value })
        });
        if (!response.ok) throw new Error(`Fehler ${response.status}`);
    }

    // Alle geänderten Texte der aktuellen Sprache speichern
    async function saveTexts() {
        const empty = changed.find((f) => !values[lang][f.key].trim());
        if (empty) {
            message = `"${empty.label}" darf nicht leer sein.`;
            return;
        }

        busy = true;
        message = 'Speichert ...';
        try {
            for (const field of changed) {
                const value = values[lang][field.key].trim();
                await putContent(field.key, lang, value);
                saved[lang][field.key] = value;
            }
            message = 'Gespeichert. Die Startseite zeigt jetzt die neuen Texte.';
        } catch (error) {
            message = `Speichern fehlgeschlagen (${error.message}).`;
        }
        busy = false;
    }

    async function saveImage(url) {
        await putContent('hero_image', 'all', url);
        values.all.hero_image = url;
        saved.all.hero_image = url;
    }

    // Foto hochladen, danach direkt als Hero-Foto speichern
    async function uploadPhoto(event) {
        const file = event.currentTarget.files?.[0];
        event.currentTarget.value = '';
        if (!file) return;

        if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) {
            message = 'Nur PNG, JPG oder WEBP.';
            return;
        }
        if (file.size > 8 * 1024 * 1024) {
            message = 'Das Foto ist zu groß (max. 8 MB).';
            return;
        }

        busy = true;
        message = 'Foto wird hochgeladen ...';
        try {
            const body = new FormData();
            body.append('photo', file);

            const response = await fetch(`${API_URL}/api/content/upload`, {
                method: 'POST',
                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
                body
            });
            if (!response.ok) throw new Error(`Fehler ${response.status}`);

            const result = await response.json();
            await saveImage(`${API_URL}${result.url}`);
            message = 'Neues Foto gespeichert.';
        } catch (error) {
            message = `Upload fehlgeschlagen (${error.message}).`;
        }
        busy = false;
    }

    // Ersatz, solange es den Upload noch nicht gibt: Bild-URL einfügen
    async function saveImageUrl() {
        const url = values.all.hero_image.trim();
        if (!url.startsWith('https://')) {
            message = 'Die Bild-URL muss mit https:// beginnen.';
            return;
        }
        busy = true;
        try {
            await saveImage(url);
            message = 'Neues Foto gespeichert.';
        } catch (error) {
            message = `Speichern fehlgeschlagen (${error.message}).`;
        }
        busy = false;
    }

    async function resetImage() {
        busy = true;
        try {
            await saveImage(imageFallback);
            message = 'Standardfoto wiederhergestellt.';
        } catch (error) {
            message = `Speichern fehlgeschlagen (${error.message}).`;
        }
        busy = false;
    }
</script>

<svelte:head>
    <title>Startseite bearbeiten | NextJob Admin</title>
</svelte:head>

<div class="min-h-screen bg-[#F5F1EE] text-[#2A2E38]">
    <main class="mx-auto max-w-6xl px-5 py-8 sm:px-8 sm:py-12">
        <section class="flex flex-col justify-between gap-6 border-b border-[#2A2E38]/15 pb-8 md:flex-row md:items-end">
            <div>
                <a href="/admin" class="text-sm text-[#2A2E38]/60 hover:text-[#2A2E38]">← Admin-Dashboard</a>
                <h1 class="mt-4 text-4xl font-semibold tracking-tight">
                    Startseite bearbeiten<span class="text-[#62AA97]">.</span>
                </h1>
                <p class="mt-3 max-w-xl text-sm leading-7 text-[#2A2E38]/65">
                    Titel, Text und Foto oben auf der Startseite. Rechts siehst du sofort, wie es aussieht.
                </p>
            </div>
            <a href="/" target="_blank" rel="noreferrer" class="text-sm font-semibold underline underline-offset-4 hover:text-[#62AA97]">
                Startseite öffnen ↗
            </a>
        </section>

        {#if message}
            <p class="mt-6 border-l-4 border-[#62AA97] bg-white px-4 py-3 text-sm" aria-live="polite">{message}</p>
        {/if}

        <div class="mt-8 grid gap-8 lg:grid-cols-[1fr_1.1fr]">
            <!-- Formular -->
            <div class="space-y-8">
                <!-- Foto (gilt für alle Sprachen) -->
                <section class="border border-[#2A2E38]/10 bg-white p-5 sm:p-6">
                    <h2 class="border-l-2 border-[#A8B79E] pl-3 text-lg font-semibold">Foto</h2>
                    <p class="mt-1 pl-3 text-xs text-[#2A2E38]/50">Gilt für alle Sprachen. PNG, JPG oder WEBP, max. 8 MB.</p>

                    <div class="mt-5 flex flex-wrap items-center gap-3">
                        <label class="cursor-pointer bg-[#2A2E38] px-4 py-2 text-sm font-semibold text-white hover:bg-[#62AA97] {busy ? 'pointer-events-none opacity-50' : ''}">
                            Foto hochladen
                            <input type="file" accept="image/png,image/jpeg,image/webp" class="hidden" onchange={uploadPhoto} disabled={busy} />
                        </label>
                        <button type="button" onclick={resetImage} disabled={busy || saved.all.hero_image === imageFallback} class="text-sm text-[#2A2E38]/60 underline underline-offset-4 hover:text-[#2A2E38] disabled:no-underline disabled:opacity-40">
                            Standardfoto
                        </button>
                        <button type="button" onclick={() => (showUrl = !showUrl)} class="text-sm text-[#2A2E38]/60 underline underline-offset-4 hover:text-[#2A2E38]">
                            oder Bild-URL
                        </button>
                    </div>

                    {#if showUrl}
                        <div class="mt-4 flex gap-2">
                            <input bind:value={values.all.hero_image} aria-label="Bild-URL" placeholder="https://..." class="w-full border border-[#2A2E38]/20 px-3 py-2 text-sm" />
                            <button type="button" onclick={saveImageUrl} disabled={busy} class="border border-[#2A2E38] px-4 py-2 text-sm font-semibold hover:bg-[#2A2E38] hover:text-white disabled:opacity-50">Speichern</button>
                        </div>
                    {/if}
                </section>

                <!-- Texte pro Sprache -->
                <section class="border border-[#2A2E38]/10 bg-white p-5 sm:p-6">
                    <div class="flex flex-wrap items-center justify-between gap-4">
                        <h2 class="border-l-2 border-[#A8B79E] pl-3 text-lg font-semibold">Texte</h2>
                        <div class="flex border border-[#2A2E38]/15">
                            {#each languages as l}
                                <button
                                    type="button"
                                    onclick={() => (lang = l.code)}
                                    class="px-4 py-2 text-sm {lang === l.code ? 'bg-[#2A2E38] text-white' : 'bg-white text-[#2A2E38]/70'}"
                                >
                                    {l.label}
                                </button>
                            {/each}
                        </div>
                    </div>

                    {#each fields as field}
                        {@const id = `${lang}-${field.key}`}
                        {@const isChanged = values[lang][field.key] !== saved[lang][field.key]}
                        <div class="mt-5">
                            <div class="flex items-baseline justify-between gap-3">
                                <label for={id} class="text-sm font-semibold">
                                    {field.label}
                                    {#if isChanged}<span class="ml-2 text-xs font-normal text-[#62AA97]">● nicht gespeichert</span>{/if}
                                </label>
                                <button
                                    type="button"
                                    onclick={() => (values[lang][field.key] = defaultText(field.key, lang))}
                                    disabled={values[lang][field.key] === defaultText(field.key, lang)}
                                    class="text-xs text-[#2A2E38]/50 underline underline-offset-4 hover:text-[#2A2E38] disabled:no-underline disabled:opacity-40"
                                >
                                    Standardtext
                                </button>
                            </div>
                            <input id={id} maxlength="120" bind:value={values[lang][field.key]} class="mt-2 w-full border border-[#2A2E38]/20 px-3 py-2 text-sm" />
                        </div>
                    {/each}

                    <button
                        type="button"
                        onclick={saveTexts}
                        disabled={busy || changed.length === 0}
                        class="mt-6 w-full bg-[#2A2E38] px-4 py-3 text-sm font-semibold text-white hover:bg-[#62AA97] disabled:opacity-40"
                    >
                        {changed.length === 0 ? 'Alles gespeichert' : `${changed.length} Änderung${changed.length === 1 ? '' : 'en'} speichern`}
                    </button>
                </section>
            </div>

            <!-- Live-Vorschau -->
            <aside class="lg:sticky lg:top-8 lg:self-start">
                <p class="mb-3 text-xs font-semibold uppercase tracking-[0.16em] text-[#2A2E38]/45">
                    Vorschau · {languages.find((l) => l.code === lang).label}
                </p>
                <div class="grid grid-cols-[1.2fr_1fr] border border-[#2A2E38]/10 bg-[#F5F1EE]">
                    <div class="flex flex-col justify-center p-6 sm:p-8">
                        <h3 class="text-3xl font-semibold leading-none tracking-tight sm:text-4xl">
                            {values[lang].home_hero_title1}<br />
                            {values[lang].home_hero_title2}<span class="text-[#62AA97]">.</span>
                        </h3>
                        <p class="mt-5 text-sm leading-6 text-[#2A2E38]/70">
                            {values[lang].home_hero_description1}<br />
                            {values[lang].home_hero_description2}
                        </p>
                        <span class="mt-6 w-fit bg-[#2A2E38] px-4 py-2 text-xs font-semibold text-white">{m.home_find_professional({}, { locale: lang })} ↗</span>
                    </div>
                    <img src={values.all.hero_image} alt="Vorschau Hero-Foto" class="h-full min-h-72 w-full object-cover" />
                </div>
                <p class="mt-2 text-xs text-[#2A2E38]/45">Vereinfachte Ansicht. Auf der echten Startseite ist der Hero größer.</p>
            </aside>
        </div>
    </main>
</div>
