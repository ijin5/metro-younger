/* 질문 2 · 세 유형을 나눈 기준(10분 발표용 판, 2026-12-13).
   가로 = 도심(0~15km) 30대 순유입률, 세로 = 0~60km 전체(세 띠를 합친 값) 30대 순유입률. 도심 20대 순유입률이 +10% 이상인 53곳만 찍는다.
   문턱(도심 −5%, −10% · 60km 안 전체 −5%)으로 세 영역을 칠해 도쿄형 · 서울형 · 런던형이 어떻게 갈리는지 보인다.
   자료 window.RQ2T(data/rq2_types.js). 유형 색은 js/rq2_first.js와 같다. */
(function () {
  const el = document.getElementById('r2types');
  if (!el || !window.echarts || !window.RQ2T) return;
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const sg = (v, d = 0) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const hex = (h, a) => { const n = parseInt(h.replace('#', ''), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  // 유형의 이름을 딴 세 도시는 크게, 그 밖에 몇 곳은 작은 이름표
  const BIG = { 도쿄: 'top', 서울: 'top', 런던: 'bottom' };
  const SMALL = { 뉴욕: 'left', 파리: 'right', 시드니: 'right', 오사카: 'right', 멜버른: 'top', 시카고: 'bottom' };

  function draw() {
    const fs = FS(), C = window.RQ2T.cities.filter((c) => c.type !== '20대 순유입이 작은 도시');
    const TK = css('--tk') || '#2F6FE0', SE = css('--se') || '#C2410C', LD = css('--ld') || '#2B8A3E';
    const T = [['도쿄형', TK], ['서울형', SE], ['런던형', LD], ['중간', '#8A94A6']];
    const X0 = -30, X1 = 10, Y0 = -12, Y1 = 10;
    const tip = (c) => `<b>${esc(c.city)}</b> <span style="color:#6B7486">${esc(c.country)} · ${c.t0}→${c.t1}</span><br>유형 <b>${esc(c.type)}</b><br>`
      + `도심 30대 <b>${sg(c.y30)}%</b> · 15~30km ${sg(c.b30_2)}% · 30~60km ${sg(c.b30_3)}%<br>0~60km 전체 30대 <b>${sg(c.b30_60)}%</b> · 도심 20대 ${sg(c.x20)}%`;
    const ax = (name, gap) => ({ type: 'value', name, nameLocation: 'middle', nameGap: gap,
      nameTextStyle: { fontSize: fs * 0.85, color: '#15213B', fontWeight: 700 },
      axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
      axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });
    const area = (name, col, a, b, pos) => [{ name, coord: a, itemStyle: { color: hex(col, 0.1) },
      label: { show: true, position: pos, formatter: name, color: col, fontSize: fs * 1.25, fontWeight: 800, distance: fs * 0.5 } }, { coord: b }];
    const pt = (c) => {
      const big = BIG[c.city], small = SMALL[c.city];
      return { value: [c.y30, c.b30_60], c, symbol: big ? 'circle' : 'emptyCircle', symbolSize: big ? fs * 1.25 : fs * 0.66,
        itemStyle: big ? { borderColor: '#fff', borderWidth: 2 } : { borderWidth: 1.8 },
        label: big ? { show: true, formatter: c.city, position: big, distance: 7, fontSize: fs * 1.05, fontWeight: 800, color: '#15213B' }
          : small ? { show: true, formatter: c.city, position: small, distance: 5, fontSize: fs * 0.76, color: '#5B6576' } : { show: false } };
    };
    const ch = echarts.init(el, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      grid: { left: fs * 4.6, right: fs * 1.6, top: fs * 1.4, bottom: fs * 3.6 },
      tooltip: { trigger: 'item', confine: true, backgroundColor: 'rgba(255,255,255,.97)', borderColor: '#D5DCE6', textStyle: { fontSize: fs * 0.78, color: '#15213B' },
        formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: Object.assign(ax('도심(0~15km) 30대 순유입률 (%)', fs * 2.2), { min: X0, max: X1, interval: 5 }),
      yAxis: Object.assign(ax('0~60km 전체 30대 순유입률 (%)', fs * 2.8), { min: Y0, max: Y1, interval: 2 }),
      series: [
        { name: '영역', type: 'scatter', data: [], silent: true,
          markArea: { silent: true, animation: false, data: [
            area('도쿄형', TK, [-5, Y0], [X1, Y1], 'insideTopRight'),
            area('서울형', SE, [X0, -5], [-10, Y1], 'insideTopLeft'),
            area('런던형', LD, [X0, Y0], [-10, -5], 'insideBottomLeft'),
          ] },
          markLine: { silent: true, symbol: 'none', animation: false, lineStyle: { type: 'dashed', color: '#7C8798', width: 1.6 },
            label: { fontSize: fs * 0.74, color: '#5B6576', fontWeight: 700 },
            data: [
              [{ coord: [-5, Y0], label: { formatter: '도심 −5%', position: 'end' } }, { coord: [-5, Y1] }],
              [{ coord: [-10, Y0], label: { formatter: '도심 −10%', position: 'end' } }, { coord: [-10, Y1] }],
              [{ coord: [X0, -5], label: { formatter: '0~60km 전체 −5%', position: 'insideStartTop' } }, { coord: [-10, -5] }],
            ] } },
        ...T.map(([name, color]) => ({ name, type: 'scatter', z: 3, itemStyle: { color }, data: C.filter((c) => c.type === name).map(pt) })),
      ],
    });
    return ch;
  }

  let chart = null, t = 0;
  new IntersectionObserver((es, io) => es.forEach((e) => {
    if (!e.isIntersecting || chart) return;
    try { chart = draw(); } catch (err) { console.error('r2types', err); }
    io.disconnect();
  }), { rootMargin: '400px 0px' }).observe(el);
  new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => chart && chart.resize(), 80); }).observe(el);
})();
