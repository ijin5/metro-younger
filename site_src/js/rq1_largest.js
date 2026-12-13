/* 질문 1 추가 장: 나라별 가장 큰 도시권 22곳의 10년 변화(찬 점)와 같은 나라 다른 도시권 평균(빈 원).
   자료 window.RQ1L(data/rq1_largest.js, analysis/q1_largest.py가 만든다). 색과 축 모양은 interactive_v3.js의 산점도와 같게 맞췄다. */
(function () {
  const el = document.getElementById('r1top');
  if (!window.echarts) return;
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  const sg = (v, d = 1) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const COL = { 젊어짐: '#2166ac', 유지: '#9AA5B8', 늙어짐: '#b2182b' };
  const REST = '#7A8597';

  function draw() {
    const fs = FS();
    // 위에서부터 가장 많이 젊어진 곳(값이 작은 곳)
    const C = window.RQ1L.cities.slice().sort((a, b) => b.od - a.od);
    const cats = C.map((c) => `${c.name} · ${c.country}`);
    const ch = echarts.init(el, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
    const tip = (c) => `<b>${esc(c.name)}</b> · ${esc(c.country)} (${esc(c.period)})<br>`
      + `격차 ${sg(c.o0, 2)} → ${sg(c.o1, 2)}%p · 10년 변화 <b>${sg(c.od, 2)}%p</b> (${esc(c.judge)})`
      + (c.rest_mean_od != null ? `<br>같은 나라 다른 도시권 ${c.n_country - 1}곳 평균 ${sg(c.rest_mean_od, 2)}%p` : '<br>그 나라 자료는 이 한 곳');
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' },
        data: ['젊어짐', '유지', '늙어짐', '같은 나라 다른 도시 평균'] },
      grid: { left: fs * 0.6, right: fs * 1.4, top: fs * 2.4, bottom: fs * 3.2, containLabel: true },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 }, formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: { type: 'value', min: -6, max: 3, interval: 1, name: '10년 변화 (도시권 − 나라 노년부양비 격차, %p)', nameLocation: 'middle', nameGap: fs * 2.1,
        nameTextStyle: { fontSize: fs * 0.82, color: '#15213B', fontWeight: 700 },
        axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v, 0) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
        axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } },
      yAxis: { type: 'category', data: cats, axisTick: { show: false }, axisLine: { lineStyle: { color: '#9AA5B8' } },
        axisLabel: { fontSize: fs * 0.72, color: '#3E4A5E' } },
      series: [
        // 가장 큰 도시와 다른 도시 평균을 잇는 선
        { name: '잇는 선', type: 'custom', silent: true, z: 1,
          renderItem: (params, api) => {
            const a = api.coord([api.value(0), api.value(2)]), b = api.coord([api.value(1), api.value(2)]);
            return { type: 'line', shape: { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, style: { stroke: '#C9D0DB', lineWidth: 2 } };
          },
          data: C.map((c, i) => (c.rest_mean_od != null ? [c.od, c.rest_mean_od, i] : null)).filter(Boolean) },
        { name: '같은 나라 다른 도시 평균', type: 'scatter', z: 2, symbol: 'emptyCircle', symbolSize: fs * 0.62,
          itemStyle: { color: REST, borderColor: REST, borderWidth: 2 },
          data: C.map((c, i) => (c.rest_mean_od != null ? { value: [c.rest_mean_od, i], c } : null)).filter(Boolean) },
        ...['젊어짐', '유지', '늙어짐'].map((j) => ({ name: j, type: 'scatter', z: 3, symbolSize: fs * 0.78,
          itemStyle: { color: COL[j], borderColor: '#fff', borderWidth: 1 },
          data: C.map((c, i) => (c.judge === j ? { value: [c.od, i], c } : null)).filter(Boolean) })),
        { name: '띠', type: 'line', data: [], silent: true,
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ xAxis: -1 }, { xAxis: 1 }]] },
          markLine: { silent: true, symbol: 'none', label: { show: false }, lineStyle: { color: '#9AA5B8', type: 'dashed' }, data: [{ xAxis: 0 }] } },
      ],
    });
    return ch;
  }

  const AX = (fs, name, gap) => ({ type: 'value', name, nameLocation: 'middle', nameGap: gap,
    nameTextStyle: { fontSize: fs * 0.82, color: '#15213B', fontWeight: 700 },
    axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v, 0) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
    axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });
  const newChart = (box) => echarts.init(box, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });

  /* 제1도시는 어떻게 젊어졌나: 나이대별 인구 증가율 − 나라(2015→2020) */
  function drawHow(box) {
    const M = window.RQ1M, fs = FS();
    const C = M.cities.slice().sort((a, b) => b.rel_oadr - a.rel_oadr);   // 위에서부터 많이 낮아진 곳
    const S = [['15~64세', 'w', '#2166ac', 'circle', 0.82], ['65세 이상', 'e', '#d6604d', 'diamond', 0.9], ['0~14세', 'k', '#9AA5B8', 'triangle', 0.66]];
    const ch = newChart(box);
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, data: S.map((s) => s[0]) },
      grid: { left: fs * 0.6, right: fs * 1.4, top: fs * 2.4, bottom: fs * 3.2, containLabel: true },
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, confine: true, textStyle: { fontSize: fs * 0.8 },
        formatter: (ps) => { const c = C[ps[0].dataIndex]; return `<b>${esc(c.name)}</b> · ${esc(c.country)} (2015→2020, 나라 대비)<br>`
          + `15~64세 ${sg(c.w)}%p · 65세 이상 ${sg(c.e)}%p · 0~14세 ${sg(c.k)}%p<br>노년부양비(나라 대비) ${sg(c.rel_oadr)}%p · 나라 인구 중 ${c.share.toFixed(1)}%`; } },
      xAxis: Object.assign(AX(fs, '인구 증가율 − 나라의 증가율 (2015→2020, %p)', fs * 2.1), { min: -6, max: 12, interval: 3 }),
      yAxis: { type: 'category', data: C.map((c) => `${c.name} · ${c.country}`), axisTick: { show: false },
        axisLine: { lineStyle: { color: '#9AA5B8' } }, axisLabel: { fontSize: fs * 0.72, color: '#3E4A5E' } },
      series: [
        ...S.map(([n, k, col, sym, sz], j) => ({ name: n, type: 'scatter', z: 3 - j, symbol: sym, symbolSize: fs * sz,
          itemStyle: { color: col, borderColor: '#fff', borderWidth: 1, opacity: k === 'k' ? 0.85 : 1 },
          data: C.map((c) => Math.max(-6, Math.min(12, c[k]))) })),
        { name: '0', type: 'line', data: [], silent: true,
          markLine: { silent: true, symbol: 'none', label: { show: false }, lineStyle: { color: '#9AA5B8', type: 'dashed' }, data: [{ xAxis: 0 }] } },
      ],
    });
    return ch;
  }

  /* 나라 인구 중 비중과 10년 변화 */
  function drawShare(box) {
    const M = window.RQ1M, fs = FS();
    const J = [['젊어짐', COL.젊어짐], ['유지', COL.유지], ['늙어짐', COL.늙어짐]];
    const judge = (od) => (od <= -1 ? '젊어짐' : od >= 1 ? '늙어짐' : '유지');
    const LAB = { '서울·인천': 'right', '도쿄·요코하마': 'left', 런던: 'bottom', 뉴욕: 'right', 파리: 'bottom', 리스본: 'right', 바르샤바: 'right', 코펜하겐: 'top', 빈: 'bottom', 마드리드: 'right', 스톡홀름: 'top' };
    const ch = newChart(box);
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, data: J.map((j) => j[0]) },
      grid: { left: fs * 4.2, right: fs * 2.4, top: fs * 2.6, bottom: fs * 3.4 },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 },
        formatter: (p) => (p.data && p.data.c ? `<b>${esc(p.data.c.name)}</b> · ${esc(p.data.c.country)}<br>나라 인구 중 ${p.data.c.share.toFixed(1)}% (2015) · 10년 변화 ${sg(p.data.c.od, 2)}%p` : '') },
      xAxis: Object.assign(AX(fs, '나라 인구 중 그 도시권의 비중 (2015, %)', fs * 2.1), { min: 0, max: 50, axisLabel: { fontSize: fs * 0.78, color: '#5B6576' } }),
      yAxis: Object.assign(AX(fs, '10년 변화 (%p)', fs * 2.4), { min: -6, max: 2 }),
      series: [
        ...J.map(([j, col]) => ({ name: j, type: 'scatter', symbolSize: fs * 0.8, itemStyle: { color: col, borderColor: '#fff', borderWidth: 1 },
          label: { show: true, fontSize: fs * 0.7, color: '#3E4A5E', formatter: (p) => (LAB[p.data.c.name] ? p.data.c.name : ''), position: 'right' },
          labelLayout: { hideOverlap: true },
          data: M.cities.filter((c) => judge(c.od) === j).map((c) => ({ value: [c.share, c.od], c,
            label: LAB[c.name] ? { position: LAB[c.name], fontWeight: c.name === '서울·인천' ? 700 : 400, color: c.name === '서울·인천' ? '#15213B' : '#3E4A5E' } : undefined,
            itemStyle: c.name === '서울·인천' ? { borderColor: '#15213B', borderWidth: 2.5 } : undefined })) })),
        { name: '띠', type: 'line', data: [], silent: true,
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ yAxis: -1 }, { yAxis: 1 }]] } },
      ],
    });
    return ch;
  }

  // 화면 가까이 오면 한 번 그리고, 칸 크기가 바뀌면 다시 맞춘다
  const INIT = { r1top: draw, r1how: drawHow, r1share: drawShare };
  const done = {};
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    const id = e.target.id;
    if (!e.isIntersecting || done[id]) return;
    try { done[id] = INIT[id](e.target); } catch (err) { console.error(id, err); }
  }), { rootMargin: '400px 0px' });
  Object.keys(INIT).forEach((id) => {
    const box = document.getElementById(id);
    if (!box || !(id === 'r1top' ? window.RQ1L : window.RQ1M)) return;
    io.observe(box);
    let t = 0;
    new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => done[id] && done[id].resize(), 80); }).observe(box);
  });
})();
