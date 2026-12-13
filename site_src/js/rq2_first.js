/* 질문 2 추가 장: 73곳 산점도에서 나라별 가장 큰 도시 13곳(찬 점, 이름표)과 다른 대도시 60곳(빈 점)을 나눠 보인다.
   자료 window.RQ2F(data/rq2_first.js, analysis/q2_first_vs_rest.py가 만든다). 축과 유형 색은 interactive_v3.js의 73곳 산점도와 같게 맞췄다. */
(function () {
  const el = document.getElementById('r2first');
  if (!el || !window.echarts || !window.RQ2F) return;
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const sg = (v, d = 0) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // 이름표가 서로 겹치지 않게 놓는 자리
  const POS = { 서울: 'left', 도쿄: 'right', 런던: 'right', 뉴욕: 'left', 파리: 'bottom', 시드니: 'top', 코펜하겐: 'right', 스톡홀름: 'left', 빈: 'top', 아테네: 'top', 브뤼셀: 'bottom', 마닐라: 'left', 방콕: 'left' };

  function draw() {
    const fs = FS(), C = window.RQ2F.cities;
    const T = [['도쿄형', css('--tk') || '#2166ac'], ['서울형', css('--se') || '#1b7837'], ['런던형', css('--ld') || '#b2182b'], ['중간', '#8A94A6'], ['20대 순유입이 작은 도시', '#AEB7C4']];
    const col = Object.fromEntries(T);
    const xs = C.map((c) => c.x20), ys = C.map((c) => c.y30);
    const xmin = Math.min(...xs), xmax = Math.max(...xs), ymin = Math.min(...ys), ymax = Math.max(...ys);
    const tip = (c) => `<b>${esc(c.city)}</b> <span style="color:#6B7486">${esc(c.country)} · ${c.t0}→${c.t1}</span><br>`
      + `${c.first ? '나라에서 가장 큰 도시' : '다른 대도시'} · 유형 <b>${esc(c.type)}</b><br>`
      + `도심 20대 순유입률 <b>${sg(c.x20)}%</b> · 도심 30대 <b>${sg(c.y30)}%</b> · 60km 안 30대 ${sg(c.b30_60)}%`;
    const ax = (name, gap) => ({ type: 'value', name, nameLocation: 'middle', nameGap: gap,
      nameTextStyle: { fontSize: fs * 0.85, color: '#15213B', fontWeight: 700 },
      axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
      axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });
    const ch = echarts.init(el, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 8, left: fs * 4, itemWidth: 14, itemHeight: 14, itemGap: 16, textStyle: { fontSize: fs * 0.78, color: '#3E4A5E' },
        data: ['나라에서 가장 큰 도시 13곳', '다른 대도시 60곳'] },
      grid: { left: fs * 4.4, right: fs * 3, top: fs * 3, bottom: fs * 3.6 },
      tooltip: { trigger: 'item', confine: true, backgroundColor: 'rgba(255,255,255,.97)', borderColor: '#D5DCE6', textStyle: { fontSize: fs * 0.78, color: '#15213B' },
        formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: Object.assign(ax('도심(0~15km) 20대 순유입률 (%)', fs * 2.2), { min: Math.floor((xmin - 5) / 20) * 20, max: Math.ceil((xmax + 12) / 20) * 20, interval: 20 }),
      yAxis: Object.assign(ax('도심(0~15km) 30대 순유입률 (%)', fs * 2.6), { min: Math.floor((ymin - 4) / 10) * 10, max: Math.ceil((ymax + 4) / 10) * 10 }),
      series: [
        { name: '다른 대도시 60곳', type: 'scatter', z: 2, symbol: 'emptyCircle', symbolSize: fs * 0.62,
          itemStyle: { color: '#8A94A6', borderWidth: 1.6, opacity: 0.9 },
          data: C.filter((c) => !c.first).map((c) => ({ value: [c.x20, c.y30], c, itemStyle: { color: col[c.type] || '#8A94A6' } })) },
        { name: '나라에서 가장 큰 도시 13곳', type: 'scatter', z: 3, symbol: 'circle', symbolSize: fs * 1.05,
          itemStyle: { color: '#15213B', borderColor: '#fff', borderWidth: 1.5 },
          data: C.filter((c) => c.first).map((c) => ({ value: [c.x20, c.y30], c, itemStyle: { color: col[c.type] || '#8A94A6' },
            label: { show: true, formatter: c.city, position: POS[c.city] || 'right', distance: 6, fontSize: fs * 0.82, fontWeight: 700, color: '#15213B' } })) },
        { name: '문턱', type: 'scatter', data: [], silent: true,
          markLine: { silent: true, symbol: 'none', animation: false, lineStyle: { type: 'dashed', color: '#7C8798', width: 1.6 },
            label: { fontSize: fs * 0.72, color: '#5B6576', fontWeight: 700 },
            data: [
              [{ coord: [10, ymin - 3], label: { formatter: '20대 +10%', position: 'end' } }, { coord: [10, ymax + 3] }],
              [{ coord: [10, -5], label: { formatter: '30대 −5%', position: 'end' } }, { coord: [xmax + 6, -5] }],
              [{ coord: [10, -10], label: { formatter: '−10%', position: 'end' } }, { coord: [xmax + 6, -10] }],
            ] } },
      ],
    });
    return ch;
  }

  // 화면 가까이 오면 한 번 그리고, 칸 크기가 바뀌면 다시 맞춘다
  let chart = null, t = 0;
  new IntersectionObserver((es, io) => es.forEach((e) => {
    if (!e.isIntersecting || chart) return;
    try { chart = draw(); } catch (err) { console.error('r2first', err); }
    io.disconnect();
  }), { rootMargin: '400px 0px' }).observe(el);
  new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => chart && chart.resize(), 80); }).observe(el);
})();
