/* 스크롤 발표 페이지 이동: 위쪽 진행 막대, 목차 표시, 단락 단위 이동(→ ← PageDown PageUp), F 전체 화면.
   ↓ ↑ 와 Space, 마우스 휠은 브라우저 기본 스크롤 그대로다. */
(function () {
  const bar = document.getElementById('progress');
  const links = Array.from(document.querySelectorAll('#toc a'));
  const secs = links.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);
  const TOP = 76;

  function onScroll() {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = `${h > 0 ? (window.scrollY / h) * 100 : 0}%`;
    let cur = -1;
    secs.forEach((s, i) => { if (s.getBoundingClientRect().top - TOP - 40 <= 0) cur = i; });
    links.forEach((a, i) => a.classList.toggle('on', i === cur));
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // 단락(.stop) 단위 이동. 세 도시 단계(.step)는 화면 가운데에 오게 한다
  const stops = () => Array.from(document.querySelectorAll('.stop'));
  const target = (el) => {
    const r = el.getBoundingClientRect();
    if (el.classList.contains('step')) return window.scrollY + r.top + r.height / 2 - window.innerHeight / 2;
    return window.scrollY + r.top - TOP - 8;
  };
  function jump(dir) {
    const y = window.scrollY, list = stops().map(target);
    const next = dir > 0 ? list.find((t) => t > y + 12) : list.reverse().find((t) => t < y - 12);
    window.scrollTo({ top: next == null ? (dir > 0 ? document.documentElement.scrollHeight : 0) : Math.max(0, next), behavior: 'smooth' });
  }
  const typing = (e) => { const t = e.target; return t && (t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.tagName === 'TEXTAREA' || t.isContentEditable); };
  document.addEventListener('keydown', (e) => {
    if (typing(e) || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); jump(1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); jump(-1); }
    else if (e.key === 'f' || e.key === 'F') toggleFull();
  });
  function toggleFull() {
    if (!document.fullscreenElement) { if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen(); }
    else if (document.exitFullscreen) document.exitFullscreen();
  }
  document.getElementById('full').addEventListener('click', toggleFull);
})();
