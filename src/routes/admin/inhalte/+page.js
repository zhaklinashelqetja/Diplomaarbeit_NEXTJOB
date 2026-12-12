import { browser } from '$app/environment';
import { redirect } from '@sveltejs/kit';
import { API_URL } from '$lib/api.js';

const emptyContent = { de: {}, en: {}, sq: {} };

// Lädt die aktuellen Startseiten-Inhalte in allen drei Sprachen
async function loadLang(fetch, lang) {
    try {
        const response = await fetch(`${API_URL}/api/content?lang=${lang}`);
        return response.ok ? await response.json() : {};
    } catch {
        return {};
    }
}

export async function load({ fetch }) {
    if (!browser) {
        return { content: emptyContent };
    }

    const token = localStorage.getItem('token');

    if (!token) {
        throw redirect(302, '/login');
    }

    // Nur Admins dürfen die Seite öffnen (gleiche Prüfung wie im Admin-Dashboard)
    const authResponse = await fetch(`${API_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${token}` }
    });

    if (!authResponse.ok) {
        localStorage.removeItem('token');
        throw redirect(302, '/login');
    }

    const authData = await authResponse.json();
    const user = authData.user ?? authData;

    if (!user.is_admin) {
        throw redirect(302, '/');
    }

    const [de, en, sq] = await Promise.all([
        loadLang(fetch, 'de'),
        loadLang(fetch, 'en'),
        loadLang(fetch, 'sq')
    ]);

    return { content: { de, en, sq } };
}
