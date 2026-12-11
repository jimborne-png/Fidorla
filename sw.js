'use strict';
// Release 2.3.344: Grounded local source reference fix.
// Release 2.3.343: Reassess historical capability assumptions. Previous release 2.3.342: Persistent Forge code segments. Previous release 2.3.341: Remove hard Forge source size rejection. Previous release 2.3.340: Atomic media persistence and project ownership checks. Previous release 2.3.339: HTML studio capacity and verified persistence. Previous release 2.3.338: Resilient navigation cache writes and server-error fallback. Previous release 2.3.337: HTML asset discovery and paged reading. Previous release 2.3.336: Local source discovery correction. Previous release 2.3.335: Explicit tool development routing and read-only review safeguards. Previous release 2.3.333: Time-bounded model rotation. Previous release 2.3.332: Expanded free-model router and refusal failover. Previous release 2.3.331: Budget fallback consent correction. Previous release 2.3.330: Recursive GitHub inventory; previous release: Evidence Journal V1 failure-stop correction; Atomic shell installation cleanup; preserve the active offline cache when an update fails.

const CACHE = 'fidorla-v2.3.344';
const APP_VERSION = CACHE.match(/^fidorla-v(.+)$/)?.[1] || 'unbekannt';

async function versionedHtml(response) {
    const html = await response.text();
    const headers = new Headers(response.headers);
    headers.delete('content-length');
    headers.delete('content-encoding');
    headers.set('x-fidorla-version', APP_VERSION);
    return new Response(html.replaceAll('__FIDORLA_VERSION__', APP_VERSION), {
        status: response.status,
        statusText: response.statusText,
        headers
    });
}
const SHELL = new URL('index.html', self.registration.scope).href;
const ROOT = new URL('./', self.registration.scope).href;
const BACKGROUND = new URL('fidorla-background.webp', self.registration.scope).href;
const LANGUAGE_WORKER = new URL('fidorla-language-worker-267.js', self.registration.scope).href;
const LANGUAGE_CACHE = 'fidorla-language-runtime-267';
const LANGUAGE_CDN = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/';

self.addEventListener('install', event => event.waitUntil((async () => {
    try {
        const r = await fetch(SHELL, {cache: 'reload'});
        if (!r.ok || !(r.headers.get('content-type') || '').includes('text/html'))
            throw Error('HTML nicht verfügbar');

        const image = await fetch(BACKGROUND, {cache: 'reload'});
        if (!image.ok || !(image.headers.get('content-type') || '').includes('image/webp'))
            throw Error('Hintergrundbild nicht verfügbar');

        const cache = await caches.open(CACHE);
        const versionedShell = await versionedHtml(r);
        await cache.put(SHELL, versionedShell.clone());
        await cache.put(BACKGROUND, image);
        await self.skipWaiting();
    } catch (error) {
        // Never leave a partial candidate shell behind; the currently active
        // worker and its cache remain untouched when installation fails.
        await caches.delete(CACHE).catch(() => {});
        throw error;
    }
})()));

self.addEventListener('activate', event => event.waitUntil((async () => {
    for (const name of await caches.keys())
        if (/^fidorla-v\d+(?:\.\d+)*$/i.test(name) && name !== CACHE)
            await caches.delete(name);

    await self.clients.claim();
})()));

self.addEventListener('fetch', event => {
    const req = event.request;
    const u = new URL(req.url);
    const languageWorker = u.origin + u.pathname === LANGUAGE_WORKER && (!u.search || u.search === '?v=269');

    if (req.method === 'GET' && (languageWorker || ((u.href.startsWith(LANGUAGE_CDN) || /^https:\/\/cdn\.jsdelivr\.net\/npm\/onnxruntime-web@[0-9][0-9A-Za-z.+-]*\/dist\/ort-wasm-simd-threaded\.(?:mjs|wasm)$/.test(u.href)) && /\.(?:js|mjs|wasm)$/.test(u.pathname) && !u.search))) {
        event.respondWith((async () => {
            const cache = await caches.open(LANGUAGE_CACHE);
            const previous = await cache.match(req);
            if (languageWorker) {
                try {
                    const fresh = await fetch(req, {cache: 'reload'});
                    if (fresh.ok && fresh.type !== 'opaque') { await cache.put(req, fresh.clone()).catch(()=>{}); return fresh; }
                    if (previous) return previous;
                    return fresh;
                } catch (e) { if (previous) return previous; throw e; }
            }
            if (previous) return previous;
            const response = await fetch(req);
            if (response.ok && response.type !== 'opaque') await cache.put(req, response.clone()).catch(()=>{});
            return response;
        })());
        return;
    }

    if (req.method === 'GET' && u.href === BACKGROUND) {
        event.respondWith((async () => {
            const cache = await caches.open(CACHE);
            const previous = await cache.match(BACKGROUND);
            if (previous) return previous;
            const response = await fetch(req);
            if (response.ok && (response.headers.get('content-type') || '').includes('image/webp'))
                await cache.put(BACKGROUND, response.clone());
            return response;
        })());
        return;
    }

    if (req.method !== 'GET' ||
        u.origin !== self.location.origin ||
        req.mode !== 'navigate' ||
        ![ROOT, SHELL].includes(u.origin + u.pathname))
        return;

    event.respondWith((async () => {
        const cache = await caches.open(CACHE);
        try {
            const response = await fetch(req, {cache: 'no-store'});

            if (response.ok &&
                (response.headers.get('content-type') || '').includes('text/html')) {
                const versioned = await versionedHtml(response);
                // A quota or cache write failure must not discard a valid network response.
                await cache.put(SHELL, versioned.clone()).catch(error => console.warn('Fidorla shell cache write failed', error));
                return versioned;
            }

            // Prefer the last valid shell during transient server failures.
            if (response.status >= 500) {
                const previous = await cache.match(SHELL);
                if (previous) return previous;
            }
            return response;
        } catch (e) {
            const previous = await cache.match(SHELL);
            if (previous) return previous;
            throw e;
        }
    })());
});
