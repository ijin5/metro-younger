/* 10분 발표용 판 전용. present.js보다 먼저 불러온다.
   present.js는 화면이 바뀌거나 단계가 바뀔 때마다 그 화면(.sc)에 'beat' 이벤트를 보낸다. 여기서는 그 이벤트를 받아
   - 화면에 들어올 때 한 번: 숫자가 올라가고, 그래프의 점이 움직이거나 차례로 나타난다
   - 7쪽(106곳 지도): 한 번 더 누르면 동아시아로 확대, 이전으로 돌아오면 전체
   - 13쪽(세 도시 입체 그림): 들어오면 10년 뒤 높이로, 누를 때마다 도쿄 → 서울 → 런던 순으로 한 도시만 밝아진다
   글자와 선이 그려지는 효과는 css/talk10.css(.sc.cur …)에 있다. */
(function () {
  const WAIT = 420;   // 화면이 스크롤되어 들어오는 동안 기다리는 시간(ms)
  const GRAY = '#9AA5B8', JUDGE = ['젊어짐', '유지', '늙어짐'];
  let cur = null;     // 지금 화면
  const here = (s) => cur === s;

  /* ---------- 숫자가 0에서 올라간다 ---------- */
  function countUp(s) {
    s.querySelectorAll('[data-count]').forEach((el) => {
      const to = +el.dataset.count, t0 = performance.now() + WAIT, dur = 800;
      el.textContent = '0';
      // 탭이 가려져 그리기가 멈춰도 틀린 숫자가 남지 않게 끝 값을 한 번 더 적는다
      setTimeout(() => { el.textContent = String(to); }, WAIT + dur + 150);
      (function step() {
        if (!here(s)) { el.textContent = String(to); return; }
        // 그리기 시각이 아니라 실제 시각으로 센다(그리기가 밀려도 끝 값을 지나치지 않게)
        const k = Math.max(0, Math.min(1, (performance.now() - t0) / dur)), e = 1 - Math.pow(1 - k, 3);
        if (k < 1) { el.textContent = String(Math.round(to * e)); requestAnimationFrame(step); } else el.textContent = String(to);
      })();
    });
  }

  /* ---------- 그래프: 그려진 뒤에 값을 처음 자리로 돌렸다가 제자리로 움직인다 ---------- */
  function withChart(id, s, fn, left = 40) {
    const box = document.getElementById(id);
    const ch = box && window.echarts && window.echarts.getInstanceByDom(box);
    if (ch) { if (!ch.__real) ch.__real = ch.getOption().series.map((x) => ({ name: x.name, type: x.type, data: x.data, itemStyle: x.itemStyle })); fn(ch, ch.__real); }
    else if (left > 0) setTimeout(() => here(s) && withChart(id, s, fn, left - 1), 100);
  }
  const back = (ch, real, extra) => ch.setOption(Object.assign({ animation: true, series: real.map((r) => ({ data: r.data, itemStyle: r.itemStyle })) }, extra));

  // 점이 0에서 출발해 값으로 간다. 판정 색이 있는 계열은 회색에서 제 색으로 바뀐다
  function fromZero(id, s) {
    withChart(id, s, (ch, real) => {
      ch.setOption({ animation: false, series: real.map((r) => {
        if (r.type === 'custom') return { data: [] };
        if (r.type !== 'scatter' || !r.data.length) return {};
        const data = r.data.map((d) => (d && d.value ? Object.assign({}, d, { value: [0, d.value[1]] }) : 0));
        return JUDGE.includes(r.name) ? { data, itemStyle: Object.assign({}, r.itemStyle, { color: GRAY }) } : { data };
      }) });
      setTimeout(() => { if (ch.isDisposed()) return; back(ch, real, { animationDurationUpdate: 1100, animationEasingUpdate: 'cubicInOut' }); }, WAIT);
    });
  }
  // 계열이 차례로 나타난다
  function oneByOne(id, s, gap) {
    withChart(id, s, (ch, real) => {
      ch.setOption({ animation: false, series: real.map((r) => (r.type === 'scatter' && r.data.length ? { data: [] } : {})) });
      setTimeout(() => {
        if (ch.isDisposed()) return;
        let k = 0;
        ch.setOption({ animation: true, series: real.map((r) => (r.type === 'scatter' && r.data.length
          ? { data: r.data, animationDuration: 450, animationDelay: gap * k++ } : {})) });
      }, WAIT);
    });
  }
  const ENTER = {
    'rq1-top': (s) => fromZero('r1top', s),
    'rq1-how': (s) => fromZero('r1how', s),
    'rq2-types': (s) => oneByOne('r2types', s, 450),
    'rq2-first': (s) => oneByOne('r2first', s, 500),
    link: (s) => oneByOne('q12', s, 320),
  };

  /* ---------- 7쪽: 동아시아 확대 ---------- */
  let want = '전체';
  function region(sc, left) {
    const b = Array.from(sc.querySelectorAll('.mapbtns button')).find((x) => x.textContent === want);
    if (b) { if (b.getAttribute('aria-pressed') !== 'true') b.click(); } else if (left > 0) setTimeout(() => region(sc, left - 1), 200);
  }

  /* ---------- 13쪽: 세 도시 입체 그림 ----------
     누를 때마다 한 도시만 밝아진다(1 도쿄, 2 서울, 3 런던). 시점은 세 도시가 모두 보이는 채로 둔다.
     아래 글 칸도 같은 도시만 밝게 둔다(css/talk10.css의 #cities-3d[data-focus]). */
  let t3 = 0;
  function solid(b, entered, s) {
    s.dataset.focus = b >= 1 ? String(b) : '';
    if (!window.YT3D) return;
    clearTimeout(t3);
    if (b === 0) {
      if (entered) { window.YT3D.set(0); t3 = setTimeout(() => window.YT3D.set(1), WAIT + 700); } else window.YT3D.set(1);
    } else window.YT3D.set(2 + Math.min(3, b), true);   // 3 도쿄 · 4 서울 · 5 런던, 시점은 옮기지 않는다
  }

  document.querySelectorAll('.sc').forEach((s) => s.addEventListener('beat', (e) => {
    const entered = cur !== s;
    cur = s;
    if (entered) { countUp(s); if (ENTER[s.id]) ENTER[s.id](s); }
    if (s.id === 'rq1-map') { want = e.detail >= 1 ? '동아시아' : '전체'; region(s, 20); }
    if (s.id === 'cities-3d') solid(e.detail, entered, s);
  }));
})();
