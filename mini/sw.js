/* 우리회사현황판 미니 — 정적 데모(PWA) 서비스 워커
   - 네트워크 우선: 온라인이면 항상 새 파일을 받아 캐시를 갱신한다.
   - 오프라인일 때만 캐시(마지막으로 받은 화면)로 연다.
   - 이 폴더(scope) 안의 같은 오리진만 다룬다. 다른 요청·POST(api/ocr 등)는 건드리지 않는다. */
var CACHE = 'board-mini-demo-v2';
var CORE = ['./', './index.html', './supabase_sync.js', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE)
      .then(function (c) { return c.addAll(CORE).catch(function () {}); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (keys) {
        return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;
  var scope = '';
  try { scope = (self.registration && self.registration.scope) || ''; } catch (err) { scope = ''; }
  if (scope && url.href.indexOf(scope) !== 0) return;
  e.respondWith(
    fetch(req)
      .then(function (res) {
        try {
          if (res && res.ok) {
            var copy = res.clone();
            caches.open(CACHE).then(function (c) { c.put(req, copy); }).catch(function () {});
          }
        } catch (err) {}
        return res;
      })
      .catch(function () {
        return caches.match(req, { ignoreSearch: true }).then(function (hit) {
          if (hit) return hit;
          if (req.mode === 'navigate') return caches.match('./index.html');
          return Response.error();
        });
      })
  );
});
