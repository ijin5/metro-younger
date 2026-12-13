/* 질문 1 · 나라별 가장 큰 도시(전체판 18곳, 10분 발표용 판 23곳. 시·군 방식 단위, 시 경계).
   자료 window.RQ1S(data/rq1_largest_sigun.js, analysis/q1_largest_sigun.py가 만든다).
   그림 칸 id(r1top, r1how, r1share)와 색, 축 모양은 js/rq1_largest.js(OECD 도시권 판)와 같게 두었다. 두 파일을 한 쪽에 같이 싣지 않는다. */
(function () {
  if (!window.echarts || !window.RQ1S) return;
  const FONT = "'Noto Sans KR','Malgun Gothic',sans-serif";
  const FS = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 18;
  const sg = (v, d = 1) => (v == null || isNaN(v) ? '–' : (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const COL = { 젊어짐: '#2166ac', 유지: '#9AA5B8', 늙어짐: '#b2182b' };
  const REST = '#7A8597';
  // 6쪽(나이대별 증가율) 그림에서 판정 묶음을 가르는 바탕색과 이름표 색
  const BAND = { 젊어짐: 'rgba(33,102,172,0.09)', 유지: 'rgba(154,165,184,0.10)', 늙어짐: 'rgba(178,24,43,0.08)' };
  const BANDTXT = { 젊어짐: '#2166ac', 유지: '#5B6576', 늙어짐: '#b2182b' };
  const JUDGES = ['젊어짐', '유지', '늙어짐'];
  // 위에서부터 가장 많이 젊어진 곳(값이 작은 곳). 세 그림이 같은 순서를 쓴다
  const ORDER = () => window.RQ1S.cities.slice().sort((a, b) => b.od - a.od);
  // 시·군 크기의 기초 단위로 잰 나라는 이름 앞에 ●
  const cat = (c) => `${c.comparable ? '● ' : ''}${c.name} · ${c.country}`;
  const newChart = (box) => echarts.init(box, null, { renderer: 'canvas', devicePixelRatio: Math.max(2, window.devicePixelRatio || 1) });
  const AX = (fs, name, gap) => ({ type: 'value', name, nameLocation: 'middle', nameGap: gap,
    nameTextStyle: { fontSize: fs * 0.82, color: '#15213B', fontWeight: 700 },
    axisLabel: { fontSize: fs * 0.78, color: '#5B6576', formatter: (v) => sg(v, 0) }, splitLine: { lineStyle: { color: '#EEF1F5' } },
    axisLine: { onZero: false, lineStyle: { color: '#9AA5B8' } } });
  // 10분 발표용 판에서만 data/rq1_allunits.js를 불러온다. 그때만 ×(다른 시·군 전체의 중앙값), 다섯 줄마다 긋는 가로선, 두 점을 잇는 선을 그린다
  const ALL = window.RQ1ALL ? window.RQ1ALL.rows : null;
  const X_PATH = 'path://M2,0L10,8L18,0L20,2L12,10L20,18L18,20L10,12L2,20L0,18L8,10L0,2Z';
  // 위에서부터 다섯 줄마다 가로선(눈으로 줄을 따라가기 쉽게). 범주 축은 아래에서 위로 세므로 위에서 센 줄 수로 바꾼다
  const every5 = (n) => ({ show: true, interval: (i) => i > 0 && i < n && (n - i) % 5 === 0, lineStyle: { color: '#AEB7C4', width: 1.2 } });
  const YCAT = (fs, C) => Object.assign({ type: 'category', data: C.map(cat), axisTick: { show: false }, axisLine: { lineStyle: { color: '#9AA5B8' } },
    axisLabel: { fontSize: fs * 0.72, color: '#3E4A5E' } }, ALL ? { splitLine: every5(C.length) } : {});

  /* 10년 변화(찬 점)와 같은 나라 다른 100만 도시 평균(빈 원) */
  function drawTop(box) {
    const fs = FS(), C = ORDER();
    const ch = newChart(box);
    const tip = (c) => `<b>${esc(c.name)}</b> · ${esc(c.country)} (${esc(c.period)})<br>`
      + `노년부양비 ${c.cityOADR[0].toFixed(1)} → ${c.cityOADR[1].toFixed(1)} (나라 ${c.natOADR[0].toFixed(1)} → ${c.natOADR[1].toFixed(1)})<br>`
      + `격차 ${sg(c.o0, 2)} → ${sg(c.o1, 2)}%p · 10년 변화 <b>${sg(c.od, 2)}%p</b> (${esc(c.judge)})`
      + (c.rest_mean_od != null ? `<br>같은 나라 다른 100만 도시 ${c.n_big_others}곳 평균 ${sg(c.rest_mean_od, 2)}%p` : '<br>그 나라에 다른 100만 도시 없음')
      + (ALL && ALL[c.country] ? `<br>다른 시·군 ${ALL[c.country].n.toLocaleString()}곳의 중앙값 ${sg(ALL[c.country].med, 2)}%p` : '')
      + `<br>단위: ${esc(c.unit_kind)}`;
    const med = (c) => (ALL && ALL[c.country] ? ALL[c.country].med : null);
    const ALLNAME = '다른 시·군 전체의 중앙값';
    // 한 줄에 놓인 값(가장 큰 도시, 다른 100만 도시 평균, 다른 시·군 중앙값)의 양 끝을 잇는다
    const span = (c) => { const v = [c.od, c.rest_mean_od, med(c)].filter((x) => x != null); return v.length > 1 ? [Math.min(...v), Math.max(...v)] : null; };
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' },
        data: [...JUDGES, '같은 나라 다른 100만 도시 평균', ...(ALL ? [ALLNAME] : [])] },
      grid: { left: fs * 0.6, right: fs * 1.4, top: fs * 2.4, bottom: fs * 3.2, containLabel: true },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 }, formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: Object.assign(AX(fs, '10년 변화 (도시 − 나라 노년부양비 격차, %p)', fs * 2.1), { min: -8, max: ALL ? 10 : 4, interval: 2 }),
      yAxis: YCAT(fs, C),
      series: [
        { name: '잇는 선', type: 'custom', silent: true, z: 1,
          renderItem: (params, api) => {
            const a = api.coord([api.value(0), api.value(2)]), b = api.coord([api.value(1), api.value(2)]);
            return { type: 'line', shape: { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, style: { stroke: '#C9D0DB', lineWidth: 2 } };
          },
          data: ALL ? C.map((c, i) => (span(c) ? [...span(c), i] : null)).filter(Boolean)
            : C.map((c, i) => (c.rest_mean_od != null ? [c.od, c.rest_mean_od, i] : null)).filter(Boolean) },
        { name: '같은 나라 다른 100만 도시 평균', type: 'scatter', z: 2, symbol: 'emptyCircle', symbolSize: fs * 0.62,
          itemStyle: { color: REST, borderColor: REST, borderWidth: 2 },
          data: C.map((c, i) => (c.rest_mean_od != null ? { value: [c.rest_mean_od, i], c } : null)).filter(Boolean) },
        ...(ALL ? [{ name: ALLNAME, type: 'scatter', z: 2, symbol: X_PATH, symbolSize: fs * 0.68, itemStyle: { color: '#8A94A8' },
          data: C.map((c, i) => (med(c) != null ? { value: [med(c), i], c } : null)).filter(Boolean) }] : []),
        ...JUDGES.map((j) => ({ name: j, type: 'scatter', z: 3, symbolSize: fs * 0.78,
          itemStyle: { color: COL[j], borderColor: '#fff', borderWidth: 1 },
          data: C.map((c, i) => (c.judge === j ? { value: [c.od, i], c } : null)).filter(Boolean) })),
        { name: '띠', type: 'line', data: [], silent: true,
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ xAxis: -1 }, { xAxis: 1 }]] },
          markLine: { silent: true, symbol: 'none', label: { show: false }, lineStyle: { color: '#9AA5B8', type: 'dashed' }, data: [{ xAxis: 0 }] } },
      ],
    });
    return ch;
  }

  /* 나이대별 인구 증가율 − 나라의 증가율(나라마다 10년) */
  function drawHow(box) {
    const fs = FS(), C = ORDER();
    const S = [['15~64세', 'w', '#2166ac', 'circle', 0.82], ['65세 이상', 'e', '#d6604d', 'diamond', 0.9], ['0~14세', 'k', '#9AA5B8', 'triangle', 0.66]];
    const ch = newChart(box);
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, data: S.map((s) => s[0]) },
      grid: { left: fs * 0.6, right: fs * 1.4, top: fs * 2.4, bottom: fs * 3.2, containLabel: true },
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, confine: true, textStyle: { fontSize: fs * 0.8 },
        formatter: (ps) => { const c = C[ps[0].dataIndex]; return `<b>${esc(c.name)}</b> · ${esc(c.country)} (${esc(c.period)}, 나라 대비)<br>`
          + `15~64세 ${sg(c.w)}%p · 65세 이상 ${sg(c.e)}%p · 0~14세 ${sg(c.k)}%p<br>격차의 10년 변화 ${sg(c.od, 2)}%p (${esc(c.judge)})`; } },
      xAxis: Object.assign(AX(fs, '인구 증가율 − 나라의 증가율 (10년, %p)', fs * 2.1), { min: -20, max: 24, interval: 4 }),
      // 10분 발표용 판: 다섯 줄마다 긋는 선 대신 판정 묶음(젊어짐 · 유지 · 늙어짐)을 바탕색으로 보인다
      yAxis: Object.assign(YCAT(fs, C), ALL ? { splitLine: { show: false } } : {}),
      series: [
        ...(ALL ? [{ name: '판정 묶음', type: 'scatter', data: [], silent: true,
          markArea: { silent: true, animation: false, data: JUDGES.map((j) => {
            const g = C.filter((c) => c.judge === j);
            return g.length ? [{ yAxis: cat(g[g.length - 1]), itemStyle: { color: BAND[j] },
              label: { show: true, position: 'insideTopRight', distance: fs * 0.35, formatter: `${j} ${g.length}곳`, fontSize: fs * 0.76, fontWeight: 700, color: BANDTXT[j] } },
            { yAxis: cat(g[0]) }] : null;
          }).filter(Boolean) } }] : []),
        ...(ALL ? [{ name: '잇는 선', type: 'custom', silent: true, z: 0,
          renderItem: (params, api) => {
            const a = api.coord([api.value(0), api.value(2)]), b = api.coord([api.value(1), api.value(2)]);
            return { type: 'line', shape: { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, style: { stroke: '#C9D0DB', lineWidth: 2 } };
          },
          data: C.map((c, i) => [c.w, c.e, i]) }] : []),
        ...S.map(([n, k, col, sym, sz], j) => ({ name: n, type: 'scatter', z: 3 - j, symbol: sym, symbolSize: fs * sz,
          itemStyle: { color: col, borderColor: '#fff', borderWidth: 1, opacity: k === 'k' ? 0.85 : 1 },
          data: C.map((c) => c[k]) })),
        { name: '0', type: 'line', data: [], silent: true,
          markLine: { silent: true, symbol: 'none', label: { show: false }, lineStyle: { color: '#9AA5B8', type: 'dashed' }, data: [{ xAxis: 0 }] } },
      ],
    });
    return ch;
  }

  /* 나라 인구 중 비중과 10년 변화 */
  function drawShare(box) {
    const fs = FS(), C = window.RQ1S.cities;
    const POS = { 서울: 'right', 도쿄도: 'right', 바르샤바: 'right', '그레이터 시드니': 'top', '그레이터 런던': 'bottom', 이스탄불: 'bottom', 뉴욕시: 'right',
      방콕: 'right', 멕시코시티: 'top', 뭄바이: 'top', 파리: 'bottom', 토론토: 'right', 베를린: 'left', 마드리드: 'right', '로마(도)': 'bottom',
      '마닐라 수도권': 'right', 요하네스버그: 'top', 부에노스아이레스시: 'bottom',
      // 10분 발표용 판은 도시 이름만 쓴다
      도쿄: 'right', 시드니: 'top', 런던: 'bottom', 뉴욕: 'right', 로마: 'bottom', 마닐라: 'right', 부에노스아이레스: 'bottom' };
    const ch = newChart(box);
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, data: JUDGES },
      grid: { left: fs * 4.2, right: fs * 2.4, top: fs * 2.6, bottom: fs * 3.4 },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 },
        formatter: (p) => (p.data && p.data.c ? `<b>${esc(p.data.c.name)}</b> · ${esc(p.data.c.country)}<br>나라 인구 중 ${p.data.c.share.toFixed(1)}% (${esc(p.data.c.period.slice(0, 4))}) · 10년 변화 ${sg(p.data.c.od, 2)}%p` : '') },
      xAxis: Object.assign(AX(fs, '나라 인구 중 그 도시의 비중 (처음 해, %)', fs * 2.1), { min: 0, max: 25, interval: 5, axisLabel: { fontSize: fs * 0.78, color: '#5B6576' } }),
      yAxis: Object.assign(AX(fs, '10년 변화 (%p)', fs * 2.4), { min: -8, max: 4, interval: 2 }),
      series: [
        ...JUDGES.map((j) => ({ name: j, type: 'scatter', symbolSize: fs * 0.8, itemStyle: { color: COL[j], borderColor: '#fff', borderWidth: 1 },
          label: { show: true, fontSize: fs * 0.66, color: '#3E4A5E', formatter: (p) => p.data.c.name.replace('그레이터 ', '').replace(' 수도권', '').replace('(도)', '') },
          labelLayout: { hideOverlap: true },
          data: C.filter((c) => c.judge === j).map((c) => ({ value: [c.share, c.od], c,
            label: { position: POS[c.name] || 'right', fontWeight: c.name === '서울' ? 700 : 400, color: c.name === '서울' ? '#15213B' : '#3E4A5E' },
            itemStyle: c.name === '서울' ? { borderColor: '#15213B', borderWidth: 2.5 } : undefined })) })),
        { name: '띠', type: 'line', data: [], silent: true,
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ yAxis: -1 }, { yAxis: 1 }]] } },
      ],
    });
    return ch;
  }

  /* 견주어 보기: 도시 하나(찬 점)와 같은 도시의 OECD 통근권(빈 마름모), 두 값이 모두 있는 곳만 */
  function drawCmp(box) {
    const fs = FS(), C = ORDER().filter((c) => c.fua_od != null);
    const ch = newChart(box);
    const tip = (c) => `<b>${esc(c.name)}</b> · ${esc(c.country)}<br>도시 하나 ${sg(c.od, 2)}%p (${esc(c.judge)}, ${esc(c.period)})`
      + `<br>통근권 ${esc(c.fua_name)} ${sg(c.fua_od, 2)}%p (${esc(c.fua_judge)})`;
    ch.setOption({
      animation: false, textStyle: { fontFamily: FONT },
      legend: { top: 4, right: 12, itemWidth: 14, itemHeight: 14, textStyle: { fontSize: fs * 0.8, color: '#3E4A5E' }, data: [...JUDGES, '같은 도시의 통근권'] },
      grid: { left: fs * 0.6, right: fs * 1.4, top: fs * 2.4, bottom: fs * 3.2, containLabel: true },
      tooltip: { trigger: 'item', confine: true, textStyle: { fontSize: fs * 0.8 }, formatter: (p) => (p.data && p.data.c ? tip(p.data.c) : '') },
      xAxis: Object.assign(AX(fs, '10년 변화 (노년부양비 격차, %p)', fs * 2.1), { min: -8, max: 4, interval: 2 }),
      yAxis: YCAT(fs, C),
      series: [
        { name: '잇는 선', type: 'custom', silent: true, z: 1,
          renderItem: (params, api) => {
            const a = api.coord([api.value(0), api.value(2)]), b = api.coord([api.value(1), api.value(2)]);
            return { type: 'line', shape: { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, style: { stroke: '#C9D0DB', lineWidth: 2 } };
          },
          data: C.map((c, i) => [c.od, c.fua_od, i]) },
        { name: '같은 도시의 통근권', type: 'scatter', z: 2, symbol: 'emptyDiamond', symbolSize: fs * 0.78,
          itemStyle: { color: REST, borderColor: REST, borderWidth: 2 },
          data: C.map((c, i) => ({ value: [c.fua_od, i], c })) },
        ...JUDGES.map((j) => ({ name: j, type: 'scatter', z: 3, symbolSize: fs * 0.78,
          itemStyle: { color: COL[j], borderColor: '#fff', borderWidth: 1 },
          data: C.map((c, i) => (c.judge === j ? { value: [c.od, i], c } : null)).filter(Boolean) })),
        { name: '띠', type: 'line', data: [], silent: true,
          markArea: { silent: true, itemStyle: { color: 'rgba(154,165,184,0.14)' }, data: [[{ xAxis: -1 }, { xAxis: 1 }]] },
          markLine: { silent: true, symbol: 'none', label: { show: false }, lineStyle: { color: '#9AA5B8', type: 'dashed' }, data: [{ xAxis: 0 }] } },
      ],
    });
    return ch;
  }

  // 화면 가까이 오면 한 번 그리고, 칸 크기가 바뀌면 다시 맞춘다
  const INIT = { r1top: drawTop, r1how: drawHow, r1share: drawShare, r1cmp: drawCmp };
  const done = {};
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    const id = e.target.id;
    if (!e.isIntersecting || done[id]) return;
    try { done[id] = INIT[id](e.target); } catch (err) { console.error(id, err); }
  }), { rootMargin: '400px 0px' });
  Object.keys(INIT).forEach((id) => {
    const box = document.getElementById(id);
    if (!box) return;
    io.observe(box);
    let t = 0;
    new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => done[id] && done[id].resize(), 80); }).observe(box);
  });
})();
