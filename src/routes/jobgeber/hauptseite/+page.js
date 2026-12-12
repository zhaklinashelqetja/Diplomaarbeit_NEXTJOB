import { browser } from '$app/environment';
import { API_URL } from '$lib/api.js';
 
const empty = {
    user: null,
    jobs: [],
    posts: [],
    categories: [],
    neighborhoods: [],
    error: null
};
 
// Liest eine Liste aus der Antwort, egal ob direkt ein Array oder { items: [...] }
async function readList(response) {
    if (!response.ok) return [];
    const data = await response.json();
    if (Array.isArray(data)) return data;
    return data.items ?? data.problems ?? data.posts ?? [];
}
 
export async function load({ fetch }) {
    if (!browser) return empty;
 
    const token = localStorage.getItem('token');
 
    if (!token) {
        return { ...empty, error: 'Bitte zuerst einloggen.' };
    }
 
    const headers = {
        Authorization: `Bearer ${token}`
    };
 
    try {
        // Aktuellen Benutzer laden
        const userResponse = await fetch(`${API_URL}/api/auth/me`, { headers });
 
        if (!userResponse.ok) {
            return { ...empty, error: 'Die Anmeldung ist nicht mehr gültig. Bitte erneut einloggen.' };
        }
 
        const userData = await userResponse.json();
        const user = userData.user ?? userData;
 
        if (user.account_type !== 'jobgeber') {
            return { ...empty, user, error: 'Diese Seite ist nur für Jobgeber.' };
        }
 
        // Ein fehlender Endpunkt soll nicht die ganze Seite kaputt machen
        const safe = (url, opts) =>
            fetch(url, opts).catch(() => new Response('[]', { status: 500 }));
 
        // Eigene Aufträge, Beiträge und die Listen für das Formular laden
        const [jobsResponse, postsResponse, categoriesResponse, neighborhoodsResponse] =
            await Promise.all([
                safe(`${API_URL}/api/problems/mine`, { headers }),
                safe(`${API_URL}/api/posts/mine`, { headers }),
                safe(`${API_URL}/api/categories`),
                safe(`${API_URL}/api/neighborhoods`)
            ]);
 
        return {
            user,
            jobs: await readList(jobsResponse),
            posts: await readList(postsResponse),
            categories: await readList(categoriesResponse),
            neighborhoods: await readList(neighborhoodsResponse),
            error: null
        };
    } catch (error) {
        console.error('Jobgeber-Hauptseite:', error);
 
        return { ...empty, error: 'Die Verbindung zum Server konnte nicht hergestellt werden.' };
    }
}
 