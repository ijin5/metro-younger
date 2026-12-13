/* 정적 페이지(dist)를 내보내고, 배경 지도 타일만 대신 받아 온다.
   CARTO 배경지도는 이제 키가 있어야 워터마크 없이 나온다. 키는 페이지에 넣지 않고 Worker 비밀값(CARTO_BASEMAP_KEY)으로만 쓴다.
   경로: /tiles/light_all/{z}/{x}/{y}.png 또는 {y}@2x.png */
const TILE = /^\/tiles\/light_all\/(\d{1,2})\/(\d{1,7})\/(\d{1,7})(@2x)?\.png$/;
const MAX_Z = 16;

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const m = url.pathname.match(TILE);
    if (!m) return env.ASSETS.fetch(request);

    const [, z, x, y, r] = m;
    if (+z > MAX_Z || +x >= 2 ** +z || +y >= 2 ** +z) return new Response('bad tile', { status: 400 });
    // 다른 사이트가 이 주소로 타일을 끌어 쓰지 못하게, 이 페이지에서 온 요청만 받는다(주소창 직접 열기는 허용)
    const ref = request.headers.get('Referer');
    if (ref && new URL(ref).host !== url.host) return new Response('forbidden', { status: 403 });
    if (!env.CARTO_BASEMAP_KEY) return new Response('no key', { status: 503 });

    const cache = caches.default;
    const cacheKey = new Request(`${url.origin}/tiles/light_all/${z}/${x}/${y}${r || ''}.png`);
    const hit = await cache.match(cacheKey);
    if (hit) return hit;

    const up = await fetch(`https://basemaps.cartocdn.com/light_all/${z}/${x}/${y}${r || ''}.png?key=${encodeURIComponent(env.CARTO_BASEMAP_KEY)}`,
      { cf: { cacheTtl: 604800, cacheEverything: true } });
    if (!up.ok) return new Response('tile error', { status: up.status });
    const res = new Response(up.body, { headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=604800' } });
    ctx.waitUntil(cache.put(cacheKey, res.clone()));
    return res;
  },
};
