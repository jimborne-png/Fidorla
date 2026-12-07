'use strict';

const CACHE = 'fidorla-v2.3.267';
const SHELL = new URL('index.html', self.registration.scope).href;
const ROOT = new URL('./', self.registration.scope).href;
const BACKGROUND = new URL('fidorla-background.webp', self.registration.scope).href;
const LANGUAGE_WORKER = new URL('fidorla-language-worker-267.js', self.registration.scope).href;
const LANGUAGE_CACHE = 'fidorla-language-runtime-267';
const LANGUAGE_CDN = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/';

self.addEventListener('install', event => event.waitUntil((async () => {
    const r = await fetch(SHELL, {cache: 'reload'});
    if (!r.ok || !(r.headers.get('content-type') || '').includes('text/html'))
        throw Error('HTML nicht verfügbar');

    const image = await fetch(BACKGROUND, {cache: 'reload'});
    if (!image.ok || !(image.headers.get('content-type') || '').includes('image/webp'))
        throw Error('Hintergrundbild nicht verfügbar');
    const cache = await caches.open(CACHE);
    await cache.put(SHELL, r);
    await cache.put(BACKGROUND, image);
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

    if (req.method === 'GET' && (u.href === LANGUAGE_WORKER || (u.href.startsWith(LANGUAGE_CDN) && /\.(?:js|mjs|wasm)$/.test(u.pathname) && !u.search))) {
        event.respondWith((async () => {
            const cache = await caches.open(LANGUAGE_CACHE);
            const previous = await cache.match(req);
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
