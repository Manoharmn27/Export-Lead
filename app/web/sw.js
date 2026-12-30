/* Cache the shell so the app opens with no network.
 * The gate is never cached: a stale verdict is worse than no verdict.
 */
const SHELL = "invictus-shell-v1";
const FILES = [
  "/app",
  "/app/index.html",
  "/app/style.css",
  "/app/app.js",
  "/app/phone.js",
  "/app/sha256.js",
  "/app/tweetnacl.js",
  "/app/icon.svg",
  "/app/manifest.webmanifest"
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(SHELL).then((cache) => cache.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== SHELL).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (url.pathname.startsWith("/app")) {
    event.respondWith(
      caches.match(event.request).then((hit) => hit || fetch(event.request))
    );
  }
});
