/* index_v3.html 전용: 누르면서 설명하는 발표 화면.
   - 화면(.sc) 하나 = 설명 하나. 스크롤하면 화면 단위로 멈춘다.
   - 클릭 · → · Space · PageDown · Enter: 다음 강조(키워드 형광펜, 나타나는 칸). 화면의 강조가 끝나면 다음 화면.
   - ← · PageUp · Backspace: 이전. ↓ / ↑: 강조를 건너뛰고 다음 / 이전 화면. Home / End: 처음 / 끝.
   - N: 발표 메모 열고 닫기. F: 전체 화면.
   강조할 곳은 data-b="1", "2", ... 로 표시한다(mark는 형광펜, .fx는 나타남, .dm은 흐리다가 또렷해짐). */
(function () {
  const screens = Array.from(document.querySelectorAll('.sc'));
  if (!screens.length) return;
  const maxB = screens.map((s) => (s.dataset.beats ? +s.dataset.beats
    : Math.max(0, ...Array.from(s.querySelectorAll('[data-b]')).map((e) => +e.dataset.b || 0))));
  const hud = document.getElementById('hud'), bar = document.getElementById('progress');
  const navs = Array.from(document.querySelectorAll('#toc a'));
  let cur = -1, beat = 0, lockUntil = 0;

  function apply(i, b) {
    const s = screens[i];
    s.querySelectorAll('[data-b]').forEach((e) => {
      const n = +e.dataset.b;
      e.classList.toggle('on', n <= b);
      e.classList.toggle('cur', n === b);
    });
    s.dataset.beat = b;
    s.dispatchEvent(new CustomEvent('beat', { detail: b }));
    if (hud) {
      const dots = maxB[i] ? ' ' + Array.from({ length: maxB[i] + 1 }, (_, k) => `<i class="${k <= b ? 'on' : ''}"></i>`).join('') : '';
      hud.innerHTML = `<span>${i + 1} / ${screens.length}</span>${dots}`;
    }
  }
  function mark(i) {
    screens.forEach((s, k) => s.classList.toggle('cur', k === i));
    const sec = screens[i].dataset.sec;
    navs.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === '#' + sec));
    if (bar) bar.style.width = (screens.length > 1 ? (i / (screens.length - 1)) * 100 : 100) + '%';
  }
  function go(i, b, scroll = true) {
    i = Math.max(0, Math.min(screens.length - 1, i));
    b = Math.max(0, Math.min(maxB[i], b));
    const changed = i !== cur;
    cur = i; beat = b;
    if (changed) mark(i);
    apply(i, b);
    if (scroll && Math.abs(window.scrollY - screens[i].offsetTop) > 2) {
      lockUntil = performance.now() + 1100;
      window.scrollTo({ top: screens[i].offsetTop, behavior: 'smooth' });
    }
  }
  const next = () => (beat < maxB[cur] ? go(cur, beat + 1, false) : go(cur + 1, 0));
  const prev = () => (beat > 0 ? go(cur, beat - 1, false) : go(cur - 1, maxB[Math.max(0, cur - 1)]));

  // 지금 보이는 화면(스크롤 위치에서 가장 가까운 화면)
  function nearest() {
    const y = window.scrollY + window.innerHeight * 0.4;
    let best = 0;
    screens.forEach((s, k) => { if (s.offsetTop <= y) best = k; });
    return best;
  }
  let st = 0;
  window.addEventListener('scroll', () => {
    clearTimeout(st);
    st = setTimeout(() => {
      if (performance.now() < lockUntil) return;
      const i = nearest();
      if (i !== cur) go(i, i > cur ? 0 : maxB[i], false);
    }, 140);
  }, { passive: true });

  // 휠 · 터치패드: 한 번 굴리면 한 화면(지도가 휠을 쓰는 중이면 지도에 맡김)
  let wLock = 0, wAcc = 0;
  window.addEventListener('wheel', (e) => {
    if (e.defaultPrevented || e.ctrlKey) return;
    if (e.target.closest && e.target.closest('.note, .scrollable')) return;
    e.preventDefault();
    const now = performance.now();
    if (now < wLock) { wLock = Math.max(wLock, now + 180); return; }
    wAcc += e.deltaY;
    if (Math.abs(wAcc) < 40) return;
    const dir = wAcc > 0 ? 1 : -1;
    wAcc = 0; wLock = now + 650;
    if (dir > 0) go(cur + 1, 0); else go(cur - 1, maxB[Math.max(0, cur - 1)]);
  }, { passive: false });

  // 클릭으로 진행(지도 · 그래프 · 단추 · 링크 · 펼침 칸은 제외)
  const SKIP = 'a, button, input, select, textarea, summary, details, label, .ix-map, .chart, .leaflet-container, canvas, .seg, .noclick, .topbar, .note, .blank';
  document.addEventListener('click', (e) => {
    if (e.button !== 0 || e.target.closest(SKIP)) return;
    const sel = window.getSelection && String(window.getSelection());
    if (sel && sel.trim()) return;
    next();
  });

  function full() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
    else document.exitFullscreen && document.exitFullscreen();
  }
  const fb = document.getElementById('full');
  if (fb) fb.addEventListener('click', full);
  const nb = document.getElementById('notebtn');
  if (nb) nb.addEventListener('click', () => document.body.classList.toggle('notes'));

  document.addEventListener('keydown', (e) => {
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key;
    if (k === 'ArrowRight' || k === 'PageDown' || k === ' ' || k === 'Enter') { e.preventDefault(); next(); }
    else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'Backspace') { e.preventDefault(); prev(); }
    else if (k === 'ArrowDown') { e.preventDefault(); go(cur + 1, 0); }
    else if (k === 'ArrowUp') { e.preventDefault(); go(cur - 1, 0); }
    else if (k === 'Home') { e.preventDefault(); go(0, 0); }
    else if (k === 'End') { e.preventDefault(); go(screens.length - 1, 0); }
    else if (k === 'f' || k === 'F') full();
    else if (k === 'n' || k === 'N') document.body.classList.toggle('notes');
  });

  // 목차: 그 장의 첫 화면으로
  navs.forEach((a) => a.addEventListener('click', (e) => {
    const id = a.getAttribute('href').slice(1);
    const i = screens.findIndex((s) => s.dataset.sec === id);
    if (i >= 0) { e.preventDefault(); go(i, 0); }
  }));

  // 창 크기가 바뀌면 지금 화면에 다시 맞춘다
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { lockUntil = performance.now() + 400; window.scrollTo({ top: screens[cur].offsetTop }); }, 200); });

  // 화면별 동작: 세 도시 지도 · 3D 그림
  const story = document.getElementById('s-story');
  if (story) story.addEventListener('beat', (e) => {
    const b = e.detail;
    story.querySelectorAll('.step').forEach((s, k) => s.classList.toggle('on', k === b));
    story.querySelectorAll('.stepnav li').forEach((s, k) => { s.classList.toggle('on', k === b); s.classList.toggle('done', k < b); });
    window.STORY_IDX = b;
    if (window.STORY_SHOW) window.STORY_SHOW(b);
  });
  const s3 = document.getElementById('s-3d');
  if (s3) s3.addEventListener('beat', (e) => { if (window.YT3D) window.YT3D.set(e.detail); });

  const h = location.hash && document.getElementById(location.hash.slice(1));
  const start = h ? Math.max(0, screens.indexOf(h.closest('.sc'))) : nearest();
  go(start, 0, !!h);
  window.PRESENT = { go, next, prev, get cur() { return cur; }, get beat() { return beat; }, maxB };
})();
