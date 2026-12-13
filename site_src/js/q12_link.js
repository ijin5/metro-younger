/* 두 질문을 같은 도시에서 잇는 그림(10분 발표용 판).
   가로 = 질문 2의 도심(0~15km) 20대 순유입률, 세로 = 질문 1의 도시 노년부양비 격차 10년 변화.
   자료 window.Q12(10분 발표용 판은 data/q12_link_talk10.js, analysis/q12_link.py가 만든다).
   2026-12-13 밤: 색을 유형에서 판정(젊어짐 · 유지 · 늙어짐)으로 바꾸고, 20대 +10% 문턱으로 두 묶음을 갈라 보인다.
   왼쪽의 판정 막대와 같은 색, 같은 묶음이다. 묶음의 곳 수는 자료에서 센다. */
(function () {
  const el = document.getElementById('q12');
  if (!el || !window.echarts || !window.Q12) return;
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  const sg = (v, d = 0) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const COL = { 젊어짐: '#2166ac', 유지: '#8A94A6', 늙어짐: '#b2182b' };
  // 이름표를 붙일 도시와 자리(나라에서 가장 큰 도시와 20대가 덜 드는 쪽의 부산)
  const POS = { 서울: 'bottom', 도쿄: 'left', 런던: 'top', 시드니: 'bottom', 파리: 'bottom', 방콕: 'top', 마닐라: 'top', 뉴욕: 'top', 부산: 'right', 브뤼셀: 'bottom', 스톡홀름: 'right', 아테네: 'left' };

  function draw() {
    const fs = FS(), R = window.Q12.rows, X0 = -40, X1 = 120, Y0 = -10, Y1 = 8;
    const NBIG = R.filter((c) => c.x20 >= 10).length, NSMALL = R.length - NBIG;
    const tip = (c) => `<b>${esc(c.city)}</b> <span style="color:#6B7486">${esc(c.country)}${c.top ? ' · 나라에서 가장 큰 도시' : ''}</span><br>`
      + `도심 20대 순유입률 <b>${sg(c.x20)}%</b> · 도심 30대 ${sg(c.y30)}% · 유형 ${esc(c.type)}<br>`
      + `도시 노년부양비 격차 10년 변화 <b>${sg(c.od, 2)}%p</b> (${esc(c.judge)})`;
    const ax = (name, gap) => ({ type: 'value', name, nameLocation: 'middle', nameGap: gap,
      nameTextStyle: { fontSize: fs * 0.85, color: '#15213B', fontWeight: 700 },
      axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
      axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });
    const pt = (c) => ({ value: [c.x20, c.od], c, symbol: c.top ? 'circle' : 'emptyCircle', symbolSize: c.top ? fs * 1.05 : fs * 0.7,
      itemStyle: c.top ? { borderColor: '#fff', borderWidth: 1.5 } : { borderWidth: 1.8 },
      label: POS[c.city] ? { show: true, formatter: c.city, position: POS[c.city], distance: 6, fontSize: fs * 0.82,
        fontWeight: c.city === '서울' || c.city === '뉴욕' ? 800 : 500, color: '#15213B', textBorderColor: '#fff', textBorderWidth: 3 } : { show: false } });
    const ch = echarts.init(el, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 6, right: fs * 1.6, itemWidth: 14, itemHeight: 14, itemGap: 14, textStyle: { fontSize: fs * 0.78, color: '#3E4A5E' }, data: Object.keys(COL) },
      grid: { left: fs * 4.6, right: fs * 1.6, top: fs * 3, bottom: fs * 3.6 },
      tooltip: { trigger: 'item', confine: true, backgroundColor: 'rgba(255,255,255,.97)', borderColor: '#D5DCE6', textStyle: { fontSize: fs * 0.78, color: '#15213B' },
        formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: Object.assign(ax('질문 2 · 도심(0~15km) 20대 순유입률 (%)', fs * 2.2), { min: X0, max: X1, interval: 20 }),
      yAxis: Object.assign(ax('질문 1 · 도시 노년부양비 격차의 10년 변화 (%p)', fs * 2.8), { min: Y0, max: Y1, interval: 2 }),
      series: [
        { name: '묶음', type: 'scatter', data: [], silent: true,
          markArea: { silent: true, animation: false, data: [
            [{ coord: [X0, Y0], itemStyle: { color: 'rgba(120,135,160,0.14)' },
               label: { show: true, position: 'insideTopLeft', formatter: `20대가 덜 드는 ${NSMALL}곳`, fontSize: fs * 0.8, fontWeight: 700, color: '#5B6576' } }, { coord: [10, Y1] }],
            [{ coord: [10, Y0], itemStyle: { color: 'rgba(33,102,172,0.05)' },
               label: { show: true, position: 'insideBottomRight', formatter: `20대가 드는 ${NBIG}곳`, fontSize: fs * 0.8, fontWeight: 700, color: '#2166ac' } }, { coord: [X1, Y1] }],
          ] },
          markLine: { silent: true, symbol: 'none', animation: false, label: { fontSize: fs * 0.72, color: '#5B6576', fontWeight: 700 },
            data: [
              [{ coord: [10, Y0], lineStyle: { type: 'dashed', color: '#5B6576', width: 1.8 }, label: { formatter: '20대 +10%', position: 'end' } }, { coord: [10, Y1] }],
              [{ coord: [X0, -1], lineStyle: { type: 'dotted', color: '#9AA5B8', width: 1.4 }, label: { formatter: '−1%p 이하 젊어짐', position: 'insideEndBottom' } }, { coord: [X1, -1] }],
              [{ coord: [X0, 1], lineStyle: { type: 'dotted', color: '#9AA5B8', width: 1.4 }, label: { formatter: '+1%p 이상 늙어짐', position: 'insideEndTop' } }, { coord: [X1, 1] }],
            ] } },
        ...Object.keys(COL).map((j) => ({ name: j, type: 'scatter', z: 3, itemStyle: { color: COL[j] }, data: R.filter((c) => c.judge === j).map(pt) })),
      ],
    });
    return ch;
  }

  let chart = null, t = 0;
  new IntersectionObserver((es, io) => es.forEach((e) => {
    if (!e.isIntersecting || chart) return;
    try { chart = draw(); } catch (err) { console.error('q12', err); }
    io.disconnect();
  }), { rootMargin: '400px 0px' }).observe(el);
  new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => chart && chart.resize(), 80); }).observe(el);
})();
