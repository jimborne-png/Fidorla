'use strict';
// Release 2.3.370: P39 project task lifecycle, work isolation and recoverable checkpoints.
// Release 2.3.369: P38 verified local memory, proposal consent and contextual readback.
// Release 2.3.368: P37 scoped execution receipts, diagnostics and local-only tool output.
// Release 2.3.367: P36 semantic profile organization, grounded routing and context diagnostics.
// Release 2.3.366: P35 active identity, verified recall and safe shell updates.
// Release 2.3.365: P34 verified media versions, grounded follow-ups and scoped personal context.
// Release 2.3.364: P33 request identity, dialogue and work boundaries, grounded capability replies.
// Release 2.3.363: P31 versioned project identity, P32 responsive appearance and accessible approvals.
// Release 2.3.362: P30 turn routing, local consistency checks and measured revision recovery.
// Release 2.3.361: P29 project context, studio continuity and review recovery.
// Release 2.3.354: Separate local preference checks from historical analysis.
// Release 2.3.353: Bind song revisions to their work and conversation.
// Release 2.3.352: Preserve task checkpoints across interrupted model calls.
// Release 2.3.351: Persist refinement drafts pending user confirmation.
// Release 2.3.335: Remove deleted background dependency. Previous release 2.3.334: Direct HTML project creation routing. Previous release 2.3.333: Time-bounded model rotation. Previous release 2.3.332: Expanded free-model router and refusal failover. Previous release 2.3.331: Budget fallback consent correction. Previous release 2.3.330: Recursive GitHub inventory; previous release: Evidence Journal V1 failure-stop correction; Atomic shell installation cleanup; preserve the active offline cache when an update fails.

const CACHE = 'fidorla-v2.3.382';
const APP_VERSION = CACHE.match(/^fidorla-v(.+)$/)?.[1] || 'unbekannt';

async function versionedHtml(response) {
    const html = await response.text();
    // A deployment may briefly expose files from two different releases.
    const declared = html.match(/<title>Fidorla (\d+\.\d+\.\d+)\s/i)?.[1];
    if (declared !== APP_VERSION) throw Error('HTML und Service Worker haben unterschiedliche Versionen.');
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
const LANGUAGE_WORKER = new URL('fidorla-language-worker-267.js', self.registration.scope).href;
const LANGUAGE_CACHE = 'fidorla-language-runtime-267';
const LANGUAGE_CDN = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/';

self.addEventListener('install', event => event.waitUntil((async () => {
    try {
        const r = await fetch(SHELL, {cache: 'reload'});
        if (!r.ok || !(r.headers.get('content-type') || '').includes('text/html'))
            throw Error('HTML nicht verfügbar');

        const cache = await caches.open(CACHE);
        const versionedShell = await versionedHtml(r);
        await cache.put(SHELL, versionedShell.clone());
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
                await cache.put(SHELL, versioned.clone());
                return versioned;
            }

            return response;
        } catch (e) {
            const previous = await cache.match(SHELL);
            if (previous) return previous;
            throw e;
        }
    })());
});
