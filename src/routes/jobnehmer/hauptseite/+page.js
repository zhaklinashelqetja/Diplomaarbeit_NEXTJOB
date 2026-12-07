
import { browser } from '$app/environment';
import { API_URL, localizedUrl } from '$lib/api.js';

export const ssr = false;

const emptyData = {
    user: null,
    jobs: [],
    savedJobs: [],
    pageSize: 6,
    error: null
};

export async function load({ fetch }) {
    if (!browser) {
        return emptyData;
    }

    const token =
        localStorage.getItem('token') ||
        localStorage.getItem('access_token') ||
        localStorage.getItem('accessToken');

    if (!token) {
        return {
            ...emptyData,
            error: 'Bitte zuerst einloggen.'
        };
    }

    const headers = {
        Authorization: `Bearer ${token}`,
        Accept: 'application/json'
    };

    try {
        // Aktuellen Benutzer laden
        const userResponse = await fetch(
            localizedUrl(`${API_URL}/api/auth/me`),
            {
                headers,
                credentials: 'include'
            }
        );

        if (userResponse.status === 401) {
            return {
                ...emptyData,
                error: 'Die Anmeldung ist nicht mehr gültig. Bitte erneut einloggen.'
            };
        }

        if (!userResponse.ok) {
            throw new Error(
                `Benutzerdaten konnten nicht geladen werden: ${userResponse.status}`
            );
        }

        const userData = await userResponse.json();
        const user = userData.user ?? userData;

        // Personalisierte Aufträge laden
        const feedResponse = await fetch(
            localizedUrl(`${API_URL}/api/workers/me/feed`),
            {
                headers,
                credentials: 'include'
            }
        );

        if (feedResponse.status === 401) {
            return {
                ...emptyData,
                user,
                error: 'Die Anmeldung ist nicht mehr gültig. Bitte erneut einloggen.'
            };
        }

        if (feedResponse.status === 403) {
            return {
                ...emptyData,
                user,
                error: 'Du benötigst ein Jobnehmer-Profil, um die Aufträge zu sehen.'
            };
        }

        if (!feedResponse.ok) {
            throw new Error(
                `Aufträge konnten nicht geladen werden: ${feedResponse.status}`
            );
        }

        const feedData = await feedResponse.json();

        function extractJobs(result) {
            if (Array.isArray(result)) {
                return result;
            }

            const jobs =
                result?.jobs ??
                result?.items ??
                result?.problems ??
                result?.feed ??
                [];

            return Array.isArray(jobs) ? jobs : [];
        }

        let jobs = extractJobs(feedData);

        // Fallback: Allgemeine Aufträge laden,
        // wenn der personalisierte Feed leer ist
        if (jobs.length === 0) {
            const fallbackResponse = await fetch(
                localizedUrl(`${API_URL}/api/problems`),
                {
                    headers,
                    credentials: 'include'
                }
            );

            if (fallbackResponse.status === 401) {
                return {
                    ...emptyData,
                    user,
                    error: 'Die Anmeldung ist nicht mehr gültig. Bitte erneut einloggen.'
                };
            }

            if (!fallbackResponse.ok) {
                throw new Error(
                    `Allgemeine Aufträge konnten nicht geladen werden: ${fallbackResponse.status}`
                );
            }

            const fallbackData = await fallbackResponse.json();
            jobs = extractJobs(fallbackData);
        }

        return {
            user,
            jobs,
            savedJobs: [],
            pageSize: 6,
            error: null
        };

    } catch (error) {
        console.error('Jobnehmer-Hauptseite:', error);

        return {
            ...emptyData,
            error: 'Die Aufträge konnten nicht geladen werden. Bitte versuche es erneut.'
        };
    }
}
