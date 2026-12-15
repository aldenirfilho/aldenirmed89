"use strict";
// Códice 360X · cache para leitura offline (páginas e aulas já abertas ficam guardadas).
const CACHE = "codice-360x-v5";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./data/catalogo.json", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon-180.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("codice-360x-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url); const base = new URL("./", self.registration.scope).pathname;
  // Página e catálogo: rede primeiro (pega aulas novas), cache se offline.
  if (req.mode === "navigate" || url.pathname.endsWith("/data/catalogo.json")) {
    e.respondWith(fetch(req).then(r => { const c = r.clone(); caches.open(CACHE).then(k => k.put(req.mode === "navigate" ? "./index.html" : req, c)); return r; })
      .catch(() => caches.match(req.mode === "navigate" ? "./index.html" : req)));
    return;
  }
  // Aulas, páginas (avif), ícones e fontes: cache primeiro.
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
    if (r.ok && (url.pathname.startsWith(base) || url.hostname.endsWith("gstatic.com") || url.hostname.endsWith("googleapis.com") || url.hostname === "cdnjs.cloudflare.com")) { const c = r.clone(); caches.open(CACHE).then(k => k.put(req, c)); }
    return r;
  })));
});
