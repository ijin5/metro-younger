/* index_v3.html 전용: 도쿄 · 서울 · 런던의 '젊음'을 입체로 보여 주는 그림.
   - 단의 높이 = 나라보다 몇 세 젊은가(띠 평균연령 − 나라 평균연령의 부호를 바꾼 값). data/rq2_bands.js의 age
   - 점 하나 ≈ 1만 명: 파랑 = 도심으로 든 20대(순유입), 주황 = 도심을 떠난 30대(순유출)와 그 행선지. data/rq2_bands.js의 flow
   - window.YT3D.set(b)로 발표 단계(b)를 바꾼다. 0 처음 해 → 1 10년 뒤 → 2 20대 → 3 도쿄 → 4 서울 → 5 런던 → 6 셋 함께
   - window.YT3D.set(b, true)는 3~5단계에서 시점을 옮기지 않는다. 세 도시가 모두 보이는 채로 한 도시만 밝아진다(10분 발표용 판) */
(function () {
  const el = document.getElementById('yt3d');
  if (!el || !window.BANDS) return;
  const B = window.BANDS;
  const ORDER = [['도쿄', 'tk', '#2F6FE0'], ['서울', 'se', '#C2410C'], ['런던', 'ld', '#2B8A3E']];
  const RINGS = [['0~15km', 0, 15, '도심'], ['15~30km', 15, 30, '15~30km'], ['30~60km', 30, 60, '30~60km']];
  const HS = 10;         // 1세 = 10 단위 높이
  const GAP = 182;       // 도시 사이 간격(그림 단위 = km)
  const PER = 1e4;       // 점 하나 = 1만 명

  let pending = 0, api = null;
  let pendingWide = false;
  window.YT3D = { set(b, wide) { pending = b; pendingWide = !!wide; if (api) api.set(b, wide); } };

  function webglOK() {
    try { const c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl') || c.getContext('experimental-webgl'))); } catch (e) { return false; }
  }

  function init() {
    if (!window.THREE || !webglOK()) {
      el.innerHTML = '<p class="nogl">이 브라우저에서는 3D 그림을 그릴 수 없습니다(WebGL이 꺼져 있음). 크롬이나 엣지에서 열어 주세요.</p>';
      return;
    }
    const T = THREE;
    const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    el.insertBefore(renderer.domElement, el.firstChild);
    const lab = document.createElement('div'); lab.className = 'l3'; el.insertBefore(lab, renderer.domElement.nextSibling);
    const yr = document.createElement('div'); yr.className = 'yr'; el.appendChild(yr);

    const scene = new T.Scene();
    const camera = new T.PerspectiveCamera(30, 2, 1, 4000);
    scene.add(new T.HemisphereLight(0xffffff, 0x8c97aa, 0.72));
    const sun = new T.DirectionalLight(0xffffff, 0.62); sun.position.set(-140, 260, 200); scene.add(sun);

    const controls = new T.OrbitControls(camera, renderer.domElement);
    controls.enablePan = false; controls.enableZoom = false; controls.rotateSpeed = 0.6;
    controls.minPolarAngle = 0.25; controls.maxPolarAngle = 1.35;

    // 색: 나라보다 젊을수록 진한 파랑, 나라보다 늙었으면 옅은 주황
    const BLUES = ['#e4edf6', '#b5d4ea', '#6fb0d8', '#3283c0', '#0d559c'].map((c) => new T.Color(c));
    const OLD = new T.Color('#f4c3a8');
    function youthColor(d, out) {
      if (d >= 0) return out.copy(OLD);
      const x = Math.min(1, -d / 4.8) * (BLUES.length - 1), i = Math.min(BLUES.length - 2, Math.floor(x));
      return out.copy(BLUES[i]).lerp(BLUES[i + 1], x - i);
    }
    const hOf = (d) => Math.max(0.6, -d * HS);

    function loop(r, y, mat, n = 120) {
      const pts = [];
      for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2; pts.push(new T.Vector3(r * Math.cos(a), y, r * Math.sin(a))); }
      const l = new T.Line(new T.BufferGeometry().setFromPoints(pts), mat);
      if (mat.isLineDashedMaterial) l.computeLineDistances();
      return l;
    }
    function annulus(r0, r1, depth) {
      const s = new T.Shape(); s.absarc(0, 0, r1, 0, Math.PI * 2, false);
      if (r0 > 0) { const h = new T.Path(); h.absarc(0, 0, r0, 0, Math.PI * 2, true); s.holes.push(h); }
      const g = new T.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 90 });
      g.rotateX(-Math.PI / 2);   // 쌓는 방향을 위(+y)로
      return g;
    }

    const lineMat = new T.LineBasicMaterial({ color: 0x15213b, transparent: true, opacity: 0.55 });
    const cities = ORDER.map(([id, cls, col], ci) => {
      const c = B[id], x = (ci - 1) * GAP;
      const g = new T.Group(); g.position.x = x; scene.add(g);
      // 바닥(나라 평균) 판과 60km 밖 띠
      const floorMat = new T.MeshStandardMaterial({ color: 0xe9edf3, roughness: 1, transparent: true, opacity: 1 });
      const floor = new T.Mesh(annulus(0, 60, 0.3), floorMat); floor.position.y = -0.3; g.add(floor);
      const outMat = new T.MeshStandardMaterial({ color: 0xd9dee7, roughness: 1, transparent: true, opacity: 0.9 });
      const outer = new T.Mesh(annulus(60, 82, 0.3), outMat); outer.position.y = -0.3; g.add(outer);
      g.add(loop(82, 0.02, new T.LineDashedMaterial({ color: 0x9aa5b8, dashSize: 3, gapSize: 3 })));
      const rings = RINGS.map(([k, r0, r1, name]) => {
        const a = c.age[k];
        const mat = new T.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 1 });
        const grp = new T.Group(); grp.add(new T.Mesh(annulus(r0, r1, 1), mat));
        if (r0 > 0) grp.add(loop(r0, 1.002, lineMat)); grp.add(loop(r1, 1.002, lineMat));
        g.add(grp);
        // 처음 해 높이를 점선으로 남긴다
        const ghost = new T.Group();
        const gm = new T.LineDashedMaterial({ color: 0x15213b, dashSize: 2.2, gapSize: 2.2, transparent: true, opacity: 0 });
        if (r0 > 0) ghost.add(loop(r0, hOf(a.d0), gm)); ghost.add(loop(r1, hOf(a.d0), gm));
        g.add(ghost);
        return { k, r0, r1, name, d0: a.d0, d1: a.d1, d: a.d0, mat, grp, gm, col: new T.Color() };
      });
      // 점: 20대(도심으로), 30대(도심에서 행선지로)
      const f = c.flow, n20 = Math.round(f.net20 / PER), n30 = Math.round(-f.net30 / PER);
      const nIn = Math.min(n30, Math.round(f.received / PER)), nOut = n30 - nIn;
      const p15 = Math.max(0, c.coh['30대→40대']['15~30km']), p30 = Math.max(0, c.coh['30대→40대']['30~60km']);
      const n15 = p15 + p30 > 0 ? Math.round((nIn * p15) / (p15 + p30)) : 0, n3060 = nIn - n15;
      return { id, cls, col, x, c, g, rings, floorMat, outMat, n20, n30, nIn, nOut, n15, n3060, dim: 0 };
    });

    // 30대가 간 곳을 가리키는 화살표(끝 해 높이 기준)
    const h1 = (cy, r) => { for (const g of cy.rings) if (r >= g.r0 && r < g.r1) return hOf(g.d1); return 0; };
    cities.forEach((cy) => {
      cy.arrows = [];
      const kind = cy.nOut > cy.nIn ? 'out' : cy.n3060 > 2 * cy.n15 && cy.nIn > 8 ? 'outer' : 'stay';
      const spec = kind === 'out' ? { n: 5, r0: 13, r1: 106, lift: 16, rad: 1.1, ground: true }
        : kind === 'outer' ? { n: 5, r0: 13, r1: 46, lift: 16, rad: 1.1, ground: false }
        : { n: 3, r0: 13, r1: 33, lift: 10, rad: 0.6, ground: false };
      const mat = new T.MeshLambertMaterial({ color: 0xe8590c, transparent: true, opacity: 0, depthWrite: false });
      for (let k = 0; k < spec.n; k++) {
        const a = (k / spec.n) * Math.PI * 2 + 0.35;
        const from = new T.Vector3(spec.r0 * Math.sin(a), h1(cy, spec.r0) + 1, spec.r0 * Math.cos(a));
        const to = new T.Vector3(spec.r1 * Math.sin(a), spec.ground ? 1 : h1(cy, spec.r1) + 1.2, spec.r1 * Math.cos(a));
        const mid = from.clone().lerp(to, 0.5); mid.y = Math.max(from.y, to.y) + spec.lift;
        const curve = new T.QuadraticBezierCurve3(from, mid, to);
        const tube = new T.Mesh(new T.TubeGeometry(curve, 40, spec.rad, 8, false), mat);
        const head = new T.Mesh(new T.ConeGeometry(spec.rad * 2.8, spec.rad * 7, 14), mat);
        const tan = curve.getTangent(1).normalize();
        head.position.copy(to).addScaledVector(tan, -spec.rad * 2); head.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), tan);
        cy.g.add(tube, head);
      }
      cy.arrowMat = mat; cy.kind = kind;
    });

    // 점 만들기
    const rnd = (a, b) => a + Math.random() * (b - a);
    const parts = [];
    cities.forEach((cy, ci) => {
      for (let i = 0; i < cy.n20; i++) {
        const a = rnd(0, Math.PI * 2);
        parts.push({ ci, kind: 20, s: { r: rnd(66, 80), a, ground: true }, e: { r: rnd(0, 12), a: rnd(0, Math.PI * 2) }, arc: rnd(10, 22), off: Math.random() });
      }
      const add30 = (n, r0, r1, out) => {
        for (let i = 0; i < n; i++) {
          const a = rnd(0, Math.PI * 2);
          parts.push({ ci, kind: 30, s: { r: rnd(0, 11), a: rnd(0, Math.PI * 2) }, e: { r: rnd(r0, r1), a, ground: out }, arc: out ? rnd(18, 30) : rnd(8, 16), out, off: Math.random() });
        }
      };
      add30(cy.n15, 17, 28, false); add30(cy.n3060, 34, 57, false); add30(cy.nOut, 92, 112, true);
    });
    const sph = new T.SphereGeometry(1.55, 14, 10);
    const mk = (n, color) => {
      const m = new T.InstancedMesh(sph, new T.MeshStandardMaterial({ color, roughness: 0.4, emissive: color, emissiveIntensity: 0.25 }), Math.max(1, n));
      m.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(m); return m;
    };
    const P20 = parts.filter((p) => p.kind === 20), P30 = parts.filter((p) => p.kind === 30);
    const M20 = mk(P20.length, 0x1f5fd6), M30 = mk(P30.length, 0xe8590c);

    function topY(cy, r) {
      for (const g of cy.rings) if (r >= g.r0 && r < g.r1) return hOf(g.d);
      return 0;
    }

    // 글자(겹쳐 그리는 HTML)
    const labels = [];
    function addLabel(cls, html, pos) { const d = document.createElement('div'); d.className = 'lb ' + cls; d.innerHTML = html; lab.appendChild(d); labels.push({ d, pos }); return d; }
    const sg = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(2);
    cities.forEach((cy) => {
      cy.name = addLabel('city ' + cy.cls, `${cy.id}<span>${B[cy.id].type} · ${B[cy.id].t0}→${B[cy.id].t1}</span>`, () => [cy.x, 0, 93]);
      cy.rings.forEach((r, ri) => {
        const ang = [0, -0.95, 0.55][ri], rm = (r.r0 + r.r1) / 2;
        r.lab = addLabel('val', '', () => (ri === 0 ? [cy.x, hOf(r.d) + 5, 0] : [cy.x + rm * Math.sin(ang), hOf(r.d) + 1.5, rm * Math.cos(ang)]));
      });
      cy.outLab = addLabel('out', '60km 밖', () => [cy.x + 58, 0.5, 58]);
    });

    // 상태
    let st = { b: -1, end: false, on20: false, on30: [false, false, false], focus: -1, wide: false };
    const camFocus = () => (st.wide ? -1 : st.focus);   // 넓은 시점을 지키면 시점은 늘 세 도시 전체
    let t30 = [0, 0, 0], t20 = 0;  // 점이 켜진 시각
    let tw = null;
    function view(focus) {
      const w = el.clientWidth || 800, h = el.clientHeight || 450, asp = w / h;
      const vf = (camera.fov * Math.PI) / 180, hf = 2 * Math.atan(Math.tan(vf / 2) * asp);
      const elev = focus < 0 ? 0.74 : 0.8;
      const half = focus < 0 ? GAP + 90 : 112;
      const halfV = (focus < 0 ? 92 : 108) * Math.sin(elev) + 30 * Math.cos(elev);
      const tgt = new T.Vector3(focus < 0 ? 0 : cities[focus].x, focus < 0 ? 8 : 10, focus < 0 ? 20 : 18);
      const dist = Math.max(half / Math.tan(hf / 2), halfV / Math.tan(vf / 2)) * 1.06 + 30;
      const pos = new T.Vector3(tgt.x, tgt.y + dist * Math.sin(elev), tgt.z + dist * Math.cos(elev));
      return { pos, tgt };
    }
    function fly(focus, instant) {
      const v = view(focus);
      if (instant) { camera.position.copy(v.pos); controls.target.copy(v.tgt); controls.update(); tw = null; return; }
      tw = { p0: camera.position.clone(), t0: controls.target.clone(), p1: v.pos, t1: v.tgt, s: performance.now() };
    }
    function set(b, wide) {
      b = Math.max(0, Math.min(6, b | 0));
      const now = performance.now();
      const ns = {
        b, end: b >= 1, on20: b >= 2,
        on30: [b >= 3, b >= 4, b >= 5],
        focus: b === 3 ? 0 : b === 4 ? 1 : b === 5 ? 2 : -1, wide: !!wide,
      };
      if (ns.on20 && !st.on20) t20 = now;
      ns.on30.forEach((v, i) => { if (v && !st.on30[i]) t30[i] = now; });
      const first = st.b < 0;
      st = ns;
      fly(camFocus(), first);
      yr.innerHTML = st.end ? '<b>10년 뒤</b> · 점선 = 처음 해 높이' : '<b>처음 해</b> (도쿄 2013 · 서울 2015 · 런던 2012)';
    }

    // 크기
    function size() {
      const w = el.clientWidth, h = el.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      renderer.domElement.style.width = w + 'px'; renderer.domElement.style.height = h + 'px';
      camera.aspect = w / h; camera.updateProjectionMatrix();
      if (st.b >= 0) fly(camFocus(), true);
    }
    new ResizeObserver(size).observe(el);

    // 그리기
    const M = new T.Matrix4(), Q = new T.Quaternion(), S = new T.Vector3(), V = new T.Vector3(), V2 = new T.Vector3();
    const ease = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
    const PERIOD = 4600;
    function placeParticle(m, i, p, on, tOn, now) {
      const cy = cities[p.ci];
      if (!on) { M.compose(V.set(0, -999, 0), Q, S.set(0, 0, 0)); m.setMatrixAt(i, M); return; }
      const t = now - tOn - p.off * PERIOD * 0.7;
      if (t < 0) { M.compose(V.set(0, -999, 0), Q, S.set(0, 0, 0)); m.setMatrixAt(i, M); return; }
      const ph = (t % PERIOD) / PERIOD;
      const sx = cy.x + p.s.r * Math.cos(p.s.a), sz = p.s.r * Math.sin(p.s.a), sy = p.s.ground ? 1 : topY(cy, p.s.r) + 1.6;
      const ex = cy.x + p.e.r * Math.cos(p.e.a), ez = p.e.r * Math.sin(p.e.a), ey = p.e.ground ? 1 : topY(cy, p.e.r) + 1.6;
      let k, sc = 1;
      if (ph < 0.55) k = ease(ph / 0.55); else { k = 1; sc = ph < 0.82 ? 1 : Math.max(0, 1 - (ph - 0.82) / 0.18); }
      if (p.out && ph > 0.55) sc = Math.max(0, 1 - (ph - 0.55) / 0.2);
      if (ph < 0.06) sc = ph / 0.06;
      const dimmed = st.focus >= 0 && st.focus !== p.ci;
      if (dimmed) sc *= 0.0;
      V.set(sx + (ex - sx) * k, sy + (ey - sy) * k + p.arc * Math.sin(Math.PI * k), sz + (ez - sz) * k);
      M.compose(V, Q, S.set(sc, sc, sc)); m.setMatrixAt(i, M);
    }
    let running = false, last = 0;
    function frame(now) {
      if (!running) return;
      requestAnimationFrame(frame);
      if (tw) {
        const k = Math.min(1, (now - tw.s) / 1100), e = ease(k);
        camera.position.lerpVectors(tw.p0, tw.p1, e); controls.target.lerpVectors(tw.t0, tw.t1, e);
        if (k >= 1) tw = null;
      }
      controls.update();
      cities.forEach((cy, ci) => {
        const dim = st.focus >= 0 && st.focus !== ci ? 1 : 0;
        cy.dim += (dim - cy.dim) * 0.12;
        const op = 1 - 0.78 * cy.dim;
        cy.rings.forEach((r) => {
          const goal = st.end ? r.d1 : r.d0;
          r.d += (goal - r.d) * 0.06;
          if (Math.abs(goal - r.d) < 0.002) r.d = goal;
          r.grp.scale.y = hOf(r.d);
          r.mat.color.copy(youthColor(r.d, r.col)); r.mat.opacity = op;
          r.gm.opacity = st.end ? 0.75 * op : 0;
          r.lab.innerHTML = `${r.name} <b>${sg(r.d)}</b>`;
        });
        cy.floorMat.opacity = op; cy.outMat.opacity = 0.9 * op;
        const ao = st.on30[ci] && st.end ? 0.6 * op : 0;
        cy.arrowMat.opacity += (ao - cy.arrowMat.opacity) * 0.1;
        cy.arrowMat.visible = cy.arrowMat.opacity > 0.01;
        cy.name.style.opacity = String(0.35 + 0.65 * op);
        cy.rings.forEach((r) => { r.lab.style.opacity = String(op); });
        cy.outLab.style.opacity = String(op * (st.on30[ci] && cy.nOut > 0 ? 1 : 0.55));
      });
      P20.forEach((p, i) => placeParticle(M20, i, p, st.on20, t20, now));
      P30.forEach((p, i) => placeParticle(M30, i, p, st.on30[p.ci], t30[p.ci], now));
      M20.instanceMatrix.needsUpdate = true; M30.instanceMatrix.needsUpdate = true;
      renderer.render(scene, camera);
      // 글자 위치
      const w = el.clientWidth, h = el.clientHeight;
      labels.forEach((L) => {
        const [x, y, z] = L.pos(); V2.set(x, y, z).project(camera);
        const vis = V2.z < 1;
        L.d.style.transform = `translate(${((V2.x + 1) / 2) * w}px, ${((1 - V2.y) / 2) * h}px) translate(-50%, -50%)`;
        L.d.style.visibility = vis ? 'visible' : 'hidden';
      });
      last = now;
    }
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting && !running) { running = true; size(); requestAnimationFrame(frame); }
      else if (!e.isIntersecting) running = false;
    }));
    io.observe(el);
    // 처음 상태
    size();
    set(pending, pendingWide);
    // 두 번 누르면 시점을 되돌린다
    renderer.domElement.addEventListener('dblclick', () => fly(camFocus(), false));
    api = { set };
    window.YT3D.debug = () => ({ cities: cities.map((c) => ({ id: c.id, n20: c.n20, n30: c.n30, n15: c.n15, n3060: c.n3060, nOut: c.nOut })), st });
  }

  // 화면 가까이 오면 만든다
  const io0 = new IntersectionObserver((es) => {
    if (es.some((e) => e.isIntersecting)) { io0.disconnect(); try { init(); } catch (err) { console.error('3d', err); } }
  }, { rootMargin: '600px 0px' });
  io0.observe(el);
})();
