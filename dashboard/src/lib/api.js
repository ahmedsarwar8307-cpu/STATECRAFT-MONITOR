// Shared in-memory GET cache for navigation between dashboard sections.
// Parsed JSON is retained so pages can restore visible data synchronously.

const CACHE_TTL_MS = 5 * 60_000;
const responseCache = new Map();
const jsonCache = new Map();
const inFlightRequests = new Map();

function getRequestUrl(input) {
  return typeof input === 'string' ? input : input.url;
}

export function getCachedJson(url) {
  const cached = jsonCache.get(url);
  if (!cached) return null;
  if (cached.expiresAt <= Date.now()) {
    jsonCache.delete(url);
    responseCache.delete(url);
    return null;
  }
  return cached.data;
}

export async function apiFetch(input, init = {}) {
  const method = (init.method || (typeof input !== 'string' && input.method) || 'GET').toUpperCase();
  const url = getRequestUrl(input);

  if (method !== 'GET') {
    const response = await fetch(input, init);
    if (response.ok) {
      responseCache.clear();
      jsonCache.clear();
    }
    return response;
  }

  // Brief generation is an explicit user action; always request a fresh response.
  if (url.includes('/api/briefs/') || init.cache === 'no-store') return fetch(input, init);

  const cached = responseCache.get(url);
  if (cached && cached.expiresAt > Date.now()) return cached.response.clone();
  if (cached) {
    responseCache.delete(url);
    jsonCache.delete(url);
  }

  let request = inFlightRequests.get(url);
  if (!request) {
    request = fetch(input, init)
      .then((response) => {
        if (response.ok) {
          const expiresAt = Date.now() + CACHE_TTL_MS;
          responseCache.set(url, { response: response.clone(), expiresAt });
          response.clone().json()
            .then((data) => jsonCache.set(url, { data, expiresAt }))
            .catch(() => {});
        }
        return response;
      })
      .finally(() => inFlightRequests.delete(url));
    inFlightRequests.set(url, request);
  }

  return (await request).clone();
}

export function clearApiCache() {
  responseCache.clear();
  jsonCache.clear();
}
