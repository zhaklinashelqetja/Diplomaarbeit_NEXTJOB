import { browser } from '$app/environment';
import * as m from '$lib/paraglide/messages.js';
import { API_URL, localizedUrl } from '$lib/api.js';
 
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
        return { ...empty, error: m.verify_login_required() };
    }
 
    const headers = {
        Authorization: `Bearer ${token}`
    };
 
    try {
        // Aktuellen Benutzer laden
        const userResponse = await fetch(`${API_URL}/api/auth/me`, { headers });
 
        if (!userResponse.ok) {
            return { ...empty, error: m.session_expired() };
        }
 
        const userData = await userResponse.json();
        const user = userData.user ?? userData;
 
        if (user.account_type !== 'jobgeber') {
            return { ...empty, user, error: m.employer_only() };
        }
 
        // Ein fehlender Endpunkt soll nicht die ganze Seite kaputt machen
        const safe = (url, opts) =>
            fetch(url, opts).catch(() => new Response('[]', { status: 500 }));
 
        // Eigene Aufträge, Beiträge und die Listen für das Formular laden
        const [jobsResponse, postsResponse, categoriesResponse, neighborhoodsResponse] =
            await Promise.all([
                safe(localizedUrl(`${API_URL}/api/problems/mine`), { headers }),
                safe(`${API_URL}/api/posts/mine`, { headers }),
                safe(localizedUrl(`${API_URL}/api/categories`)),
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
 
        return { ...empty, error: m.common_server_error() };
    }
}
 