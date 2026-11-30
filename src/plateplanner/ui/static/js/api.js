/**
 * Send a request to the Flask API and return its parsed JSON response.
 * Throws an Error with the server's message (or the fallback) when the
 * response status is not OK.
 */
async function apiRequest(url, options = {}, fallbackMessage = "Request failed.") {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || fallbackMessage);
    }

    return data;
}