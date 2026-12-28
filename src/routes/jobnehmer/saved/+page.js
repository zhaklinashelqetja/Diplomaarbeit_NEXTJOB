
import { API_URL, localizedUrl } from '$lib/api.js';
import * as m from '$lib/paraglide/messages.js';

export async function load({ fetch }) {
    const token = localStorage.getItem('token');

    if (!token) {
        return {
            user: null,
            savedJobs: [],
            error: m.saved_login_required()
        };
    }

    const headers = {
        Authorization: `Bearer ${token}`
    };

    try {
        // Benutzerprofil laden
        const userResponse = await fetch(localizedUrl(`${API_URL}/api/auth/me`), {
            headers
        });

        if (!userResponse.ok) {
            return {
                user: null,
                savedJobs: [],
                error:
                    userResponse.status === 401
                        ? m.session_expired()
                        : m.profile_load_failed()
            };
        }

        const userData = await userResponse.json();
        const user = userData.user ?? userData;

        // Gespeicherte Jobs laden
        const savedResponse = await fetch(
            localizedUrl(`${API_URL}/api/workers/me/saved-problems`),
            { headers }
        );

        if (!savedResponse.ok) {
            console.error(
                'Fehler beim Laden gespeicherter Jobs:',
                savedResponse.status,
                savedResponse.statusText
            );

            return {
                user,
                savedJobs: [],
                error:
                    savedResponse.status === 401
                        ? m.session_expired()
                        : m.saved_load_failed()
            };
        }

        const responseData = await savedResponse.json();

        // Verschiedene mögliche Antwortformate unterstützen
        const result = Array.isArray(responseData)
            ? responseData
            : responseData.savedJobs ??
              responseData.saved_jobs ??
              responseData.jobs ??
              responseData.items ??
              responseData.problems ??
              [];

        const savedJobs = Array.isArray(result) ? result : [];

        return {
            user,
            savedJobs,
            error: null
        };
    } catch (error) {
        console.error(
            'Fehler beim Laden der gespeicherten Jobs:',
            error
        );

        return {
            user: null,
            savedJobs: [],
            error: m.common_server_error()
        };
    }
}
