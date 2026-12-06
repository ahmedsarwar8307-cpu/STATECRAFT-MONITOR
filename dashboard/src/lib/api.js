// Small in-memory GET cache shared by every page in the SPA.
// It avoids repeating API work when users move between sections. Requests
// are deduplicated while in flight, and successful writes invalidate cached
// reads so updated data is not hidden behind an old response.

const CACHE_TTL_MS = 5 * 60_000;
const responseCache = new Map();
const inFlightRequests = new Map();

function getRequestUrl(input) {
  return typeof input === 'string' ? input : input.url;
}

export async function apiFetch(input, init = {}) {
  const method = (init.method || (typeof input !== 'string' && input.method) || 'GET').toUpperCase();
  const url = getRequestUrl(input);

  if (method !== 'GET') {
    const response = await fetch(input, init);
    if (response.ok) {
      responseCache.clear();
    }
    return response;
  }

  // Brief generation is an explicit user action; always ask the API for a
  // fresh deterministic report. The backend separately manages its AI cache.
  const isGeneratedBrief = url.includes('/api/briefs/');
  if (isGeneratedBrief || init.cache === 'no-store') {
    return fetch(input, init);
  }

  const cached = responseCache.get(url);
  if (cached && cached.expiresAt > Date.now()) {
    return cached.response.clone();
  }
  if (cached) responseCache.delete(url);

  let request = inFlightRequests.get(url);
  if (!request) {
    request = fetch(input, init)
      .then((response) => {
        if (response.ok) {
          responseCache.set(url, {
            response: response.clone(),
            expiresAt: Date.now() + CACHE_TTL_MS,
          });
        }
        return response;
      })
      .finally(() => {
        inFlightRequests.delete(url);
      });
    inFlightRequests.set(url, request);
  }

  const response = await request;
  return response.clone();
}

export function clearApiCache() {
  responseCache.clear();
}
