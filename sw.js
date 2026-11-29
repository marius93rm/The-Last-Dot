'use strict';

const CACHE_NAME = 'the-last-dot-shell-v1';
const SHELL_FILES = [
  './',
  './manifest.webmanifest',
  './favicon.svg',
  './icons/app-icon.svg',
  './icons/icon-192.png',
  './icons/icon-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await cache.addAll(SHELL_FILES);
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names
      .filter(name => name.startsWith('the-last-dot-shell-') && name !== CACHE_NAME)
      .map(name => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin || url.search) return;

  const appRoot = new URL('./', self.registration.scope);
  if (!url.pathname.startsWith(appRoot.pathname)) return;
  const shellPaths = new Set(SHELL_FILES.map(file => new URL(file, appRoot).pathname));
  if (request.mode !== 'navigate' && !shellPaths.has(url.pathname)) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    try {
      const response = await fetch(request);
      if (response.ok && response.type !== 'opaque') {
        await cache.put(request, response.clone());
      }
      return response;
    } catch {
      const cached = await cache.match(request, {ignoreSearch: true});
      if (cached) return cached;
      if (request.mode === 'navigate') {
        return await cache.match(appRoot.href) || Response.error();
      }
      return Response.error();
    }
  })());
});
