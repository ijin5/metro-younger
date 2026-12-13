/* 10분 발표용 판(metro-younger-10min). 정적 페이지(dist_talk10)를 내보낸다.
   배경 지도 타일(/tiles/light_all/...)은 기존 Worker(metro-younger-talk)에 서비스 바인딩으로 넘긴다.
   CARTO 키는 기존 Worker의 비밀값에만 있고 이 Worker에는 없다. */
const TILE = /^\/tiles\/light_all\/(\d{1,2})\/(\d{1,7})\/(\d{1,7})(@2x)?\.png$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!TILE.test(url.pathname)) return env.ASSETS.fetch(request);
    // 다른 사이트가 이 주소로 타일을 끌어 쓰지 못하게, 이 페이지에서 온 요청만 받는다(주소창 직접 열기는 허용)
    const ref = request.headers.get('Referer');
    if (ref && new URL(ref).host !== url.host) return new Response('forbidden', { status: 403 });
    if (!env.TILES) return new Response('no tile service', { status: 503 });
    // Referer 없이 넘긴다(기존 Worker는 자기 주소에서 온 요청만 받는다)
    return env.TILES.fetch(new Request(`https://metro-younger-talk.internal${url.pathname}`, { method: 'GET' }));
  },
};
