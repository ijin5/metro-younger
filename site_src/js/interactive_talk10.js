/* index_v3.html용 사본(세 도시 지도를 발표 단계로 움직임). 원본: js/interactive.js */
/* 스크롤 발표 페이지의 지도와 그래프.
   데이터는 data/*.js (window.RQ1W, RQ2T, BANDS, UNITS, WORLD50). 화면 가까이 오면 그린다. */
(function () {
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const $ = (s, r = document) => r.querySelector(s);
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  // 파랑 = 젊은 쪽(나라보다 젊음, 그 세대가 들어옴), 빨강 = 늙은 쪽. 가운데(흰색)는 0
  const DIV = ['#2166ac', '#4393c3', '#92c5de', '#f7f7f7', '#f4a582', '#d6604d', '#b2182b'];
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  function divColor(t) {
    if (t == null || isNaN(t)) return '#D9DEE6';
    t = Math.max(-1, Math.min(1, t));
    const x = ((t + 1) / 2) * (DIV.length - 1), i = Math.min(DIV.length - 2, Math.floor(x)), u = x - i;
    const a = hex(DIV[i]), b = hex(DIV[i + 1]);
    return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * u)).join(',')})`;
  }
  const sg = (v, d = 1) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";

  function seg(el, items, cur, onPick) {
    el.innerHTML = items.map(([v, lab, cls]) => `<button data-v="${esc(v)}" class="${cls || ''}" aria-pressed="${v === cur}">${lab}</button>`).join('');
    el.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      el.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b));
      onPick(b.dataset.v);
    }));
  }
  // 숫자 범례: 왼쪽 −dom, 오른쪽 +dom. upIsYoung이면 큰 값이 파랑
  function numLegend(dom, upIsYoung, ends, unit) {
    const stops = upIsYoung ? DIV.slice().reverse() : DIV;
    const tk = [-dom, -dom / 2, 0, dom / 2, dom];
    const lab = (v, i) => (v === 0 ? '0' : (i === 0 ? '≤' : i === 4 ? '≥' : '') + sg(v, Number.isInteger(dom / 2) ? 0 : 1) + unit);
    return `<div class="bar" style="background:linear-gradient(90deg,${stops.join(',')})"></div>
      <div class="ticks">${tk.map((v, i) => `<span>${lab(v, i)}</span>`).join('')}</div>
      <div class="ends"><span>← ${ends[0]}</span><span>${ends[1]} →</span></div>`;
  }
  function tiles(map, el) {
    // 배포본은 Worker가 키를 붙여 CARTO 타일을 대신 받아 온다(src/worker.js). 파일을 직접 열면 키 없는 CARTO 주소(워터마크)로 남는다.
    const TILE_URL = /^https?:$/.test(location.protocol) ? '/tiles/light_all/{z}/{x}/{y}{r}.png' : 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png';
    const t = L.tileLayer(TILE_URL, {
      subdomains: 'abcd', maxZoom: 19, attribution: '© OpenStreetMap contributors © CARTO',
    }).addTo(map);
    const note = document.createElement('div');
    note.className = 'offline-note'; note.textContent = '배경 지도를 불러오지 못했다(인터넷 연결 필요). 자료 층은 그대로다.';
    el.appendChild(note);
    let warned = false;
    t.on('tileerror', () => { if (!warned) { warned = true; note.style.display = 'block'; } });
  }
  function circlePts(lat, lon, rkm, n = 160) {
    const R = 6371, d = rkm / R, la = (lat * Math.PI) / 180, lo = (lon * Math.PI) / 180, out = [];
    for (let i = 0; i <= n; i++) {
      const b = (2 * Math.PI * i) / n;
      const la2 = Math.asin(Math.sin(la) * Math.cos(d) + Math.cos(la) * Math.sin(d) * Math.cos(b));
      const lo2 = lo + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(la), Math.cos(d) - Math.sin(la) * Math.sin(la2));
      out.push([(la2 * 180) / Math.PI, (lo2 * 180) / Math.PI]);
    }
    return out;
  }
  const at = (lat, lon, rkm, deg) => circlePts(lat, lon, rkm, 360)[Math.round(((deg % 360) + 360) % 360)];
  function newMap(el, opts) {
    const m = L.map(el, Object.assign({ zoomSnap: 0.25, zoomDelta: 0.5, keyboard: false, worldCopyJump: false, scrollWheelZoom: false }, opts || {}));
    m.attributionControl.setPrefix(false);
    // 페이지를 스크롤할 때 지도가 휠을 가로채지 않도록, 지도를 누른 뒤에만 휠 확대
    m.on('click', () => m.scrollWheelZoom.enable());
    m.on('mouseout', () => m.scrollWheelZoom.disable());
    return m;
  }
  const echartsInit = (el) => echarts.init(el, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
  const axisStyle = (fs) => ({ axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v, 0) }, splitLine: { lineStyle: { color: '#EEF1F5' } }, axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });

  /* ---------------- 질문 1: 세계 지도 ---------------- */
  function initWorld() {
    const D = window.RQ1W, el = $('#r1map');
    const map = newMap(el, { minZoom: 1, maxZoom: 9 });
    map.fitBounds([[-42, -125], [62, 150]]);
    map.attributionControl.addAttribution('경계: Natural Earth (world-atlas) · 값: 각국 통계청 기초 단위 연령별 인구');
    const world = topojson.feature(window.WORLD50, window.WORLD50.objects.countries);
    L.geoJSON(world, { style: { fillColor: '#E6EBF2', fillOpacity: 1, color: '#FFFFFF', weight: 0.8 }, interactive: false }).addTo(map);
    const TYPES = [['젊음 강화', '#2166ac'], ['젊음 약화', '#92c5de'], ['유지', '#BFC6D1'], ['늙음 약화', '#f4a582'], ['늙음 강화', '#b2182b']];
    const MET = { o1: { dom: 10, kind: 'num' }, od: { dom: 6, kind: 'num' }, type: { kind: 'cat' } };
    let met = 'od';
    const fill = (u) => (MET[met].kind === 'cat' ? (TYPES.find((t) => t[0] === u.type) || [0, '#ccc'])[1] : divColor(u[met] / MET[met].dom));
    const info = $('#r1info');
    function showUnit(u) {
      info.innerHTML = `<h4>${esc(u.name)} <span class="m">${esc([u.en, u.country].filter(Boolean).join(' · '))}</span></h4>
        <div class="m">${esc(u.unit_kind)} · ${esc(u.period)}</div>
        <div>노년부양비 도시 ${u.cityOADR[0]} → ${u.cityOADR[1]}, 나라 ${u.natOADR[0]} → ${u.natOADR[1]}</div>
        <div>격차 ${sg(u.o0, 2)} → <b>${sg(u.o1, 2)}%p</b> (10년 변화 <b>${sg(u.od, 2)}%p</b>)</div>
        <div>판정 <b>${u.judge}</b> · 출발×변화 <b>${u.type}</b></div>
        <div class="m">유소년부양비 격차 끝 해 ${sg(u.y1, 2)}%p, 변화 ${sg(u.yd, 2)}%p</div>`;
    }
    function showAux(a) {
      info.innerHTML = `<h4>${esc(a.name)} <span class="m">${esc(a.en)} · ${esc(a.country)}</span></h4>
        <div class="m">OECD 값 없음 → 평균연령 차(도시 − 나라)로 보충</div>
        ${a.a1 != null ? `<div>${esc(a.period || '')}: 끝 해 ${sg(a.a1, 2)}세${a.ad != null ? `, 변화 ${sg(a.ad, 2)}세 → <b>${esc(a.judge || '')}</b> (±0.3세)` : ''}</div>` : '<div>보충 값도 없음</div>'}
        <div class="m">${esc(a.srcnote || '')}</div>`;
    }
    const marks = D.units.map((u) => {
      const m = L.circleMarker([u.lat, u.lon], { radius: 7, weight: 1.2, color: '#1D2840', fillOpacity: 0.95, fillColor: fill(u), className: 'jd-' + ({ 젊어짐: 'y', 유지: 'm', 늙어짐: 'o' }[u.judge] || 'm') });
      m.bindTooltip(esc(u.name), { direction: 'top', className: 'tt', offset: [0, -5] });
      m.on('mouseover', () => { showUnit(u); m.setStyle({ weight: 3 }); m.bringToFront(); });
      m.on('mouseout', () => m.setStyle({ weight: 1.2 }));
      m.on('click', () => showUnit(u));
      m.addTo(map); m._u = u; return m;
    });
    D.aux.forEach((a) => {
      const m = L.circleMarker([a.lat, a.lon], { radius: 6, weight: 2.2, color: '#7C8798', fill: true, fillColor: '#FFFFFF', fillOpacity: 0.6 });
      m.bindTooltip(`${esc(a.name)} (보충)`, { direction: 'top', className: 'tt', offset: [0, -5] });
      m.on('mouseover', () => showAux(a)); m.on('click', () => showAux(a));
      m.addTo(map);
    });
    function legend() {
      const box = $('#r1legend'), U = D.units, n = U.length;
      if (met === 'o1') {
        const y = U.filter((u) => u.o1 < 0).length;
        box.innerHTML = numLegend(10, false, ['나라보다 젊음', '나라보다 늙음'], '%p') +
          `<div class="sw" style="margin-top:6px"><i style="background:#4393c3"></i>끝 해에 나라보다 젊음<b>${y} / ${n}</b></div>
           <div class="sw"><i style="background:#d6604d"></i>나라보다 늙음<b>${n - y} / ${n}</b></div>`;
      } else if (met === 'od') {
        const c = (j) => U.filter((u) => u.judge === j).length;
        box.innerHTML = numLegend(6, false, ['더 젊어짐', '더 늙어짐'], '%p') +
          `<div class="sw" style="margin-top:6px"><i style="background:#4393c3"></i>젊어짐 (≤ −1%p)<b>${c('젊어짐')}</b></div>
           <div class="sw"><i style="background:#f7f7f7;border:1px solid #bbb"></i>유지<b>${c('유지')}</b></div>
           <div class="sw"><i style="background:#d6604d"></i>늙어짐 (≥ +1%p)<b>${c('늙어짐')}</b></div>`;
      } else {
        box.innerHTML = TYPES.map(([t, col]) => `<div class="sw"><i style="background:${col}"></i>${t}<b>${U.filter((u) => u.type === t).length}</b></div>`).join('') +
          `<div class="ix-note">출발: 처음 해 격차가 0보다 작으면 ‘젊음’. 변화: 10년 변화 ±1%p</div>`;
      }
      if (D.aux.length) box.insertAdjacentHTML('beforeend', `<div class="sw"><i style="background:#fff;border:2.2px solid #7C8798"></i>보충 16곳(OECD 값 없음)<b></b></div>`);
    }
    function restyle() { marks.forEach((m) => m.setStyle({ fillColor: fill(m._u) })); legend(); }
    seg($('#r1metric'), [['o1', '끝 해 격차'], ['od', '10년 변화'], ['type', '출발 × 변화']], met, (v) => { met = v; restyle(); });
    const R = { 전체: [[-42, -125], [62, 150]], 유럽: [[36, -10], [60.5, 29]], 동아시아: [[24, 118], [45, 145]], 북미: [[25, -125], [50, -70]], 호주: [[-39, 113], [-26, 154]] };
    const Ctl = L.Control.extend({
      onAdd() {
        const d = L.DomUtil.create('div', 'mapbtns');
        d.innerHTML = Object.keys(R).map((k, i) => `<button aria-pressed="${i === 0}">${k}</button>`).join('');
        L.DomEvent.disableClickPropagation(d);
        d.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
          d.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b));
          map.flyToBounds(R[b.textContent], { duration: 0.8 });
        }));
        return d;
      },
    });
    new Ctl({ position: 'topleft' }).addTo(map);
    restyle();
    return { resize() { map.invalidateSize(); } };
  }

  /* ---------------- 질문 1: 출발점과 10년 변화 ---------------- */
  function initR1Scatter() {
    const U = window.RQ1W.units, el = $('#r1scatter'), ch = echartsInit(el), fs = FS();
    // 최소제곱 회귀선의 절편과 기울기는 자료 파일에서 읽는다(analysis/q1_city_units.py가 계산)
    const A = window.RQ1W.meta.fit.a, B = window.RQ1W.meta.fit.b;
    const J = [['젊어짐', '#2166ac'], ['유지', '#9AA5B8'], ['늙어짐', '#b2182b']];
    const xs = U.map((u) => u.o0), x0 = Math.floor(Math.min(...xs)) - 1, x1 = Math.ceil(Math.max(...xs)) + 1;
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 8, right: 16, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, itemWidth: 14, itemHeight: 14, data: J.map((j) => j[0]) },
      grid: { left: fs * 4.2, right: fs * 1.4, top: fs * 2.6, bottom: fs * 3.4 },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 },
        formatter: (p) => (p.data && p.data.u ? `<b>${esc(p.data.u.name)}</b> · ${esc(p.data.u.country)}<br>처음 격차 ${sg(p.data.u.o0, 2)}%p → 10년 변화 ${sg(p.data.u.od, 2)}%p (${p.data.u.judge})` : '') },
      xAxis: Object.assign({ type: 'value', min: x0, max: x1, name: '처음 해 노년부양비 격차 (도시 − 나라, %p)', nameLocation: 'middle', nameGap: fs * 2.1,
        nameTextStyle: { fontSize: fs * 0.82, color: '#15213B', fontWeight: 700 } }, axisStyle(fs)),
      yAxis: Object.assign({ type: 'value', name: '10년 변화 (%p)', nameLocation: 'middle', nameGap: fs * 2.4,
        nameTextStyle: { fontSize: fs * 0.82, color: '#15213B', fontWeight: 700 } }, axisStyle(fs)),
      series: [
        ...J.map(([j, col]) => ({ name: j, type: 'scatter', symbolSize: fs * 0.62, itemStyle: { color: col, borderColor: '#fff', borderWidth: 1, opacity: 0.9 },
          data: U.filter((u) => u.judge === j).map((u) => ({ value: [u.o0, u.od], u })) })),
        { name: '회귀선', type: 'line', data: [[x0, A + B * x0], [x1, A + B * x1]], symbol: 'none', silent: true, lineStyle: { color: '#15213B', width: 2.5 },
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ yAxis: -1 }, { yAxis: 1 }]] },
          endLabel: { show: true, formatter: '기울기 ' + sg(B, 2), fontSize: fs * 0.78, color: '#15213B', fontWeight: 700, offset: [-fs * 7.5, -fs * 1.1] } },
      ],
    });
    return { resize() { ch.resize(); } };
  }

  /* ---------------- 질문 1: 나라별 수도와 2티어 도시, 질문 2의 세 도시가 속한 무리 ---------------- */
  function initCore() {
    const D = window.RQ1C, el = $('#r1core'), ch = echartsInit(el), fs = FS();
    const order = D.order, idx = (c) => order.indexOf(c);
    const COL = { 젊어짐: '#2F6FE0', 유지: '#98A2B3', 늙어짐: '#C2410C' };
    const KEY = new Set(['도쿄', '런던', '서울']);
    const LAB = { 도쿄: 'top', 런던: 'right', 서울: 'left', 부산: 'right', 인천: 'right' };
    const TYPE = { 도쿄형: 'tk', 서울형: 'se', 런던형: 'ld', 중간: 'mid' };
    const TITLE = { A: 'A · 도쿄 · 런던이 속한 무리', B: 'B · 서울이 속한 무리' };
    const rng = order.map((c, i) => { const v = D.rows.filter((r) => r.country === c).map((r) => r.od); return [i, Math.min(...v), Math.max(...v)]; });
    const pt = (r) => ({
      value: [idx(r.country), r.od], r,
      symbolSize: r.cap ? fs * (KEY.has(r.city) ? 1.05 : 0.85) : fs * 0.6,
      itemStyle: r.cap ? { color: COL[r.judge], borderColor: KEY.has(r.city) ? '#15213B' : '#fff', borderWidth: KEY.has(r.city) ? 2.5 : 1 } : { color: COL[r.judge], borderWidth: 2.2 },
      label: { show: !!LAB[r.city], position: LAB[r.city] || 'right', distance: 4, formatter: r.city, fontSize: fs * (KEY.has(r.city) ? 0.84 : 0.72), fontWeight: KEY.has(r.city) ? 800 : 500, color: '#15213B', textBorderColor: '#fff', textBorderWidth: 3 },
    });
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      grid: { left: fs * 4.2, right: fs * 1.2, top: fs * 2.2, bottom: fs * 5.2 },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.78 },
        formatter: (p) => {
          const r = p.data && p.data.r; if (!r) return '';
          return `<b>${esc(r.city)}</b> (${esc(r.role)}) · ${esc(r.country)}<br>10년 변화 <b>${sg(r.od, 2)}%p</b> · ${esc(r.judge)}${r.period ? ` · ${esc(r.period)}` : ''}<br>질문 2: ${esc(r.rq2 || '—')}`;
        } },
      xAxis: { type: 'category', data: order, axisTick: { show: false }, axisLine: { show: false },
        axisLabel: { rotate: 45, fontSize: fs * 0.74, color: '#15213B', interval: 0 } },
      yAxis: { type: 'value', min: -6, max: 6, interval: 2, name: '노년부양비 격차 10년 변화 (%p)', nameLocation: 'middle', nameGap: fs * 2.4,
        nameTextStyle: { fontSize: fs * 0.8, color: '#15213B', fontWeight: 700 },
        axisLabel: { fontSize: fs * 0.76, color: '#5B6576', formatter: (v) => sg(v, 0) }, splitLine: { lineStyle: { color: '#EEF1F5' } } },
      series: [
        // 무리 네모(점 아래)와 이름(점 위)을 따로 그린다
        ...['rect', 'title'].map((part) => ({ name: '무리', type: 'custom', silent: true, z: part === 'rect' ? 1 : 10,
          data: D.clusters.map((c, i) => [c.from, c.lo, c.to, c.hi, i]), encode: { x: [0, 2], y: [1, 3] },
          renderItem: (params, api) => {
            const c = D.clusters[params.dataIndex];
            const tl = api.coord([c.from, c.hi + 0.65]), br = api.coord([c.to, c.lo - 0.3]), w = api.size([1, 0])[0];  // 위쪽은 도시 이름이 들어가게 넉넉히
            const x = tl[0] - w * 0.46, y = tl[1], width = br[0] - tl[0] + w * 0.92, height = br[1] - tl[1];
            return part === 'rect'
              ? { type: 'rect', shape: { x, y, width, height, r: 8 }, style: { fill: 'rgba(31,95,214,0.07)', stroke: '#1F5FD6', lineWidth: 2, lineDash: [7, 5] } }
              : { type: 'text', style: { x: x + 4, y: y - 5, text: TITLE[c.id], fill: '#1F5FD6', stroke: '#fff', lineWidth: 4, fontSize: fs * 0.74, fontWeight: 800, fontFamily: FONT, align: 'left', verticalAlign: 'bottom' } };
          } })),
        { name: '범위', type: 'custom', silent: true, z: 2, data: rng, encode: { x: 0, y: [1, 2] },
          renderItem: (params, api) => {
            const a = api.coord([api.value(0), api.value(1)]), b = api.coord([api.value(0), api.value(2)]);
            return { type: 'line', shape: { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, style: { stroke: '#AEB8C8', lineWidth: 2.4 } };
          },
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.16)' }, data: [[{ yAxis: -1 }, { yAxis: 1 }]] } },
        { name: '2티어 · 제1도시', type: 'scatter', symbol: 'emptyCircle', z: 3, data: D.rows.filter((r) => !r.cap).map(pt) },
        { name: '수도', type: 'scatter', z: 4, data: D.rows.filter((r) => r.cap).map(pt) },
      ],
    });
    // 아래 무리 설명: 질문 2 유형을 함께 적는다
    $('#r1clusters').innerHTML = D.clusters.map((c) => {
      const rows = c.members.map((m) => D.rows.find((r) => r.city === m && r.cap));
      const desc = c.id === 'A' ? '수도가 나라보다 2.1~2.5%p 더 젊어진 곳' : '수도가 나라와 거의 같게 변한 곳(±0.5%p)';
      return `<div><h4>${TITLE[c.id]}</h4><span class="m">${desc}, ${rows.length}곳</span><br>` +
        rows.map((r) => `${KEY.has(r.city) ? `<b>${esc(r.city)}</b>` : esc(r.city)}${TYPE[r.rq2] ? `<span class="chip ${TYPE[r.rq2]}">${esc(r.rq2)}</span>` : ''}`).join(' · ') + '</div>';
    }).join('') + '<p class="ix-note" style="grid-column:1/-1;margin:0">색 표시는 질문 2에서 나눈 모습이다. 표시가 없는 곳은 기초 단위가 커서 거리 띠로 나눌 수 없거나, 띠 분석 후보가 아니거나, 기간이 다른 도시다.</p>';
    return { resize() { ch.resize(); } };
  }

  /* ---------------- 질문 2: 73곳 산점도 ---------------- */
  function initTypeScatter() {
    const C = window.RQ2T.cities, el = $('#r2scatter'), ch = echartsInit(el), fs = FS();
    const T = [['도쿄형', css('--tk'), 'circle', 1], ['서울형', css('--se'), 'diamond', 1.2], ['런던형', css('--ld'), 'triangle', 1.1], ['중간', '#8A94A6', 'rect', 0.75], ['20대 순유입이 작은 도시', '#AEB7C4', 'emptyCircle', 0.75]];
    const xs = C.map((c) => c.x20r), ys = C.map((c) => c.y30r);
    const xmax = Math.max(...xs), ymin = Math.min(...ys), ymax = Math.max(...ys), xmin = Math.min(...xs);
    const show = new Set(['도쿄', '서울', '런던']);
    [C.reduce((a, b) => (b.x20r > a.x20r ? b : a)), C.reduce((a, b) => (b.y30r < a.y30r ? b : a)), C.reduce((a, b) => (b.y30r > a.y30r ? b : a))].forEach((c) => show.add(c.city));
    const series = T.map(([name, color, symbol, k]) => ({
      name, type: 'scatter', symbol, symbolSize: fs * 0.95 * k,
      itemStyle: symbol === 'emptyCircle' ? { color, borderWidth: 2, opacity: 0.95 } : { color, borderColor: '#fff', borderWidth: 1, opacity: 0.95 },
      emphasis: { scale: 1.4, label: { show: true, formatter: (p) => p.data.c.city, fontSize: fs * 0.85, fontWeight: 700 } },
      data: C.filter((c) => c.type === name).map((c) => ({
        value: [c.x20r, c.y30r], c,
        label: { show: show.has(c.city), formatter: c.city, position: c.city === '서울' ? 'left' : 'right', distance: 6, fontSize: fs * (['도쿄', '서울', '런던'].includes(c.city) ? 0.95 : 0.8), fontWeight: 700, color: '#15213B' },
      })),
      z: name.startsWith('20대') ? 2 : 3,
    }));
    series.push({
      name: '문턱', type: 'scatter', data: [], silent: true,
      markLine: { silent: true, symbol: 'none', animation: false, lineStyle: { type: 'dashed', color: '#7C8798', width: 1.6 },
        label: { fontSize: fs * 0.72, color: '#5B6576', fontWeight: 700 },
        data: [
          [{ coord: [10, ymin - 3], label: { formatter: '20대 +10%', position: 'end' } }, { coord: [10, ymax + 3] }],
          [{ coord: [10, -5], label: { formatter: '30대 −5%', position: 'end' } }, { coord: [xmax + 6, -5] }],
          [{ coord: [10, -10], label: { formatter: '−10%', position: 'end' } }, { coord: [xmax + 6, -10] }],
        ] },
    });
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 8, left: fs * 4, itemWidth: 14, itemHeight: 14, itemGap: 16, textStyle: { fontSize: fs * 0.78, color: '#3E4A5E' }, data: T.map((t) => t[0]) },
      grid: { left: fs * 4.4, right: fs * 5, top: fs * 3, bottom: fs * 3.6 },
      tooltip: { trigger: 'item', confine: true, backgroundColor: 'rgba(255,255,255,.97)', borderColor: '#D5DCE6', textStyle: { fontSize: fs * 0.78, color: '#15213B' },
        formatter: (p) => {
          const c = p.data && p.data.c; if (!c) return '';
          return `<b>${esc(c.city)}</b> <span style="color:#6B7486">${esc(c.country)} · ${c.t0}→${c.t1}</span><br>유형 <b>${esc(c.type)}</b><br>
            도심 20대 순유입률 <b>${sg(c.x20r, 0)}%</b><br>30대: 도심 <b>${sg(c.y30r, 0)}%</b> · 15~30km ${sg(c.b30_2r, 0)}% · 30~60km ${sg(c.b30_3r, 0)}% · 60km 안 ${sg(c.b30_60r, 0)}%`;
        } },
      xAxis: Object.assign({ type: 'value', min: Math.floor((xmin - 5) / 20) * 20, max: Math.ceil((xmax + 12) / 20) * 20, interval: 20,
        name: '도심(0~15km) 20대 순유입률 (%)', nameLocation: 'middle', nameGap: fs * 2.2, nameTextStyle: { fontSize: fs * 0.85, color: '#15213B', fontWeight: 700 } }, axisStyle(fs)),
      yAxis: Object.assign({ type: 'value', min: Math.floor((ymin - 4) / 10) * 10, max: Math.ceil((ymax + 4) / 10) * 10,
        name: '도심 30대 순유입률 (%)', nameLocation: 'middle', nameGap: fs * 2.6, nameTextStyle: { fontSize: fs * 0.85, color: '#15213B', fontWeight: 700 } }, axisStyle(fs)),
      series,
    });
    const cnt = (t) => C.filter((c) => c.type === t).length;
    $('#r2types').innerHTML = T.map(([t, col, sym]) => {
      const shape = sym === 'diamond' ? 'transform:rotate(45deg) scale(.8);border-radius:2px' : sym === 'triangle' ? 'border-radius:0;clip-path:polygon(50% 0,100% 100%,0 100%)' : sym === 'rect' ? 'border-radius:2px' : '';
      const fillCss = sym === 'emptyCircle' ? `background:#fff;border:2px solid ${col}` : `background:${col}`;
      return `<div class="sw"><i style="${fillCss};${shape}"></i>${t}<b>${cnt(t)}</b></div>`;
    }).join('');
    $('#r2r').textContent = sg(window.RQ2T.r67, 2);
    return { resize() { ch.resize(); } };
  }

  /* ---------------- 세 도시: 발표 단계마다 바뀌는 지도(data/nation_units.js + data/rq2_bands.js) ----------------
     첫 단계(세 도시 20대)는 세 나라를 나란히. 도시 단계에 처음 들어오면: 나라 전체 → (잠시 뒤) 그 도시로 확대
     → 창을 둘로 나눠 왼쪽 20대 · 오른쪽 30대(아이 단계는 30대 · 아이)를 같은 색 기준으로 보이고, 중심 0~15 · 15~30 · 30~60km 띠 원을 얹는다.
     같은 도시의 다음 단계는 나눈 창을 그대로 두고 지금 단계의 창만 테두리로 짚는다. */
  function initStory() {
    const N = window.NATION, B = window.BANDS, el = $('#storymap');
    const CK = { '도쿄': 'JPN', '서울': 'KOR', '런던': 'GBR' };
    // 세대: [이름, 짧은 이름, 값 이름, 색 끝값(%)]. 끝값은 기초 단위 지도(r2unitmap)와 같다
    const COH = { '10대→20대': ['20대 (10대 → 20대)', '20대', 'c20', 50], '30대→40대': ['30대 (30대 → 40대)', '30대', 'c30', 30], '0~9세→10대': ['아이 (0~9세 → 10대)', '아이', 'c0', 20] };
    // 나눈 창에 나란히 놓을 두 세대(아이 단계는 함께 움직인 30대와 견준다)
    const PAIR = { '10대→20대': ['10대→20대', '30대→40대'], '30대→40대': ['10대→20대', '30대→40대'], '0~9세→10대': ['30대→40대', '0~9세→10대'] };
    const RINGS = [['0~15km', 0, 15, 35], ['15~30km', 15, 30, 30], ['30~60km', 30, 60, 25]];  // 띠, 안 · 바깥 반경(km), 글자 방향(북쪽 = 0도)
    const ZOOM_KM = 78, HOLD_MS = 450, ZOOM_MS = 950;  // 확대했을 때 중심에서 위아래로 보이는 거리, 나라 전체를 보여 주는 시간, 확대 시간
    const R = Math.PI / 180;
    el.classList.add('natmap');
    el.innerHTML = '<div class="nat-wrap"></div><div class="nat-tip" hidden></div>';
    const wrap = el.querySelector('.nat-wrap'), tip = el.querySelector('.nat-tip');
    const fmt = (v) => (v == null ? '–' : (Math.abs(v) < 0.5 ? '0' : sg(v, 0)) + '%');
    const capOf = (C) => C.units.find((u) => u.cap);
    const fillOf = (u, f, dom) => (u[f] == null ? '#D9DEE6' : divColor(-u[f] / dom));
    function geoOf(city) {
      const C = N[CK[city]], [lat, lon] = B[city].center;
      return { C, cx: lon * R * C.k + C.ox, cy: -Math.log(Math.tan(Math.PI / 4 + (lat * R) / 2)) * C.k + C.oy, pk: C.k / (6371 * Math.cos(lat * R)) };
    }
    function capText(city, f, one) {
      const C = N[CK[city]], cap = capOf(C);
      return `<b>${city}</b> · ${one ? `${C.name} ${C.unit} · ` : ''}${esc(cap.n)} <b>${fmt(cap[f])}</b>`;
    }
    function svgOf(city, f, dom) {
      const { C, cx, cy, pk } = geoOf(city), r60 = 60 * pk;
      const paths = C.units.map((u, i) => `<path data-i="${i}" d="${u.d}" fill="${fillOf(u, f, dom)}"/>`).join('');
      // 수도 테두리는 중심 가까운 고리만(도쿄도의 이즈 · 오가사와라 섬은 색만 칠하고 테두리는 그리지 않는다)
      const capD = capOf(C).d.split('Z').filter((q) => { const m = q.match(/M(-?[\d.]+),(-?[\d.]+)/); return m && Math.hypot(m[1] - cx, m[2] - cy) < r60 * 1.5; }).map((q) => q + 'Z').join('');
      return `<svg viewBox="0 0 ${C.W} ${C.H}" preserveAspectRatio="xMidYMid meet" data-k="${CK[city]}" data-f="${f}"><g class="u">${paths}</g><g class="rings"></g>` +
        `<path class="capo" d="${capD}"/><circle class="r60" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r60.toFixed(1)}"/><g class="rlab"></g></svg>`;
    }
    const vbOf = (svg) => svg.getAttribute('viewBox').split(/\s+/).map(Number);
    const setVB = (svg, b) => svg.setAttribute('viewBox', b.map((v) => v.toFixed(1)).join(' '));
    function zoomBox(svg, city) {
      const { cx, cy, pk } = geoOf(city), r = svg.getBoundingClientRect(), hh = ZOOM_KM * pk, hw = hh * Math.max(0.6, r.width / Math.max(1, r.height));
      return [cx - hw, cy - hh, 2 * hw, 2 * hh];
    }
    let shown = '', zoomed = false, token = 0, cur = null;
    function animate(svg, to, tk, done) {
      const from = vbOf(svg), t0 = performance.now(), ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
      (function step(now) {
        if (tk !== token) return;
        const t = Math.min(1, (now - t0) / ZOOM_MS), e = ease(t);
        setVB(svg, from.map((v, i) => v + (to[i] - v) * e));
        if (t < 1) requestAnimationFrame(step); else done();
      })(t0);
    }
    function drawRings(svg, city, coh, dom) {
      const { cx, cy, pk } = geoOf(city), c = B[city], vb = vbOf(svg), r = svg.getBoundingClientRect();
      const s = Math.min(r.width / vb[2], r.height / vb[3]) || 1, fs = 15 / s;
      svg.querySelector('.rings').innerHTML = RINGS.slice().reverse().map(([b, , r1]) =>
        `<circle cx="${cx.toFixed(2)}" cy="${cy.toFixed(2)}" r="${(r1 * pk).toFixed(2)}" fill="${divColor(-c.coh[coh][b] / dom)}"/>`).join('');
      svg.querySelector('.rlab').innerHTML = RINGS.map(([b, r0, r1, deg]) => {
        const v = c.coh[coh][b], rm = ((r0 + r1) / 2) * pk, x = (cx + rm * Math.sin(deg * R)).toFixed(2), y = (cy - rm * Math.cos(deg * R)).toFixed(2);
        return `<text x="${x}" y="${y}" font-size="${fs.toFixed(2)}" stroke-width="${(4 / s).toFixed(2)}"><tspan x="${x}" dy="-0.2em">${b}</tspan><tspan x="${x}" dy="1.15em">${Math.abs(v) < 0.5 ? '0' : sg(v, 0)}%</tspan></text>`;
      }).join('');
      svg.classList.add('zoomed');
    }
    const pairDom = (pair) => Math.max(...pair.map((h) => COH[h][3]));  // 두 창은 같은 색 기준(더 큰 끝값)
    function splitTitle(city, pair) { const c = B[city]; $('#storyT').textContent = `${city} 중심 60km 띠 · ${COH[pair[0]][1]}와 ${COH[pair[1]][1]} · ${c.t0}→${c.t1}`; }
    function renderSplit(city, pair, coh) {
      const dom = pairDom(pair);
      wrap.className = 'nat-wrap n2';
      wrap.innerHTML = pair.map((h) => `<figure data-coh="${h}"${h === coh ? ' class="on"' : ''}><figcaption><b>${COH[h][0]}</b></figcaption>${svgOf(city, COH[h][2], dom)}</figure>`).join('');
      wrap.querySelectorAll('svg').forEach((svg, i) => { setVB(svg, zoomBox(svg, city)); drawRings(svg, city, pair[i], dom); });
      $('#storyLeg').innerHTML = numLegend(dom, true, ['그 세대가 나감', '들어옴'], '%');
      splitTitle(city, pair);
      zoomed = true;
      cur = { city, pair, coh };
    }
    function draw(city, coh) {
      const key = city + '|' + coh;
      if (key === shown) return;
      const prevCity = shown.split('|')[0], tk = ++token;
      shown = key;
      const [lab, , f, dom] = COH[coh];
      tip.hidden = true;
      if (!CK[city]) {  // 세 나라 나란히
        zoomed = false; cur = null;
        wrap.className = 'nat-wrap n3';
        wrap.innerHTML = ['도쿄', '서울', '런던'].map((c) => `<figure><figcaption>${capText(c, f, false)}</figcaption>${svgOf(c, f, dom)}</figure>`).join('');
        $('#storyT').textContent = `세 나라 전국 · ${lab} · ${N.JPN.y0}→${N.JPN.y1}`;
        $('#storyLeg').innerHTML = numLegend(dom, true, ['그 세대가 나감', '들어옴'], '%');
        return;
      }
      const pair = PAIR[coh];
      if (prevCity === city && zoomed) {  // 같은 도시: 나눈 창을 그대로 두고 짚는 창만 바꾼다(세대 짝이 바뀌면 다시 그린다)
        if (cur && cur.pair.join() === pair.join()) {
          wrap.querySelectorAll('figure').forEach((fg) => fg.classList.toggle('on', fg.dataset.coh === coh));
          cur.coh = coh;
        } else renderSplit(city, pair, coh);
        return;
      }
      zoomed = false; cur = null;
      const C = N[CK[city]];
      wrap.className = 'nat-wrap n1';
      wrap.innerHTML = `<figure><figcaption>${capText(city, f, true)}</figcaption>${svgOf(city, f, dom)}</figure>`;
      $('#storyT').textContent = `${C.name} 전국 · ${lab} · ${C.y0}→${C.y1}`;
      $('#storyLeg').innerHTML = numLegend(dom, true, ['그 세대가 나감', '들어옴'], '%');
      const svg = wrap.querySelector('svg');
      setTimeout(() => {
        if (tk !== token) return;
        animate(svg, zoomBox(svg, city), tk, () => { if (tk === token) renderSplit(city, pair, coh); });
      }, HOLD_MS);
    }
    wrap.addEventListener('mousemove', (e) => {
      const p = e.target.closest('path[data-i]');
      if (!p) { tip.hidden = true; return; }
      const s = p.ownerSVGElement, u = N[s.dataset.k].units[+p.dataset.i], r = el.getBoundingClientRect();
      tip.innerHTML = `<b>${esc(u.n)}</b> ${fmt(u[s.dataset.f])}`;
      tip.hidden = false;
      tip.style.left = Math.max(6, Math.min(e.clientX - r.left + 14, r.width - tip.offsetWidth - 6)) + 'px';
      tip.style.top = (e.clientY - r.top + 14) + 'px';
    });
    wrap.addEventListener('mouseleave', () => { tip.hidden = true; });
    // index_v3: 발표 단계(present.js)가 단계를 고른다
    const steps = Array.from(document.querySelectorAll('.step'));
    const pick = (i) => { i = Math.max(0, Math.min(steps.length - 1, i | 0)); steps.forEach((x, k) => x.classList.toggle('on', k === i)); draw(steps[i].dataset.city, steps[i].dataset.coh); };
    window.STORY_SHOW = pick;
    pick(window.STORY_IDX || 0);
    return {
      resize() {
        if (!zoomed || !cur) return;
        const dom = pairDom(cur.pair);
        wrap.querySelectorAll('svg').forEach((svg, i) => { setVB(svg, zoomBox(svg, cur.city)); drawRings(svg, cur.city, cur.pair[i], dom); });
      },
    };
  }

  /* ---------------- 세 도시: 기초 단위 지도 ---------------- */
  function initUnits() {
    const U = window.UNITS, el = $('#r2unitmap');
    const map = newMap(el, { minZoom: 6, maxZoom: 12 });
    map.setView(U.KOR.center, 9);
    tiles(map, el);
    map.attributionControl.addAttribution('단위 경계·값: 팀 비교 사이트(각국 통계청)');
    const MET = {
      c30: { lab: '30대', dom: 30, young: true, unit: '%', ends: ['30대가 나감', '들어옴'] },
      c20: { lab: '20대', dom: 50, young: true, unit: '%', ends: ['20대가 나감', '들어옴'] },
      c0: { lab: '아이', dom: 20, young: true, unit: '%', ends: ['아이가 나감', '들어옴'] },
      g1: { lab: '평균연령 차', dom: 6, young: false, unit: '세', ends: ['나라보다 젊음', '늙음'] },
      dg: { lab: '그 차이의 변화', dom: 3, young: false, unit: '세', ends: ['덜 늙음', '더 늙음'] },
    };
    let k = 'KOR', met = 'c30', geo = null;
    const CROP = { KOR: 150, JPN: 130, GBR: 150 };  // 지도에 담은 반경(km), deck_data를 만들 때와 같다
    const over = L.layerGroup();
    const col = (v) => divColor(MET[met].young ? -v / MET[met].dom : v / MET[met].dom);
    const info = $('#r2unitinfo');
    function showInfo(p) {
      const f = (v, u, d = 1) => (v == null ? '–' : sg(v, d) + u);
      info.innerHTML = `<h4>${esc(p.n)}${p.cap ? ' <span class="m">(수도 단위)</span>' : ''}</h4>
        <div>세대 순유입률: 30대 <b>${f(p.c30, '%')}</b> · 20대 <b>${f(p.c20, '%')}</b> · 아이 <b>${f(p.c0, '%')}</b></div>
        <div>평균연령 − 나라: ${f(p.g1, '세', 2)} (10년 변화 ${f(p.dg, '세', 2)})</div>
        <div class="m">인구 ${p.pop ? (p.pop / 1e4).toFixed(0) + '만 명' : '–'}</div>`;
    }
    function draw(fly) {
      if (geo) map.removeLayer(geo);
      over.clearLayers();
      geo = L.geoJSON(U[k], {
        style: (ft) => ({ fillColor: col(ft.properties[met]), fillOpacity: 0.85, color: ft.properties.cap ? '#15213B' : '#FFFFFF', weight: ft.properties.cap ? 3 : 0.7 }),
        onEachFeature: (ft, lyr) => {
          lyr.bindTooltip(() => `${esc(ft.properties.n)}: ${ft.properties[met] == null ? '–' : sg(ft.properties[met], met.startsWith('c') ? 0 : 2) + MET[met].unit}`, { sticky: true, className: 'tt' });
          lyr.on('mouseover', () => { lyr.setStyle({ weight: 3, color: '#15213B' }); lyr.bringToFront(); showInfo(ft.properties); });
          lyr.on('mouseout', () => geo.resetStyle(lyr));
          lyr.on('click', () => showInfo(ft.properties));
        },
      }).addTo(map);
      const [lat, lon] = U[k].center;
      [15, 30, 60].forEach((r) => {
        L.polyline(circlePts(lat, lon, r), { color: '#15213B', weight: 1.6, dashArray: '6 6', interactive: false }).addTo(over);
        L.tooltip({ permanent: true, direction: 'center', className: 'ringlab', interactive: false }).setLatLng(at(lat, lon, r, 135)).setContent(`${r}km`).addTo(over);
      });
      over.addTo(map);
      const b = L.latLngBounds(circlePts(lat, lon, 80, 72));
      if (fly) map.flyToBounds(b, { duration: 0.8 }); else map.fitBounds(b);
      legend(); table();
    }
    function legend() { $('#r2unitlegend').innerHTML = numLegend(MET[met].dom, MET[met].young, MET[met].ends, MET[met].unit); }
    function table() {
      const rows = U[k].dist, hl = (c) => (met === c ? ' style="background:#E8EEF8"' : '');
      $('#r2unittbl').innerHTML = `<table class="ix-tbl"><tr><th>중심에서</th><th class="c">곳</th><th class="c"${hl('c30')}>30대</th><th class="c"${hl('c20')}>20대</th><th class="c"${hl('c0')}>아이</th></tr>` +
        rows.map((r) => `<tr><td class="l">${r.band === 'capital' ? esc(r.name) : r.band === '~30' ? '30km 안' : r.band === '100~' ? `100~${CROP[k]}km` : r.band + 'km'}</td><td class="cell">${r.units}</td><td class="cell"${hl('c30')}><b>${sg(r.c30, 0)}%</b></td><td class="cell"${hl('c20')}>${sg(r.c20, 0)}%</td><td class="cell"${hl('c0')}>${sg(r.c0, 0)}%</td></tr>`).join('') + '</table>';
    }
    seg($('#r2unitcity'), [['JPN', '도쿄', 'tkc'], ['KOR', '서울', 'sec'], ['GBR', '런던', 'ldc']], k, (v) => { k = v; draw(true); });
    seg($('#r2unitmet'), Object.entries(MET).map(([m, d]) => [m, d.lab]), met, (v) => {
      met = v; geo.setStyle((ft) => ({ fillColor: col(ft.properties[met]) })); legend(); table();
    });
    draw(false);
    return { resize() { map.invalidateSize(); } };
  }

  /* ---------------- 띠 막대(data/rq2_bands.js에서 그림) ---------------- */
  function renderBars() {
    const ROWS = [['0~15km', '도심 0~15km'], ['15~30km', '15~30km'], ['30~60km', '30~60km'], ['60km 이내', '60km 안 전체']];
    document.querySelectorAll('.bars').forEach((el) => {
      const c = window.BANDS[el.dataset.city], coh = el.dataset.coh, dom = +el.dataset.dom || 30;
      const fmt = (v) => (Math.abs(v) < 0.5 ? '0' : sg(v, 0)) + '%';
      el.innerHTML = `<div class="t">${esc(el.dataset.title)} <span class="small">· 가운데 선 = 나라와 같음</span></div>` + ROWS.map(([k, lab]) => {
        const v = c.coh[coh][k], w = Math.min(Math.abs(v) / dom, 1) * 50, pos = v >= 0;
        const bar = `<div class="b" style="${pos ? 'left' : 'right'}:50%;width:${w}%;background:${pos ? '#4393c3' : '#d6604d'}"></div>`;
        const val = `<div class="v" style="${pos ? 'left' : 'right'}:calc(50% + ${w}% + 8px)">${fmt(v)}</div>`;
        return `<div class="r${k === '60km 이내' ? ' all' : ''}"><span>${lab}</span><div class="tr">${bar}${val}</div></div>`;
      }).join('');
    });
  }
  try { renderBars(); } catch (err) { console.error('bars', err); }

  /* 화면 가까이 오면 한 번 그린다 */
  const INIT = { r1map: initWorld, r1scatter: initR1Scatter, r1core: initCore, r2scatter: initTypeScatter, storymap: initStory, r2unitmap: initUnits };
  const done = {};
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    const id = e.target.id;
    if (!e.isIntersecting || done[id]) return;
    try {
      done[id] = INIT[id]();
      // index_v3: 칸 크기가 바뀌면(옆 칸이 채워지거나 화면이 바뀌면) 다시 맞춘다
      const box = document.getElementById(id); let t = 0;
      new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => done[id] && done[id].resize(), 80); }).observe(box);
    } catch (err) { console.error(id, err); }
  }), { rootMargin: '400px 0px' });
  Object.keys(INIT).forEach((id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => Object.values(done).forEach((d) => d && d.resize()), 150); });
  window.STORY = { done };
})();
