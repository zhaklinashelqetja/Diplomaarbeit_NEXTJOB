import { API_URL } from '$lib/api.js';
import { getLocale } from '$lib/paraglide/runtime.js';

// Lädt die vom Admin geänderten Texte/Bilder der Startseite.
// Wenn der Server nicht antwortet, bleibt content leer und die Seite zeigt die Standardtexte.
export async function load({ fetch }) {
    try {
        const response = await fetch(`${API_URL}/api/content?lang=${getLocale()}`);
        if (!response.ok) return { content: {} };
        return { content: await response.json() };
    } catch {
        return { content: {} };
    }
}
