'use strict';

// Ask for the current homepage on repeat visits, even when the browser's
// HTTP cache would still consider its copy fresh. Keep GitHub's validators.
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || request.mode !== 'navigate') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname !== '/' && url.pathname !== '/index.html') return;
  if (request.cache !== 'default') return;

  // If the network is unavailable, allow the browser's usual fallback.
  event.respondWith(fetch(request, {cache: 'no-cache'}).catch(() => fetch(request)));
});
