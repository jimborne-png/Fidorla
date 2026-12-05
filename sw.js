'use strict';

const CACHE = 'fidorla-v2.3.103';
const SHELL = new URL('index.html', self.registration.scope).href;
const ROOT = new URL('./', self.registration.scope).href;

self.addEventListener('install', event => event.waitUntil((async () => {
    const r = await fetch(SHELL, {cache: 'reload'});
    if (!r.ok || !(r.headers.get('content-type') || '').includes('text/html'))
        throw Error('HTML nicht verfügbar');

    await (await caches.open(CACHE)).put(SHELL, r);
    await self.skipWaiting();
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
                (response.headers.get('content-type') || '').includes('text/html'))
                await cache.put(SHELL, response.clone());

            return response;
        } catch (e) {
            const previous = await cache.match(SHELL);
            if (previous) return previous;
            throw e;
        }
    })());
});
