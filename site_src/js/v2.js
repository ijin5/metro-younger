/* index_v2.html 전용: 도쿄 · 서울 · 런던 세 유형 도식(원의 색과 숫자는 data/rq2_bands.js에서 가져온다). */
(function () {
  const DIV = ['#2166ac', '#4393c3', '#92c5de', '#f7f7f7', '#f4a582', '#d6604d', '#b2182b'];
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  function divColor(t) {
    t = Math.max(-1, Math.min(1, t));
    const x = ((t + 1) / 2) * (DIV.length - 1), i = Math.min(DIV.length - 2, Math.floor(x)), u = x - i;
    const a = hex(DIV[i]), b = hex(DIV[i + 1]);
    return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * u)).join(',')})`;
  }
  const sg = (v, d = 0) => (Math.abs(v) < 0.5 && d === 0 ? '0' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const man = (n) => (Math.abs(n) / 1e4).toFixed(1) + '만 명';

  // 30대가 간 곳을 나타내는 화살표(도식). 끝점은 띠 안의 위치: 도쿄 15~30km, 서울 30~60km, 런던 60km 밖
  const CITY = [
    { id: '도쿄', cls: 'tk', type: '도쿄형', head: '30대가 도심 가까이 머문다', arrow: { d: 'M226 240 Q242 254 254 264', w: 4, col: '#9AA5B8', tx: 226, ty: 304, lab: '30대는 거의 머묾' },
      home: '집이 늘어난 곳: 15~30 · 30~60km (주거 연면적 +4.7 · +4.4%, 2018→2023)',
      flow: (f) => `20대 100명이 들어올 때 30대는 ${f.exch}명꼴로 나감` },
    { id: '서울', cls: 'se', type: '서울형', head: '나간 30대를 30~60km가 받는다', arrow: { d: 'M228 238 Q272 256 298 300', w: 9, col: '#d6604d', tx: 232, ty: 332, lab: '30대는 30~60km로' },
      home: '집이 늘어난 곳: 30~60km (주택 수 +16.9%, 2015→2025)',
      flow: (f) => `나간 30대 ${man(f.net30)} 중 ${f.absorb}%를 15~60km가 받음` },
    { id: '런던', cls: 'ld', type: '런던형', head: '30대가 권역 밖으로 나간다', arrow: { d: 'M228 238 Q294 268 348 344', w: 9, col: '#d6604d', tx: 224, ty: 392, lab: '30대는 60km 밖으로' },
      home: '집이 늘어난 곳: 거의 없음 (침실 수 +0.4%, 2012→2022)',
      flow: (f) => `나간 30대 ${man(f.net30)} 중 15~60km가 받은 것은 ${f.absorb}%` },
  ];

  function panel(c) {
    const B = window.BANDS[c.id], v = B.coh['30대→40대'], y20 = B.coh['10대→20대']['0~15km'], A = B.age['0~15km'];
    const fill = (k) => divColor(-v[k] / 30);
    const a = c.arrow;
    const svg = `<svg viewBox="0 0 400 400" role="img" aria-label="${c.id}: 20대는 도심으로, ${a.lab}">
      <defs>
        <marker id="h-${c.cls}-b" viewBox="0 0 10 10" refX="7" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#2166ac"/></marker>
        <marker id="h-${c.cls}-r" viewBox="0 0 10 10" refX="7" refY="5" markerUnits="userSpaceOnUse" markerWidth="${a.w > 5 ? 22 : 14}" markerHeight="${a.w > 5 ? 22 : 14}" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="${a.col}"/></marker>
      </defs>
      <circle cx="200" cy="210" r="160" fill="${fill('30~60km')}" stroke="#15213B" stroke-opacity=".55" stroke-width="1.5"/>
      <circle cx="200" cy="210" r="80" fill="${fill('15~30km')}" stroke="#15213B" stroke-opacity=".55" stroke-width="1.5"/>
      <circle cx="200" cy="210" r="40" fill="${fill('0~15km')}" stroke="#15213B" stroke-opacity=".55" stroke-width="1.5"/>
      <text x="200" y="206" text-anchor="middle" font-size="15" font-weight="700" fill="#15213B" stroke="#fff" stroke-width="3.5" paint-order="stroke">도심</text>
      <text x="200" y="226" text-anchor="middle" font-size="14" font-weight="700" fill="#15213B" stroke="#fff" stroke-width="3.5" paint-order="stroke">${sg(v['0~15km'])}%</text>
      <text x="200" y="158" text-anchor="middle" font-size="13" fill="#15213B" stroke="#fff" stroke-width="3.5" paint-order="stroke">15~30km ${sg(v['15~30km'])}%</text>
      <text x="200" y="76" text-anchor="middle" font-size="13" fill="#15213B" stroke="#fff" stroke-width="3.5" paint-order="stroke">30~60km ${sg(v['30~60km'])}%</text>
      <text x="392" y="22" text-anchor="end" font-size="13" fill="#6B7486">60km 밖</text>
      <path d="M34 42 Q92 112 166 184" fill="none" stroke="#2166ac" stroke-width="5" marker-end="url(#h-${c.cls}-b)"/>
      <text x="8" y="30" font-size="15" font-weight="800" fill="#2166ac">20대 ${sg(y20)}%</text>
      <path d="${a.d}" fill="none" stroke="${a.col}" stroke-width="${a.w}" stroke-linecap="round" marker-end="url(#h-${c.cls}-r)"/>
      <text x="${a.tx}" y="${a.ty}" font-size="15" font-weight="800" fill="${a.col === '#9AA5B8' ? '#5B6576' : '#B03A26'}" stroke="#fff" stroke-width="4" paint-order="stroke">${a.lab}</text>
    </svg>`;
    return `<div class="tp t-${c.cls}">
      <p class="k ${c.cls}">${c.type} · ${c.id} (${B.t0}→${B.t1})</p>
      <h3>${c.head}</h3>${svg}
      <ul>
        <li><b>30대</b> 도심 ${sg(v['0~15km'])}% · 15~30km ${sg(v['15~30km'])}% · 30~60km ${sg(v['30~60km'])}% · 60km 안 ${sg(v['60km 이내'], 1)}%</li>
        <li>${c.flow(B.flow)}</li>
        <li>${c.home}</li>
        <li>도심 평균연령 − 나라: ${sg(A.d0, 2)} → ${sg(A.d1, 2)}세</li>
      </ul></div>`;
  }
  const el = document.getElementById('typefig');
  if (el && window.BANDS) el.innerHTML = CITY.map(panel).join('');
})();
