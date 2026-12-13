"""10분 발표용 판을 만든다: site_src/index_v5.html → site_src/index_talk10.html → dist_talk10/

index_v5.html(34장)에서 발표에 쓸 장만 골라 17장으로 줄이고, 참고문헌과 부록 7장을 뒤에 붙인다.
- 누를 때마다 나타나는 강조(data-b)를 모두 없앤다. 형광펜은 처음부터 칠해 둔다(css/talk10.css).
  단계가 남는 곳은 세 장이다. 106곳 지도는 한 번 더 누르면 동아시아로 확대되고, 세 도시 지도는 도시가 바뀔 때 확대되고,
  세 도시 입체 그림은 세 번 더 누른다(도쿄, 서울, 런던 차례로 밝아진다). 화면에 들어올 때 한 번 움직이는 효과는 js/talk10.js와 css/talk10.css에 있다.
- 질문 1과 질문 2를 같은 도시에서 잇는 장(link)을 새로 넣는다. 계산은 analysis/q12_link.py.
- 2026-12-13 회의 반영: 한계 장은 부록으로 내리고 그 자리에 후속연구 장을 둔다. 부록에 지표를 고른 이유, 자료와 단위 장을 더한다.
- 2026-12-13 밤: 5쪽에 다른 시·군 전체의 중앙값(×, analysis/q1_all_units.py)을 더하고, 세 유형을 나눈 기준 장(rq2-types)을 새로 넣었다.
  두 질문을 잇는 장은 상관 하나 대신 두 묶음의 판정으로 말하고, 답 장을 다시 짰다.
- 2026-12-13 오후: 질문 1에서 인도(2001→2011 센서스라 자료가 오래됨)를 빼 가장 큰 도시가 17곳, 100만 도시가 105곳이 됐다.
  도시 이름은 행정 명칭 없이 쓴다(도쿄도 → 도쿄, 그레이터 런던 → 런던). 이 판의 질문 1 자료는 Q1_VARIANT=talk10 으로 따로 만든
  data/rq1_largest_sigun_talk10.js, rq1_world_city_talk10.js, rq1_allunits.js다. 전체판이 읽는 자료는 그대로다.
- 2026-12-13 저녁: 인구 1,000만 명 이상인 OECD 회원국 가운데 빠져 있던 6개국(벨기에, 체코, 스웨덴, 그리스, 칠레, 콜롬비아)을
  질문 1에 더했다. 가장 큰 도시는 23곳, 100만 도시는 111곳이다. 자료와 단위는 analysis/q1_largest_sigun.py의 EXTRA에 있다.
  두 질문을 잇는 장도 10분판 자료로 다시 맞췄다(Q1_VARIANT=talk10 analysis/q12_link.py → data/q12_link_talk10.js).
  브뤼셀 · 스톡홀름 · 아테네가 더해져 45곳이다. 전체판이 읽는 data/q12_link.js(42곳)는 그대로다.
- 2026-12-13 저녁 점검: 화면 글과 그림을 계산 결과와 처음부터 대조해 고쳤다. 6쪽 그림에 판정 묶음(젊어짐 · 유지 · 늙어짐)을 바탕색으로
  보이고, 점의 위치로 읽히는 13곳(비율)과 판정 12곳(격차)이 다른 이유를 본문에 적었다.
- 원본(index_v3.html, index_v5.html)과 기존 dist/는 건드리지 않는다.

순서: python build_v4.py → python build_v5.py → python analysis/q12_link.py
      → Q1_VARIANT=talk10 으로 analysis/q1_largest_sigun.py, q1_city_units.py, q1_all_units.py → python build_talk10.py
배포: npx wrangler deploy -c wrangler.talk10.jsonc (기존 Worker metro-younger-talk과 다른 주소)
"""
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE / "site_src"
DIST = HERE / "dist_talk10"
SRC = (SITE / "index_v5.html").read_text(encoding="utf-8")


def sec(sid):
    m = re.search(r'<section class="sc[^"]*" id="%s"[^>]*>.*?</section>' % re.escape(sid), SRC, re.S)
    assert m, sid
    return m.group(0)


def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:70])
    return s.replace(old, new)


def flat(s):
    """누르는 강조를 없앤다: 형광펜은 늘 칠해 두고, 나타나는 칸은 처음부터 보인다."""
    s = re.sub(r'<mark data-b="\d+">', '<mark class="hl">', s)
    return re.sub(r' data-b="\d+"', "", s)


def load_js(name):
    t = (SITE / "data" / name).read_text(encoding="utf-8")
    return json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))


def sg(v, d=0):
    """부호를 붙인 숫자(− 는 U+2212)."""
    t = "%.*f" % (d, abs(v))
    return ("+" if v > 0 and float(t) else "−" if v < 0 and float(t) else "") + t


# 질문 1 자료(인도를 뺀 10분판 전용). 화면에 쓰는 숫자는 아래 assert로 자료와 맞춘다
S1 = load_js("rq1_largest_sigun_talk10.js")
W1 = load_js("rq1_world_city_talk10.js")["sum"]
_t = S1["top"]
assert (_t["n"], _t["younger_end"], _t["judge_1"], _t["judge_05"], _t["judge_2"]) == (23, 19, [12, 8, 3], [15, 2, 6], [8, 14, 1]), _t
assert (_t["tdr_lower_end"], _t["tdr_judge_1"], _t["k_pos"], _t["rel_neg"]) == (23, [12, 5, 6], 9, 13)
assert (_t["within"]["countries"], _t["within"]["top_lower"]) == (20, 12), _t["within"]
assert (round(_t["slope"], 2), [round(v, 2) for v in _t["slope_ci"]]) == (0.05, [-0.23, 0.37])
assert (S1["top_comparable"]["n"], S1["top_comparable"]["judge_1"]) == (11, [7, 2, 2])
_c1 = S1["cities"]
assert "인도" not in {c["country"] for c in _c1}
assert sorted(c["name"] for c in _c1 if c["o1"] >= 0) == sorted(["마드리드", "방콕", "멕시코시티", "부에노스아이레스"])
assert sorted(c["name"] for c in _c1 if c["judge"] == "늙어짐") == sorted(["뉴욕", "멕시코시티", "방콕"])
assert [c["name"] for c in _c1 if c["judge"] != "젊어짐" and c["w"] > 0] == ["산티아고", "스톡홀름", "요하네스버그"] and sum(c["judge"] != "젊어짐" for c in _c1) == 11
assert sum(c["judge"] == "젊어짐" and c["w"] > 0 for c in _c1) == 10 and sum(c["judge"] == "젊어짐" and c["e"] < 0 for c in _c1) == 10
assert [c["name"] for c in _c1 if c["judge"] == "젊어짐" and c["w"] <= 0] == ["파리", "시드니"] and [c["name"] for c in _c1 if c["judge"] == "젊어짐" and c["e"] >= 0] == ["로마", "런던"]
assert [c["name"] for c in _c1 if c["judge"] == "젊어짐" and c["w"] > 0 and c["e"] < 0] == ["바르샤바", "도쿄", "브뤼셀", "토론토", "프라하", "베를린", "마드리드", "아테네"]
assert [c["name"] for c in _c1 if c["rel_oadr"] < 0 and c["judge"] != "젊어짐"] == ["산티아고", "부에노스아이레스"] and [c["name"] for c in _c1 if c["rel_oadr"] >= 0 and c["judge"] == "젊어짐"] == ["런던"]
assert {c["country"] for c in _c1 if c["comparable"] and c["n_big_others"] == 0} == {"태국", "폴란드", "스웨덴"}
_wa = W1["all"]
assert (_wa["n"], _wa["younger_end"], _wa["judge_1"], _wa["tdr_lower_end"], _wa["tdr_judge_1"]) == (111, 90, [58, 40, 13], 97, [64, 27, 20]), _wa
assert (W1["without_usa"]["n"], W1["without_usa"]["younger_end"], W1["without_usa"]["judge_1"]) == (64, 53, [36, 21, 7])
assert (W1["others"]["n"], W1["others"]["countries"]) == (88, 8)
assert (W1["mean_age_top"]["younger_end"], W1["mean_age_top"]["judge_03"], W1["mean_age_top"]["same_sign_as_oadr"]) == (13, [12, 4, 7], 20)
assert (round(W1["fit"]["b"], 2), [round(v, 2) for v in W1["fit"]["ci"]], round(W1["fit"]["r"], 2)) == (0.12, [0.02, 0.23], 0.24)
assert (round(W1["fit_ratio"]["b"], 2), [round(v, 2) for v in W1["fit_ratio"]["ci"]], round(W1["fit_ratio"]["r"], 2), W1["fit_ratio"]["lower"]) == (-0.14, [-0.22, -0.07], -0.35, 56)


def note_of(sid):
    return re.search(r'<aside class="note">(.*?)</aside>', sec(sid), re.S).group(1)


# ---------------------------------------------------------------- 1 표지
TOP = """<section class="sc hero dark" id="top" data-sec="top">
  <div class="in">
    <p class="kicker">스마트시티융합기술세미나 기말발표 · 2026.12.14</p>
    <h1>세계 대도시는 젊어지는가</h1>
    <p class="lede">나라 전체가 늙어 가는 가운데, 나라에서 가장 큰 도시는 나라보다 젊어지고 있을까.<br>젊어진 도시와 그렇지 않은 도시의 안에서는 20대와 30대가 어디로 움직였을까.</p>
    <div class="qpair">
      <a href="#rq1"><span>질문 1</span>나라에서 가장 큰 도시는 나라보다 젊어지는가</a>
      <a href="#rq2"><span>질문 2</span>대도시 안에서 20대와 30대는 어디로 움직였고,<br>도시마다 무엇이 달랐는가</a>
    </div>
    <div class="byline">
      <p><b>김현주</b><span>환경대학원 도시설계전공 박사과정</span></p>
      <p><b>진익준</b><span>국제대학원 국제개발전공 석사과정</span></p>
    </div>
  </div>
  <aside class="note"><p>10분 발표용 판이다. 화면 하나에 설명 하나다. 111곳 지도는 한 번 더 누르면 동아시아로 확대되고, 세 도시 지도는 누를 때마다 다음 도시로 넘어간다. 세 도시 입체 그림은 세 번 더 누르면 도쿄, 서울, 런던이 차례로 밝아진다.</p><p>질문 1은 도시 하나(서울, 도쿄, 런던)를 단위로 계산했다. 질문 2는 도심에서 60km까지의 원을 띠로 잘라 보았다.</p></aside>
</section>"""

# ---------------------------------------------------------------- 2 문제의식 · 3 질문과 방식
BG = flat(sec("bg"))
Q = flat(sec("q"))
Q = once(Q, "<h3>가장 큰 도시와 다른 대도시는 도시 안에서 무엇이 달랐는가</h3>",
         "<h3>대도시 안에서 20대와 30대는 어디로 움직였고, 도시마다 무엇이 달랐는가</h3>")

# ---------------------------------------------------------------- 4 질문 1 지표와 계산 예
# 계산 예의 격차를 수직선에 올린 그림(움직이는 효과는 2026-12-13에 뺐다)
def _gx(v):
    return round(72 + (v + 16) / 17 * 440, 1)


GAPSVG = """<svg class="gapline" viewBox="0 0 560 104" role="img" aria-label="도쿄와 서울의 노년부양비 격차가 2015년에서 2025년으로 움직인 모습">
          <text class="key" x="0" y="11">○ 2015 → ● 2025</text>
          <line class="ax" x1="{x16}" y1="82" x2="{x1}" y2="82"/>
          <g class="tick">{ticks}</g>
          <line class="zero" x1="{x0}" y1="6" x2="{x0}" y2="82"/>
          <text class="zl" x="{x0}" y="99" text-anchor="middle">0 = 나라와 같음</text>
          <text class="nm" x="0" y="41">도쿄</text>
          <line class="mv y" pathLength="1" x1="{t0}" y1="36" x2="{t1}" y2="36"/>
          <circle class="p0" cx="{t0}" cy="36" r="6.5"/><circle class="p1 y" cx="{t1}" cy="36" r="7.5"/>
          <text class="lab y" x="{tm}" y="23" text-anchor="middle">−6.57%p · 젊어짐</text>
          <text class="nm" x="0" y="69">서울</text>
          <line class="mv m" pathLength="1" x1="{s0}" y1="64" x2="{s1}" y2="64"/>
          <circle class="p0" cx="{s0}" cy="64" r="6.5"/><circle class="p1 m" cx="{s1}" cy="64" r="7.5"/>
          <text class="lab m" x="{sl}" y="69" text-anchor="end">−0.86%p · 유지</text>
        </svg>""".format(
    x16=_gx(-16), x1=_gx(1), x0=_gx(0), t0=_gx(-7.78), t1=_gx(-14.35), tm=round((_gx(-7.78) + _gx(-14.35)) / 2, 1),
    s0=_gx(-1.27), s1=_gx(-2.13), sl=_gx(-2.13) - 14,
    ticks="".join('<line x1="{0}" y1="78" x2="{0}" y2="86"/><text x="{0}" y="99" text-anchor="middle">{1}</text>'.format(_gx(v), "−%d (%%p)" % -v if v == -15 else "−%d" % -v)
                  for v in (-15, -10, -5)))
RQ1 = """<section class="sc alt" id="rq1" data-sec="rq1">
  <div class="in">
    <p class="kicker">3 · 질문 1 · 나라에서 가장 큰 도시는 나라보다 젊어지는가 · 지표와 계산 예</p>
    <h2>도시와 나라의 <mark class="hl">노년부양비 격차</mark>가 10년 동안 1%p 이상 내려가면 ‘젊어짐’으로 읽었다</h2>
    <div class="g2 eq">
      <div class="lcol">
        <div class="fbig">
          <div class="f"><span>노년부양비</span>65세 이상 인구 ÷ 15~64세 인구 × 100</div>
          <div class="f"><span>격차</span>도시 노년부양비 − 나라 노년부양비 (%p)</div>
          <div class="f"><span>10년 변화</span>끝 해 격차 − 처음 해 격차</div>
        </div>
        <div class="judge3">
          <div class="y"><b>−1%p 이하</b>젊어짐</div>
          <div class="m"><b>−1에서 +1%p 사이</b>유지</div>
          <div class="o"><b>+1%p 이상</b>늙어짐</div>
        </div>
        <p class="src1 push"><b>단위</b> 서울, 도쿄, 런던처럼 도시 하나를 한 단위로 보았다. 나라마다 가장 작은 기초 단위의 연령별 인구(각국 통계청)를 쓰고 공식 대도시는 하나로 묶었다.</p>
        <p class="src1"><b>근거</b> 고령화의 기본 지표(Preston 외 1989) · 도시 값을 나라 값과 견주는 방식(OECD 『Regions and Cities at a Glance 2024』) · 지역 고령화 격차의 수렴(Kashnitsky 외 2017)</p>
      </div>
      <div class="example">
        <p class="ex-t">계산 예 · 도시 하나와 나라의 노년부양비 (2015 → 2025)</p>
        <table>
          <tr><th></th><th class="n">2015</th><th class="n">2025</th></tr>
          <tr><td>도쿄 노년부양비</td><td class="n">34.6</td><td class="n">35.8</td></tr>
          <tr><td>일본 노년부양비</td><td class="n">42.4</td><td class="n">50.1</td></tr>
          <tr><td><b>격차</b></td><td class="n"><b>−7.78</b></td><td class="n"><b>−14.35</b></td></tr>
          <tr><td>서울 노년부양비</td><td class="n">16.7</td><td class="n">28.8</td></tr>
          <tr><td>한국 노년부양비</td><td class="n">18.0</td><td class="n">31.0</td></tr>
          <tr><td><b>격차</b></td><td class="n"><b>−1.27</b></td><td class="n"><b>−2.13</b></td></tr>
        </table>
        @@GAPSVG@@
        <p class="say" style="margin:0.3rem 0 0;font-size:1.35rem">도쿄는 격차가 <mark class="hl">6.57%p 내려가 ‘젊어짐’</mark>이다.<br>서울은 0.86%p 내려가는 데 그쳐 <mark class="hl">‘유지’</mark>로 읽는다.</p>
      </div>
    </div>
  </div>
  <aside class="note">@@NOTE@@</aside>
</section>""".replace("@@NOTE@@", note_of("rq1") + note_of("rq1-ex")).replace("@@GAPSVG@@", GAPSVG)

# ---------------------------------------------------------------- 5 가장 큰 도시 23곳
# ×는 가장 큰 도시를 뺀 다른 시·군 전체의 중앙값이다(analysis/q1_all_units.py). 본문 숫자는 자료에서 읽는다
ALLU = load_js("rq1_allunits.js")
_au = ALLU["rows"]
assert (ALLU["sum"]["all"]["n"], ALLU["sum"]["comparable"]["n"]) == (23, 11) and "인도" not in _au
_npos = sum(r["med"] > 0 for r in _au.values())
assert _npos == 16, _npos
assert max(r["med"] for r in _au.values()) < 10 and min(r["med"] for r in _au.values()) > -8   # 그래프 축(−8 ~ +10) 안에 든다
RQ1_TOP = """<section class="sc" id="rq1-top" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 무엇이 보였나 · 나라별 가장 큰 도시 23곳</p>
    <h2>가장 큰 도시 23곳 가운데 19곳이 나라보다 젊었고, 10년 사이 <mark class="hl">더 젊어진 곳은 12곳</mark>이었다</h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1top"></div>
        <figcaption>찬 점이 한 나라의 가장 큰 도시(23곳, 시 경계)이고 색은 판정이다. 빈 원은 같은 나라의 다른 100만 도시 평균(20개국), ×는 100만 명이 안 되는 곳까지 넣은 다른 시 · 군 전체의 중앙값이다. 단위 크기가 나라마다 달라 ×의 크기는 나라끼리 견주지 않는다. 이름 앞 ●는 시 · 군 크기 단위로 잰 11개국.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">10년 동안 젊어짐 · 유지 · 늙어짐 (±1%p)</p><div class="big"><span data-count="12">12</span> · <span data-count="8">8</span> · <span data-count="3">3</span></div><p class="small" style="margin:0">끝 해에 나라보다 젊지 않은 4곳은 마드리드 · 방콕 · 멕시코시티 · 부에노스아이레스다.</p></div>
        <p>도쿄는 −6.6%p로 크게 젊어졌다.<br>서울은 −0.9%p로 유지였다.<br>뉴욕 · 멕시코시티 · 방콕은 격차가 1%p 이상 올라갔다.</p>
        <p>다른 시 · 군의 중앙값(×)은<br>23개국 중 16개국에서 0보다 컸다.<br>일본의 다른 시정촌 @@JN@@곳은 중앙값 <mark class="hl">@@JM@@%p</mark>,<br>한국의 다른 시군 @@KN@@곳은 <mark class="hl">@@KM@@%p</mark>다.<br>가장 큰 도시가 이 중앙값보다 더 젊어진 나라는<br>23개국 중 @@NA@@개국이다.</p>
        <p class="small" style="margin:0">다른 100만 도시 평균과 견주면 20개국 중 12개국이다. 평균연령 차(±0.3세)로 세면 판정은 12 · 4 · 7, 총부양비로 세면 12 · 5 · 6이다.</p>
      </div>
    </div>
  </div>
  <aside class="note">@@NOTE@@<p>×는 가장 큰 도시를 뺀 시 · 군 방식 단위 전체(23개국 @@NU@@곳)에서 단위 하나를 한 표로 센 중앙값이다. 인구를 더해 계산하면 나머지 전체가 나라 인구의 대부분이라 나라 값과 거의 같아진다. 시 · 군 크기 단위 11개국만 보면 가장 큰 도시가 중앙값보다 더 젊어진 나라는 @@NC@@개국이고, 예외는 뉴욕과 방콕이다. 태국 · 폴란드 · 스웨덴은 다른 100만 도시가 없어 빈 원이 없다.</p></aside>
</section>"""
for _k, _v in (("@@JN@@", "{:,}".format(_au["일본"]["n"])), ("@@JM@@", sg(_au["일본"]["med"], 1)), ("@@KN@@", str(_au["한국"]["n"])),
               ("@@KM@@", sg(_au["한국"]["med"], 1)), ("@@NA@@", str(ALLU["sum"]["all"]["city_below_med"])),
               ("@@NU@@", "{:,}".format(ALLU["sum"]["all"]["units"])), ("@@NC@@", str(ALLU["sum"]["comparable"]["city_below_med"])),
               ("@@NOTE@@", note_of("rq1-top") + note_of("rq1-top2"))):
    RQ1_TOP = once(RQ1_TOP, _k, _v)
assert sorted(c for c, r in _au.items() if r["comparable"] and not r["city_below_med"]) == ["미국", "태국"]

# ---------------------------------------------------------------- 6 어떻게 젊어졌나 · 7 106곳 지도
RQ1_HOW = flat(sec("rq1-how"))
RQ1_MAP = flat(sec("rq1-map"))
RQ1_MAP = re.sub(r"<h2>.*?</h2>",
                 "<h2>다른 100만 도시까지 넣은 111곳에서도 <mark class=\"hl\">같은 나라 안에서 판정이 갈렸다</mark></h2>\n"
                 "    <p class=\"sub\">111곳 가운데 90곳이 나라보다 젊었고, 10년 판정은 젊어짐 58 · 유지 40 · 늙어짐 13이다.<br>"
                 "한국은 용인 · 수원 · 광주 · 고양이 젊어지고 서울 · 인천 · 대전은 유지, 부산 · 대구 · 울산은 늙어 갔다.</p>",
                 RQ1_MAP, count=1, flags=re.S)
RQ1_MAP = once(RQ1_MAP, "<p class=\"kicker\">3 · 질문 1 · 세계 지도</p>", "<p class=\"kicker\">3 · 질문 1 · 다른 100만 도시까지 넣은 111곳 · 점의 색은 10년 변화</p>")
RQ1_MAP = once(RQ1_MAP, "<aside class=\"note\">", "<aside class=\"note\">" + note_of("rq1-seen"))
# 다음을 한 번 누르면 동아시아로 확대한다(js/talk10.js)
RQ1_MAP = once(RQ1_MAP, 'id="rq1-map" data-sec="rq1"', 'id="rq1-map" data-sec="rq1" data-beats="1"')
# 누르는 법은 화면에 적지 않는다(대본에 둔다)

# ---------------------------------------------------------------- 8 질문 1 소결
RQ1_ANS = """<section class="sc dark" id="rq1-ans" data-sec="rq1">
  <div class="in">
    <p class="kicker">질문 1에 대해 보인 것</p>
    <p class="say">나라에서 가장 큰 도시는 대체로 나라보다 젊었다(<mark class="hl">23곳 중 19곳</mark>).<br>그런데 10년 사이 더 젊어진 곳은 <mark class="hl">12곳</mark>이었다.<br>서울은 유지였고, 뉴욕 · 멕시코시티 · 방콕은 격차가 1%p 이상 올라갔다.</p>
    <p class="say">젊어진 12곳 가운데 10곳은 15~64세가 나라보다 빨리 늘었다.<br>나머지 11곳에서는 3곳만 그랬다.</p>
    <p class="next">도시 전체의 값으로는 어떤 나이가 도시 안 어디에서 늘고 줄었는지 보이지 않는다.<br>질문 2에서는 도시를 도심에서 같은 거리로 잘라 20대와 30대의 움직임을 따라갔다.</p>
  </div>
</section>"""

# ---------------------------------------------------------------- 9 질문 2 방법
SVG = re.search(r"<svg.*?</svg>", sec("rq2"), re.S).group(0)
RQ2 = """<section class="sc alt" id="rq2" data-sec="rq2">
  <div class="in">
    <p class="kicker">4 · 질문 2 · 대도시 안에서 20대와 30대는 어디로 움직였는가 · 방법</p>
    <h2>도심에서 같은 거리로 자른 띠마다 <mark class="hl">같은 세대가 10년 뒤 얼마나 남았는지</mark> 견주었다</h2>
    <div class="m3 two">
      @@SVG@@
      <div>
        <p class="tag">거리 띠</p>
        <ul class="read">
          <li><b>중심</b><span>시청이나 중앙역</span></li>
          <li><b>띠</b><span>0~15km(도심) · 15~30km · 30~60km</span></li>
          <li><b>나누기</b><span>기초 단위의 연령별 인구를 원 안에 든 넓이 비율만큼 띠에 나눔</span></li>
        </ul>
        <p class="src1" style="margin-top:1.6rem"><b>근거</b> 인구밀도 경사(Clark 1951) · 도심과 교외로 본 도시 성장 단계(van den Berg 외 1982) · 생존율법(United Nations 1970) · 젊은 층의 거주 특성으로 대도시권을 나누는 설계(Moos 외 2019)</p>
      </div>
      <div>
        <p class="tag">세대 순유입률</p>
        <div class="fbig"><div class="f one"><span>계산</span>띠의 세대 잔존율 ÷ 나라의 세대 잔존율 − 1</div></div>
        <p class="src1">세대 잔존율은 끝 해 그 세대의 인구를 처음 해 같은 세대의 인구로 나눈 값이다. 20대(10대→20대)와 30대(30대→40대)를 따라갔다.</p>
        <table class="calc">
          <tr><th>계산 예 · 서울의 30대 (2015 → 2025)</th><th class="n">세대 잔존율</th></tr>
          <tr><td>서울 도심(0~15km)</td><td class="n">0.823</td></tr>
          <tr><td>한국 전체</td><td class="n">0.993</td></tr>
          <tr><td><b>세대 순유입률</b></td><td class="n"><b>0.823 ÷ 0.993 − 1 = −17%</b></td></tr>
        </table>
        <p class="src1">0보다 크면 그 세대가 나라 기준보다 더 남은 것(순유입), 작으면 덜 남은 것(순유출)이다.</p>
      </div>
    </div>
  </div>
  <aside class="note">@@NOTE@@</aside>
</section>""".replace("@@SVG@@", SVG).replace("@@NOTE@@", note_of("rq2") + note_of("rq2-coh"))

# ---------------------------------------------------------------- 10 세 유형을 나눈 기준(2026-12-13 새 장)
# 가로 = 도심 30대, 세로 = 0~60km 전체 30대(화면 다른 곳의 '60km 안 전체'와 같은 값). 도심 20대가 +10% 이상인 53곳만 찍고 문턱으로 세 영역을 칠한다(js/rq2_types_talk10.js).
# 오른쪽 카드의 막대는 대표 도시 한 곳의 띠별 30대 순유입률이다. 값은 data/rq2_types.js에서 읽는다
_T = {c["city"]: c for c in load_js("rq2_types.js")["cities"]}
_NT = {t: sum(c["type"] == t for c in _T.values()) for t in ("도쿄형", "서울형", "런던형", "중간", "20대 순유입이 작은 도시")}
assert _NT == {"도쿄형": 20, "서울형": 16, "런던형": 8, "중간": 9, "20대 순유입이 작은 도시": 20}, _NT


def _bars(city):
    c = _T[city]
    rows = []
    for lab, k in (("도심 0~15km<em>가로축</em>", "y30"), ("15~30km", "b30_2"), ("30~60km", "b30_3"), ("0~60km 전체<em>세로축</em>", "b30_60")):
        v = c[k]
        w = min(50.0, abs(v) / 26 * 50)   # 26%가 반쪽 끝
        side = "left:50%" if v >= 0 else "right:50%"
        rows.append('<div class="br%s"><span>%s</span><div class="tr"><i class="%s" style="%s;width:%.1f%%"></i></div><b>%s%%</b></div>'
                    % (" tot" if k == "b30_60" else "", lab, "p" if v >= 0 else "n", side, w, sg(v)))
    return "".join(rows)


def _tcard(cls, name, desc, rule, city):
    return ('<div class="tcard c-%s"><p class="tn"><b class="%s">%s</b> %d곳 <span>%s</span></p><p class="td">%s</p>'
            '<p class="bt">%s의 띠별 30대 순유입률 · 맨 아래 줄이 세 띠를 합친 0~60km 전체</p><div class="tbars">%s</div></div>') % (cls, cls, name, _NT[name], rule, desc, city, _bars(city))


RQ2_TYPES = """<section class="sc" id="rq2-types" data-sec="rq2">
  <div class="in fill">
    <p class="kicker">4 · 질문 2 · 도시를 나눈 기준 · 도심에 20대가 드는 53곳</p>
    <h2>도심에 20대가 드는 도시를 <mark class="hl">30대가 어디에서 줄었는지</mark>에 따라 셋으로 나눴다</h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 35rem">
      <figure>
        <div class="chart" id="r2types"></div>
        <figcaption>점 하나가 도시 하나. 대도시권 73곳 가운데 도심 20대 순유입률이 +10% 이상인 53곳이다. 가로는 도심(0~15km)의 30대 순유입률, 세로는 세 띠를 합친 0~60km 전체의 30대 순유입률이다. 문턱(−5%, −10%)은 이 연구의 임시값이고 반올림한 값에 적용했다.</figcaption>
      </figure>
      <div class="tcards">
        @@C1@@
        @@C2@@
        @@C3@@
      </div>
    </div>
  </div>
  <aside class="note">@@NOTE@@<p>73곳 가운데 나머지는 중간 9곳(도심 30대가 −5%와 −10% 사이)과 20대 순유입이 작은 도시 20곳이다. 문턱 가까이에 있는 노팅엄 · 라이프치히 · 말뫼 · 샌프란시스코는 반올림한 값으로 나눠 점의 자리와 영역이 조금 어긋난다.</p></aside>
</section>"""
for _k, _v in (("@@C1@@", _tcard("tk", "도쿄형", "30대가 도심에 남는다", "도심 30대 −5% 이상", "도쿄")),
               ("@@C2@@", _tcard("se", "서울형", "도심에서 줄고 바깥 띠에서 늘어난다", "도심 −10% 이하 · 0~60km 전체 −5%보다 큼", "서울")),
               ("@@C3@@", _tcard("ld", "런던형", "0~60km 전체에서 줄어든다", "도심 −10% 이하 · 0~60km 전체 −5% 이하", "런던")),
               ("@@NOTE@@", note_of("rq2-types"))):
    RQ2_TYPES = once(RQ2_TYPES, _k, _v)

# ---------------------------------------------------------------- 10 73곳
RQ2_FIRST = flat(sec("rq2-first"))
RQ2_FIRST = once(RQ2_FIRST, "<p class=\"kicker\">4 · 질문 2 · 가장 큰 도시 13곳과 다른 대도시 60곳</p>",
                 "<p class=\"kicker\">4 · 질문 2 · 무엇이 보였나 · 대도시권 73곳</p>")
RQ2_FIRST = once(RQ2_FIRST, "다른 대도시는 17 · 13 · 4 · 7 · 19였다.</p>",
                 "다른 대도시는 17 · 13 · 4 · 7 · 19였다.</p>\n"
                 "        <p class=\"small\" style=\"margin:0\">도심에 20대가 많이 드는 도시일수록 30대가 더 많이 빠졌다(67곳 상관 −0.49, 순열검정 p &lt; 0.001).</p>")
RQ2_FIRST = once(RQ2_FIRST, "점선은 유형을 나눈 문턱.", "점선은 유형을 나눈 문턱. 가로와 세로 모두 도심(중심에서 15km까지)의 값이다.")
RQ2_FIRST = once(RQ2_FIRST, "<aside class=\"note\">",
                 "<aside class=\"note\"><p>상관을 계산한 67곳은 73곳에서 인천 · 요코하마 · 교토 · 고베 · 워싱턴 · 볼티모어를 뺀 곳이다. "
                 "95% 구간은 −0.68 ~ −0.30(부트스트랩 1만 회)이고, 나라 평균을 빼고 같은 나라 안 도시끼리만 보면 −0.33(61곳 · 9개국)이다.</p>")

# ---------------------------------------------------------------- 11 세 도시 지도(4단계)
KEEP = [("세 도시", "10대→20대"), ("도쿄", "30대→40대"), ("서울", "30대→40대"), ("런던", "30대→40대")]
STORY = sec("s-story")
STEP = re.compile(r'<div class="step" data-city="([^"]+)" data-coh="([^"]+)"><div>.*?</div></div>\s*', re.S)
found = [(m.group(1), m.group(2)) for m in STEP.finditer(STORY)]
assert len(found) == 9 and all(k in found for k in KEEP), found
STORY = STEP.sub(lambda m: m.group(0) if (m.group(1), m.group(2)) in KEEP else "", STORY)
STORY = re.sub(r'<ol class="stepnav">.*?</ol>', '<ol class="stepnav"><li>세 도시 20대</li><li>도쿄 30대</li><li>서울 30대</li><li>런던 30대</li></ol>', STORY, count=1, flags=re.S)
STORY = once(STORY, 'data-beats="8"', 'data-beats="3"')
STORY = once(STORY, "5 · 세 도시를 따라가며 · 누를 때마다 다음 단계", "5 · 세 도시를 따라가며")
STORY = once(STORY, "왼쪽 20대 · 오른쪽 30대(아이 단계는 30대 · 아이)를 같은 색 기준으로", "왼쪽 20대 · 오른쪽 30대를 같은 색 기준으로")
assert len(STEP.findall(STORY)) == 4

# ---------------------------------------------------------------- 13 세 도시 입체 그림(전체판 6단계 → 3번 누름)
# 장 id를 cities-3d로 바꾼다. present.js가 s-3d에 거는 단계 처리를 피하고 js/talk10.js가 단계를 맡는다.
# 누를 때마다 도쿄 → 서울 → 런던 순으로 한 도시만 밝아지고 나머지 둘은 흐려진다. 화면에는 누르는 법을 적지 않는다(대본에 둔다).
S3D = sec("s-3d")
S3D = once(S3D, 'id="s-3d" data-sec="types" data-beats="6"', 'id="cities-3d" data-sec="cities" data-beats="3"')
S3D = once(S3D, "6 · 세 유형 한눈에 · 입체로 보기", "5 · 세 도시 · 입체로 보기")
S3D, n3a = re.subn(r'\s*<p class="ystep">.*?</p>', "", S3D, count=1, flags=re.S)
S3D, n3 = re.subn(r"<p>처음 화면은 처음 해.*?⑥ 셋을 함께\.</p>",
                  "<p>처음 화면은 처음 해(도쿄 2013 · 서울 2015 · 런던 2012)의 높이이고 곧 10년 뒤 높이로 바뀐다(점선은 처음 해). "
                  "한 번 누르면 도쿄만 밝아지고 20대 점과 30대 점이 움직인다. 한 번 더 누르면 서울, 또 한 번 누르면 런던이다. "
                  "도쿄는 30대 순유출 4만 명이 권역 안 띠의 순유입과 맞먹는다. 서울은 도심의 30대 순유출 27만 명 가운데 20만 명만큼이 15~60km(대부분 30~60km)에서 늘었다. "
                  "런던은 도심의 30대 순유출 26만 명 가운데 7만 명만큼만 15~60km에서 늘었다.</p>",
                  S3D, count=1, flags=re.S)
assert (n3a, n3) == (1, 1), (n3a, n3)
S3D = flat(S3D)

# ---------------------------------------------------------------- 13 세 도시 비교표
CMP = flat(sec("cities-cmp"))
CMP = once(CMP, "</table>\n    <p class=\"srcnote\"",
           "</table>\n    <p class=\"wide1\">7개국 51곳으로 넓혀 같은 도시 안의 띠끼리 견주어도, 30대는 <mark class=\"hl\">주거비가 낮고(상관 −0.69) 주택이 빨리 느는(+0.54) 띠</mark>에 더 남았다.</p>\n    <p class=\"srcnote\"")

# ---------------------------------------------------------------- 13 두 질문 잇기(새 장)
_L = load_js("q12_link_talk10.js")["sum"]
_B = _L["big20_vs_small20"]
assert (_L["n"], _L["countries"], _B["n"], _B["judge_big"], _B["judge_small"]) == (45, 13, [34, 11], [22, 10, 2], [2, 5, 4]), _B
assert (_L["younger"]["n"], _L["younger"]["in_big20"]) == (24, 22)
assert round(_L["od_x20"]["rho"], 2) == -0.45 and round(_L["od_x20_within_big20"]["rho"], 2) == -0.28 and round(_L["od_y30"]["rho"], 2) == -0.04
assert [round(v, 2) for v in _B["median"]] == [-1.68, -0.33] and [round(v, 1) for v in _B["ci"]] == [-4.3, -0.5]
assert [round(v, 2) for v in _L["od_x20"]["ci"]] == [-0.66, -0.18] and len(_L["top_in_link"]) == 11
_bt = _L["by_type"]
assert [(_bt[t]["n"], _bt[t]["judge"]) for t in ("도쿄형", "서울형", "런던형", "중간", "20대 순유입이 작은 도시")] == [(14, [10, 3, 1]), (9, [6, 3, 0]), (7, [4, 2, 1]), (4, [2, 2, 0]), (11, [2, 5, 4])]
assert [round(_bt[t]["median_od"], 1) for t in ("도쿄형", "서울형", "런던형")] == [-2.5, -1.7, -1.0] and [round(v, 1) for v in _L["tokyo_vs_seoul_london"]["ci"]] == [-2.5, 1.0]
assert (_L["within_country"]["n"], _L["within_country"]["countries"], round(_L["within_country"]["od_x20_pearson"], 2)) == (36, 5, -0.36)


def _jbar(j):
    lab = ("젊어짐", "유지", "늙어짐")
    return "".join('<i class="%s" style="flex:%d">%s</i>' % (c, n, ("%s %d" % (t, n)) if n / sum(j) > 0.12 else str(n)) for c, t, n in zip("ymo", lab, j) if n)


LINK = """<section class="sc alt" id="link" data-sec="link">
  <!-- 2026-12-12 새 장: 질문 1(도시 하나)과 질문 2(도심 띠)에 모두 있는 45곳. 계산 Q1_VARIANT=talk10 analysis/q12_link.py, 자료 data/q12_link_talk10.js -->
  <!-- 2026-12-13 밤: 상관 하나로 말하던 것을 두 묶음의 판정으로 바꿨다. '많이 들수록 더'는 20대가 드는 묶음 안에서 약해(−0.28) 제목에서 뺐다 -->
  <div class="in fill">
    <p class="kicker">6 · 두 질문을 같은 도시에서 이으면 · 두 자료가 겹치는 45곳</p>
    <h2><mark class="hl">도심에 20대가 드는 도시</mark>가 더 젊어졌다</h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1.08fr) minmax(0,1fr)">
      <div class="jb">
        <div class="jrow">
          <p class="jt"><b>도심에 20대가 드는 도시 34곳</b><span>도심 20대 순유입률 +10% 이상</span></p>
          <div class="jbar">@@J1@@</div>
          <p class="jn">34곳 중 <b>22곳</b>이 젊어졌다 · 10년 변화의 중앙값 −1.7%p</p>
        </div>
        <div class="jrow">
          <p class="jt"><b>20대가 덜 드는 도시 11곳</b><span>+10% 미만</span></p>
          <div class="jbar">@@J2@@</div>
          <p class="jn">11곳 중 <b>2곳</b>이 젊어졌다 · 중앙값 −0.3%p</p>
        </div>
        <p>젊어진 24곳 가운데 <mark class="hl">22곳</mark>이 도심에 20대가 드는 도시였다.<br>두 묶음의 중앙값 차이는 −1.4%p다(95% 구간 −4.3 ~ −0.5).</p>
        <p>20대가 많이 들수록 더 젊어졌다고 말하기는 어렵다.<br>34곳 안에서는 순위상관이 −0.28로 약하다.<br>서울(+27%)은 유지, 뉴욕(+34%)은 늙어짐이었다.<br>도심 30대 순유입률과는 관계가 거의 없었다(−0.04).</p>
      </div>
      <figure>
        <div class="chart" id="q12"></div>
        <figcaption>점 하나가 도시 하나(45곳, 13개국). 가로는 질문 2의 도심(0~15km) 20대 순유입률, 세로는 질문 1의 도시 노년부양비 격차 10년 변화(아래로 갈수록 젊어짐)다. 색은 판정이고, 찬 점은 나라에서 가장 큰 도시 11곳이다. 45곳 전체의 순위상관은 −0.45다(95% 구간 −0.66 ~ −0.18).</figcaption>
      </figure>
    </div>
  </div>
  <aside class="note"><p>질문 2의 73곳 가운데 질문 1의 111곳에 같은 도시가 있는 45곳을 이름으로 맞췄다. 한국 7 · 일본 10 · 미국 10 · 영국 5 · 호주 4 · 독일 2곳과 바르셀로나 · 파리 · 방콕 · 마닐라 · 브뤼셀 · 스톡홀름 · 아테네다. 미국은 중심 도시가 든 카운티, 영국의 버밍엄 · 맨체스터 · 리버풀 · 뉴캐슬은 광역 카운티가 질문 1의 단위다.</p><p>45곳의 순위상관 −0.45는 순열검정 p = @@PP@@이고, 나라를 하나씩 빼도 −0.34 ~ −0.58이다. 나라 평균을 빼고 같은 나라 안 도시끼리 보면 −0.36이다(5개국 36곳). 34곳 안의 순위상관 −0.28은 95% 구간이 −0.56 ~ +0.09로 0을 걸친다.</p><p>유형별 판정(젊어짐 · 유지 · 늙어짐)은 도쿄형 14곳 10 · 3 · 1, 서울형 9곳 6 · 3 · 0, 런던형 7곳 4 · 2 · 1, 중간 4곳 2 · 2 · 0, 20대 순유입이 작은 도시 11곳 2 · 5 · 4다. 유형별 중앙값은 도쿄형 −2.5 · 서울형 −1.7 · 런던형 −1.0%p이고, 도쿄형과 서울형 · 런던형의 차이는 95% 구간이 −2.5 ~ +1.0%p다.</p><p>질문 1은 시 경계 안의 값이고 질문 2는 도심에서 15km까지의 띠라 범위가 다르며, 기간도 도시에 따라 2년쯤 어긋난다. 노년부양비는 분모가 15~64세라 20대가 들어오는 것만으로도 낮아진다. 15~64세 증가율을 통제하면 상관은 @@PW@@로 약해진다. 상관 수준의 탐색이고 원인을 밝힌 것은 아니다.</p></aside>
</section>"""
for _k, _v in (("@@J1@@", _jbar(_B["judge_big"])), ("@@J2@@", _jbar(_B["judge_small"])), ("@@PP@@", "%.3f" % _L["od_x20"]["perm_p"]),
               ("@@PW@@", sg(_L["od_x20_partial_w"]["rho"], 2))):
    LINK = once(LINK, _k, _v)
_lo = _L["od_x20_leave_country_out"]
assert (round(max(_lo.values()), 2), round(min(_lo.values()), 2)) == (-0.34, -0.58), _lo
assert [round(v, 2) for v in _L["od_x20_within_big20"]["ci"]] == [-0.56, 0.09]
assert "%.3f" % _L["od_x20"]["perm_p"] == "0.003" and sg(_L["od_x20_partial_w"]["rho"], 2) == "−0.27"

# ---------------------------------------------------------------- 16 답
ANS = """<section class="sc dark" id="ans" data-sec="ans">
  <div class="in">
    <p class="kicker">7 · 두 질문에 대한 답</p>
    <div class="ans2">
      <div>
        <p class="aq">질문 1 · 나라에서 가장 큰 도시는 나라보다 젊어지는가</p>
        <p class="verdict">절반만 그랬다</p>
        <div class="abar"><i class="y" style="flex:12">젊어짐 12</i><i class="m" style="flex:8">유지 8</i><i class="o" style="flex:3">늙어짐 3</i></div>
        <p class="acap">가장 큰 도시 23곳의 10년 판정(노년부양비 격차)</p>
        <p>끝 해에는 23곳 중 19곳이 나라보다 젊었다.<br>10년 사이 더 젊어진 곳은 <mark class="hl">12곳</mark>이고, 서울은 유지였다.</p>
      </div>
      <div>
        <p class="aq">질문 2 · 대도시 안에서 20대와 30대는 어디로 움직였는가</p>
        <p class="verdict">20대는 도심으로 모였고, 30대는 도시마다 달랐다</p>
        <div class="abar"><i class="tk" style="flex:20">도쿄형 20</i><i class="se" style="flex:16">서울형 16</i><i class="ld" style="flex:8">런던형 8</i><i class="mid" style="flex:9">중간 9</i><i class="no" style="flex:20">20대가 덜 드는 도시 20</i></div>
        <p class="acap">대도시권 73곳 · 앞의 53곳이 도심 20대 순유입률 +10% 이상</p>
        <p>73곳 중 53곳에서 20대가 도심으로 들어왔다.<br>이 53곳은 <mark class="hl">30대가 어디에서 줄었는지</mark>에 따라 나뉘었다.<br>도쿄형은 30대가 도심에 남았고, 서울형은 바깥 띠에서 늘었고,<br>런던형은 60km 안 전체에서 줄었다.</p>
      </div>
    </div>
    <div class="alink">
      <p class="at">두 답을 이으면</p>
      <div>
        <p><b>20대가 도심으로 들어온 도시가 도시 전체로도 더 젊어졌다.</b><br>그런 도시는 34곳 중 22곳이 젊어졌고, 20대가 덜 들어온 도시는 11곳 중 2곳이 젊어졌다.</p>
        <p><b>도심의 30대가 줄었는지는 도시 전체가 젊어졌는지와 관계가 없었다</b>(상관 −0.04).<br>그 대신 세 도시는 가장 젊은 띠가 달랐다. 도쿄는 도심과 15~30km, 서울은 30~60km, 런던은 도심이다(평균연령 기준).</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>모두 상관과 비교 수준의 관찰이다. 원인을 밝힌 것이 아니라 이렇게 읽을 수 있다는 해석이다.</p><p>젊어진 12곳 가운데 10곳은 15~64세가 나라보다 빨리 늘었다. 다른 100만 도시까지 넣은 111곳에서는 58곳이 젊어졌다. 도심 20대 순유입률이 +10% 이상인 곳이 73곳 중 53곳이고, 그 가운데 유형에 든 곳은 44곳, 중간은 9곳이다. 도쿄와 서울에서는 30대가 늘어난 띠가 집이 늘어난 띠와 같았다.</p><p>질문 1의 젊어짐 · 유지 · 늙어짐은 모두 노년부양비 격차의 10년 변화(±1%p)로 판정했다. 맨 아래 줄의 ‘가장 젊은 띠’만 띠 평균연령 − 나라 평균연령으로 본 것이고 45곳으로 검정한 것은 아니다. 끝 해에 도쿄는 도심 −2.94 · 15~30km −2.39세, 서울은 30~60km −2.26세, 런던은 도심 −4.47세다.</p><p>서울은 도심의 20대 순유입률이 +27%였지만 서울시의 10년 변화는 −0.9%p로 유지였고, 주변의 용인(−3.8%p)과 수원(−3.4%p)이 젊어졌다. 평균연령 차(±0.3세)로 재면 서울은 +0.13세에서 −0.50세로 내려가 젊어짐이다.</p></aside>
</section>"""

# ---------------------------------------------------------------- 16 후속연구
FUTURE = """<section class="sc alt" id="next" data-sec="next">
  <div class="in">
    <p class="kicker">8 · 후속연구</p>
    <h2>다음 연구: 30대는 왜 도심 밖으로 나갔는가</h2>
    <p class="sub">이 연구가 본 것은 30대가 어디로 갔는지까지다. 서울은 도심이 내보낸 30대의 77%를 15~60km가 받았고 런던은 27%였다. 나간 이유가 아래 셋 가운데 무엇인지에 따라 같은 숫자의 뜻이 달라진다.</p>
    <div class="why3">
      <div><p class="tag">① 도시 의존도가 낮아진 것인가</p><p>직장도 도심 밖으로 함께 옮겼다면 도심에 기대는 정도가 줄어든 것이다.</p><p class="need"><b>볼 자료</b>통근 출발지 · 도착지 통계로 본 직장의 위치</p></div>
      <div><p class="tag">② 도시가 넓어진 것인가 (스프롤)</p><p>집만 바깥으로 옮기고 도심으로 계속 통근한다면 도시의 생활권이 넓어진 것이다.</p><p class="need"><b>볼 자료</b>통근 시간과 거리, 바깥 띠 주택의 건축 시기</p></div>
      <div><p class="tag">③ 밀려난 것인가</p><p>도심의 주거비를 감당하지 못해 옮겼다면 밀려난 것이다.</p><p class="need"><b>볼 자료</b>전입 사유 조사, 소득 대비 주거비, 가구 구성</p></div>
    </div>
    <p class="wide1">그 밖에 기간을 20년으로 늘려 서울형 도시가 런던형으로 바뀌는지 따라가고, 프랑스 · 독일 · 캐나다의 주거비와 미국의 주택 유형 자료를 더해 도시 수를 늘린다.</p>
  </div>
  <aside class="note"><p>2026-12-13 회의에서 정한 방향이다. 한계는 발표에서 말하지 않고 부록 마지막 장에 두었다.</p><p>런던 · 뉴욕 · 시드니 · 멜버른은 뒤 5년에 서울형에서 런던형으로 바뀌었다. 바깥 띠의 주택 공급이 줄어든 뒤 서울의 30대가 어디로 가는지가 지켜볼 점이다.</p></aside>
</section>"""

REFS = flat(sec("refs"))

# ---------------------------------------------------------------- 부록: 한계(발표 본문에서 내림)
_lim = re.search(r'<ul class="also">(.*?)</ul>', sec("limits"), re.S).group(1)
_lim = once(flat(_lim), "미국과 일본 도시가 결과에 많이 기여한다.</li>",
            "미국과 일본 도시가 결과에 많이 기여한다. 두 질문을 같은 도시에서 이은 45곳의 상관도 같은 수준의 탐색이다.</li>")
LIMITS = """<section class="sc alt" id="limits" data-sec="app">
  <div class="in">
    <p class="kicker">부록 · 한계</p>
    <h2 style="font-size:2.3rem">한계</h2>
    <ul class="also">%s</ul>
  </div>
</section>""" % _lim

# ---------------------------------------------------------------- 부록: 지표를 고른 이유
APP_METRIC = """<section class="sc" id="app-metric" data-sec="app">
  <div class="in">
    <p class="kicker">부록 · 지표를 고른 이유</p>
    <h2>나라 전체가 늙어 가므로 모든 값을 나라와 견주었다</h2>
    <table class="srctbl why">
      <tr><th>지표</th><th>계산</th><th>고른 이유</th><th>읽을 때 주의할 점</th></tr>
      <tr><td><b>노년부양비 격차</b><br>질문 1</td><td>도시 노년부양비 − 나라 노년부양비 (%p)<br>노년부양비 = 65세 이상 ÷ 15~64세 × 100</td><td>노년부양비는 고령화를 나타내는 기본 지표다(Preston 외 1989). 나라 전체가 늙어 가서 도시 값만으로는 도시가 나라보다 빨리 늙는지 알 수 없다. 그래서 도시 값을 나라 값과 견주었다(OECD 『Regions and Cities at a Glance 2024』).</td><td>분모가 15~64세라 20대가 들어오는 것만으로도 낮아진다. 나라의 부양비가 오르면 도시와 나라의 비율이 같아도 격차(%p)가 벌어진다.</td></tr>
      <tr><td><b>10년 판정</b><br>질문 1</td><td>끝 해 격차 − 처음 해 격차<br>−1%p 이하 젊어짐 · −1에서 +1%p 사이 유지 · +1%p 이상 늙어짐</td><td>작은 오르내림을 변화로 읽지 않으려고 둔 기준이다.</td><td>지표를 바꾸면 판정이 달라진다. 23곳은 노년부양비 격차로 12 · 8 · 3, 평균연령 차(±0.3세)로 12 · 4 · 7, 총부양비로 12 · 5 · 6이다. 서울은 평균연령 차로는 젊어짐이다(+0.13 → −0.50세).</td></tr>
      <tr><td><b>세대 순유입률</b><br>질문 2</td><td>(끝 해 그 띠의 세대 ÷ 처음 해 같은 세대) ÷ 나라의 같은 비율 − 1</td><td>연령별 인구만 있으면 어느 나라에서나 같은 식으로 계산할 수 있다(생존율법, United Nations 1970). 이동은 20대 초에 가장 많고(Rogers &amp; Castro 1981) 아이를 키우는 가구는 교외로 옮기는 경향이 있어(Kulu &amp; Boyle 2009) 20대와 30대를 따라갔다.</td><td>이동 기록이 아니라 남은 인구로 추정한 값이다. 한국 시군 161곳에서는 국내인구이동통계의 순이동과 세대별 상관이 0.996~1.000이었다.</td></tr>
      <tr><td><b>거리 띠</b><br>질문 2</td><td>중심에서 0~15km · 15~30km · 30~60km<br>기초 단위의 인구를 원 안에 든 넓이 비율만큼 나눔</td><td>시 경계는 도시마다 넓이가 다르다. 서울의 교외(경기도)는 서울시 값에서 빠지고, 도쿄의 서쪽 교외는 도쿄 값에 들어간다(인구밀도 경사, Clark 1951).</td><td>단위 안에서 인구가 고르게 산다고 가정한 것이다.</td></tr>
    </table>
  </div>
</section>"""

# ---------------------------------------------------------------- 부록: 자료와 단위(값은 data/rq1_largest_sigun_talk10.js에서 읽는다)
_cities = S1["cities"]
SRC_OF = {
    "한국": "통계청 시군구 연령별 인구(KOSIS)", "일본": "총무성 주민기본대장(e-Stat)", "영국": "ONS 연앙 추계인구",
    "미국": "센서스국 인구추계(PEP)", "캐나다": "캐나다 통계청 추계인구", "호주": "ABS 추계 거주인구(ERP)",
    "독일": "OECD 지역 통계(TL3)", "프랑스": "OECD 지역 통계(TL3)", "튀르키예": "OECD 지역 통계(TL3)", "멕시코": "OECD 지역 통계(TL3)",
    "스페인": "INE 주민등록(시정촌을 묶음)", "태국": "내무부 지방행정국 주민등록", "폴란드": "폴란드 통계청(GUS) 지역자료은행",
    "이탈리아": "ISTAT 인구 재구성 계열", "필리핀": "PSA 인구센서스",
    "남아공": "Stats SA 연앙 추계", "아르헨티나": "INDEC 인구센서스(2010 · 2022)",
    "벨기에": "OECD 지역 통계(TL3)", "체코": "OECD 지역 통계(TL3)", "그리스": "OECD 지역 통계(TL3)",
    "칠레": "OECD 지역 통계(TL3)", "콜롬비아": "OECD 지역 통계(TL3)", "스웨덴": "스웨덴 통계청(SCB) 코뮌 인구",
}
assert set(SRC_OF) == {c["country"] for c in _cities} and len(_cities) == 23


def _unit_rows(flag):
    rows = sorted((c for c in _cities if bool(c["comparable"]) == flag), key=lambda c: -c["pop_y1"])
    return "\n".join(
        "        <tr><td><b>%s</b></td><td>%s <span>%.1f백만</span></td><td>%s</td><td>%s</td><td>%s</td></tr>"
        % (c["country"], c["name"], c["pop_y1"] / 1e6, c["unit_kind"], c["period"].replace("→", " → "), SRC_OF[c["country"]]) for c in rows), len(rows)


_ra, _na = _unit_rows(True)
_rb, _nb = _unit_rows(False)
assert (_na, _nb) == (11, 12)
_TH = "<tr><th>나라</th><th>가장 큰 도시 (끝 해 인구)</th><th>단위</th><th>기간</th><th>자료</th></tr>"
APP_UNITS = """<section class="sc alt" id="app-units" data-sec="app">
  <div class="in">
    <p class="kicker">부록 · 질문 1의 자료와 단위</p>
    <h2>나라마다 가장 작은 기초 단위의 연령별 인구를 쓰고, 공식 대도시는 하나로 묶었다</h2>
    <div class="units2">
      <div><p class="tag">시 · 군 크기 단위로 잰 11개국</p>
      <table class="srctbl units">
        %s
%s
      </table></div>
      <div><p class="tag">단위가 더 크거나 시기가 다른 12개국</p>
      <table class="srctbl units">
        %s
%s
      </table>
      <p class="small" style="margin:0.7rem 0 0">시 경계보다 넓은 단위가 있다. 도쿄는 23구 밖 다마 지역까지 든 도(都) 전체이고, 시드니는 대도시권, 로마는 도(프로빈차), 이스탄불은 주, 마닐라는 수도권 전체다. 뉴욕은 카운티 5곳을 합쳤다. 브뤼셀은 수도 지역, 아테네는 중앙 구역, 산티아고는 도다. 화면에는 도시 이름만 적었다.</p>
      <p class="small" style="margin:0.4rem 0 0">나라는 인구 1,000만 명 이상인 곳만 넣었다. OECD 회원국은 21개국 중 19개국이고(네덜란드 · 포르투갈은 처음 해 자료에 암스테르담 · 리스본 단위가 없다), 나머지는 태국 · 필리핀 · 남아공 · 아르헨티나다. 인도는 가장 최근 자료가 2001→2011 센서스라 뺐다. 판정 12 · 8 · 3은 23곳 전체이고, 시 · 군 크기 단위 11개국만 세면 7 · 2 · 2다.</p></div>
    </div>
  </div>
  <aside class="note"><p>질문 2의 거리 띠는 같은 기초 단위의 연령별 인구를 원 안에 든 넓이 비율로 나눈 값이다. 한국은 등록센서스 총인구, 일본은 주민기본대장 총계로 외국인을 포함한다.</p></aside>
</section>""" % (_TH, _ra, _TH, _rb)

# ---------------------------------------------------------------- 부록
def appendix(sid, old_kicker, new_kicker):
    s = flat(sec(sid))
    s = once(s, old_kicker, new_kicker)
    return re.sub(r'data-sec="[^"]+"', 'data-sec="app"', s, count=1)


APP = [
    APP_METRIC,
    APP_UNITS,
    appendix("rq1-cmp", "3 · 질문 1 · 견주어 보기 · 도시 하나와 통근권", "부록 · 질문 1 · 도시 하나와 통근권"),
    appendix("rq1-beta", "3 · 질문 1 · 출발점과 변화", "부록 · 질문 1 · 출발점과 변화"),
    appendix("rq2-bg", "4 · 질문 2 · 배경 (7개국 51곳)", "부록 · 질문 2 · 배경 (7개국 51곳)"),
    appendix("rq2-src", "4 · 질문 2 · 주거비 자료와 출처", "부록 · 질문 2 · 주거비 자료와 출처"),
    LIMITS,
]

SCREENS = [TOP, BG, Q, RQ1, RQ1_TOP, RQ1_HOW, RQ1_MAP, RQ1_ANS, RQ2, RQ2_TYPES, RQ2_FIRST, STORY, S3D, CMP, LINK, ANS, FUTURE, REFS] + APP

# ---------------------------------------------------------------- 머리 · 꼬리
head = SRC[:SRC.index('<section class="sc')]
head = head[:head.index("<main>") + len("<main>")] + "\n"
head = once(head, '<link rel="stylesheet" href="css/v3.css">', '<link rel="stylesheet" href="css/v3.css">\n<link rel="stylesheet" href="css/talk10.css">')
head = re.sub(r'<nav id="toc">.*?</nav>',
              '<nav id="toc">\n    <a href="#bg">문제의식</a><a href="#q">질문과 방식</a><a href="#rq1">질문 1</a><a href="#rq2">질문 2</a>'
              '<a href="#cities">세 도시</a><a href="#link">두 질문 잇기</a><a href="#ans">답</a><a href="#next">후속연구</a>'
              '<a href="#refs">참고문헌</a><a href="#app">부록</a>\n  </nav>', head, count=1, flags=re.S)
tail = """
</main>

<script src="lib/leaflet/leaflet.js"></script>
<script src="lib/echarts.min.js"></script>
<script src="lib/three/three.min.js"></script>
<script src="lib/three/OrbitControls.js"></script>
<script src="lib/topojson-client.min.js"></script>
<script src="data/world50m.js"></script>
<script src="data/rq1_world_city_talk10.js"></script>
<script src="data/rq2_types.js"></script>
<script src="data/rq2_bands.js"></script>
<script src="data/units_geo.js"></script>
<script src="data/nation_units.js"></script>
<script src="js/interactive_talk10.js"></script>
<script src="data/rq1_largest_sigun_talk10.js"></script>
<script src="data/rq1_allunits.js"></script>
<script src="js/rq1_largest_sigun.js"></script>
<script src="js/rq2_types_talk10.js"></script>
<script src="data/rq2_first.js"></script>
<script src="js/rq2_first.js"></script>
<script src="data/q12_link_talk10.js"></script>
<script src="js/q12_link.js"></script>
<script src="js/three3d.js"></script>
<script src="js/talk10.js"></script>
<script src="js/present.js"></script>
</body>
</html>
"""
html = head + "\n\n".join(SCREENS) + "\n" + tail

# ---------------------------------------------------------------- 2026-12-13 검토 반영
# 세대 순유입률은 띠별 인구 변화로 추정한 값이다. 누가 어디로 옮겼는지처럼 읽히는 문장,
# 판정 방향이 흐린 문장, 근거보다 센 문장을 고친다. 발표 메모(aside.note)는 건드리지 않는다.
def fix(old, new, n=1):
    global html
    assert html.count(old) == n, (html.count(old), old[:50])
    html = html.replace(old, new)


def plain_counts(sid):
    """답을 적은 장은 숫자를 처음부터 끝 값으로 보인다(올라가는 효과를 뺀다)."""
    global html
    a = html.index('id="%s"' % sid); b = html.index("</section>", a)
    html = html[:a] + re.sub(r'<span data-count="\d+">(\d+)</span>', r"\1", html[a:b]) + html[b:]



# 1 표지
fix("젊어진 도시와 그렇지 않은 도시의 안에서는 20대와 30대가 어디로 움직였을까.",
    "대도시 안에서는 20대와 30대가 어디로 움직였을까.")
# 4 지표: 격차의 크기가 아니라 방향으로 판정한다
# 4 · 5 · 8쪽의 판정 문장은 위 장 본문에서 바로 고쳤다
# 6: 15~64세 점과 65세 이상 점을 선으로 이었다
fix("위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는", "같은 도시의 15~64세 점과 65세 이상 점을 선으로 이었다. 위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는")
# 11 유형 이름
fix('30대가 권역 밖으로 나가는 <mark class="hl">런던형 8곳 중 4곳</mark>', '30대가 60km 안 전체에서 줄어든 <mark class="hl">런던형 8곳 중 4곳</mark>')
# 11 세 도시 지도
fix("도쿄 · 서울 · 런던: 20대는 모두 도심으로, 30대의 행선지는 달랐다</h2>", "도쿄 · 서울 · 런던: 20대는 모두 도심으로, 30대가 늘어난 곳은 달랐다</h2>")
fix('<h3>서울의 30대는 도심을 떠나 <mark class="k">30~60km 수도권</mark>으로 갔다</h3>',
    '<h3>서울은 도심에서 30대가 줄고 <mark class="k">30~60km 수도권</mark>에서 늘었다</h3>')
fix('20대 27.1만 명이 들어오는 동안 30대 26.6만 명이 나갔고(교환 비율 98%), 그중 <mark class="k">77%</mark>인 20.3만 명을 15~60km가 받았다.',
    '도심에서 20대가 27.1만 명 순유입하는 동안 30대는 26.6만 명 순유출했다(교환 비율 98%). 15~60km의 30대 순유입 20.3만 명은 그 <mark class="k">77%</mark>에 해당한다.')
fix('<h3>런던의 30대는 <mark class="k">권역 밖으로</mark> 나갔다</h3>', '<h3>런던은 <mark class="k">60km 안 전체에서</mark> 30대가 줄었다</h3>')
fix('20대 39.4만 명이 들어오는 동안 30대 26.0만 명이 나갔고(66%), 15~60km가 받은 것은 <mark class="k">27%</mark>였다.',
    '도심에서 20대가 39.4만 명 순유입하는 동안 30대는 26.0만 명 순유출했다(66%). 15~60km의 30대 순유입은 그 <mark class="k">27%</mark>에 그쳤다.')
# 12 입체 그림
fix("30대 · 점 ≈ 1만 명</span>", "30대 · 점 ≈ 순유입 추정 1만 명</span>")
fix('도심의 30대가 30~60km로 옮겨 <mark class="hl">가장 젊은 곳은 바깥 띠</mark>', '도심에서 30대가 줄고 30~60km에서 늘어 <mark class="hl">가장 젊은 곳은 바깥 띠</mark>')
fix('<b class="n ld">런던 · 젊음이 권역 밖으로 나간다</b>20대가 도심을 채우지만 <mark class="hl">30대와 아이는 60km 밖으로</mark>',
    '<b class="n ld">런던 · 60km 안 전체에서 30대가 줄었다</b>20대가 도심을 채우지만 <mark class="hl">30대와 아이 세대는 60km 안에서 줄었다</mark>')
fix("60km 안 30대 −8%, 아이 −7%</span>", "60km 안 30대 −8%, 아이 −7%(나라 기준 대비)</span>")
fix('<p class="ysum fx">같은 ‘젊은 대도시’라도 젊음이 <mark class="hl">쌓이는 곳 · 옮겨 가는 곳 · 빠져나가는 곳</mark>이 달랐다.</p>',
    '<p class="ysum fx">점의 움직임은 띠별 인구 변화로 추정한 순유입이다. 사람을 한 명씩 따라간 기록은 아니다.</p>')
fix("그림을 끌면 돌려 볼 수 있다(두 번 누르면 원래 시점). 숫자 = ", "숫자 = ")
# 13 비교
fix("<h2>도심의 월세 부담은 비슷했고, 집이 늘어난 곳과 30대가 간 곳이 달랐다</h2>",
    "<h2>나라와 견준 도심의 월세 부담은 비슷했고, 집이 늘어난 곳과 30대가 늘어난 곳이 달랐다</h2>")
fix("<tr><td>30대가 간 곳</td>", "<tr><td>30대가 늘어난 곳</td>")
fix('<span class="small">거의 늘지 않음 (침실 수)</span>', '<span class="small">나라와 비슷 (침실 수)</span>')
fix('<b><mark class="hl">권역 밖</mark></b><br><span class="small">권역 흡수율 27%</span>', '<b><mark class="hl">60km 안에서 줄어듦</mark></b><br><span class="small">권역 흡수율 27%</span>')
# 16 후속연구
fix("이 연구가 본 것은 30대가 어디로 갔는지까지다. 서울은 도심이 내보낸 30대의 77%를 15~60km가 받았고 런던은 27%였다. 나간 이유가 아래 셋 가운데 무엇인지에 따라 같은 숫자의 뜻이 달라진다.",
    "이 연구가 본 것은 30대가 어느 띠에서 줄고 어느 띠에서 늘었는지까지다. 서울은 15~60km에서 늘어난 30대가 도심에서 줄어든 30대의 77%였고 런던은 27%였다. 누가 어디로 옮겼고 왜 옮겼는지는 이동 자료로 확인해야 한다. 아래 셋은 함께 일어날 수 있다.")

# ---------------------------------------------------------------- 2026-12-13: 인도 제외, OECD 6개국 추가(23곳 · 111곳)
fix("나라별 가장 큰 도시 18곳(18개국)을 서울 · 도쿄도처럼", "나라별 가장 큰 도시 23곳(인구 1,000만 명 이상인 23개국)을 서울 · 도쿄처럼")
fix("<figcaption>가장 큰 도시 18곳, 나라마다 10년.", "<figcaption>가장 큰 도시 23곳, 나라마다 10년.")
fix("0~14세가 나라보다 더 늘어난 곳은 18곳 중 6곳이다.", "0~14세가 나라보다 더 늘어난 곳은 23곳 중 9곳이다.")
fix("나라 대비 노년부양비가 낮아진 곳은 18곳 중 9곳으로,", "나라 대비 노년부양비가 낮아진 곳은 23곳 중 13곳으로,")
fix("<figcaption>가장 큰 도시 18곳과 시 · 군 크기 단위 8개국의 다른 100만 도시 88곳.", "<figcaption>가장 큰 도시 23곳과 시 · 군 크기 단위 8개국의 다른 100만 도시 88곳.")
fix("106곳 중 47곳이 미국이라, 미국을 빼고도 세었다. 59곳 중 48곳이 나라보다 젊고 판정은 33 · 19 · 7이다.",
    "111곳 중 47곳이 미국이라, 미국을 빼고도 세었다. 64곳 중 53곳이 나라보다 젊고 판정은 36 · 21 · 7이다.")
fix("도 · 주 단위인 8개국은 가장 큰 도시만 넣었다.", "시 · 군 크기 단위가 아닌 12개국은 가장 큰 도시만 넣었다.")
fix("100만 도시 106곳에서 끝 해에 나라보다 낮은 곳은 92곳(노년부양비 85곳), 10년 판정은 61 · 24 · 21(노년부양비 55 · 38 · 13)이다.",
    "가장 큰 도시와 다른 100만 도시를 합친 111곳에서 끝 해에 나라보다 낮은 곳은 97곳(노년부양비 90곳), 10년 판정은 64 · 27 · 20(노년부양비 58 · 40 · 13)이다.")
fix("가장 큰 도시 18곳 중 16곳에서 노년부양비 격차와 같은 방향으로 움직였다.", "가장 큰 도시 23곳 중 20곳에서 노년부양비 격차와 같은 방향으로 움직였다.")
fix("<p>도쿄도는 도 전체를, 서울은 서울특별시를 한 단위로 본다.", "<p>도쿄는 도(都) 전체를, 서울은 시 전체를 한 단위로 본다.")
fix("<p>고른 18곳: 서울 · 도쿄도 · 방콕 · 마닐라 수도권 · 그레이터 런던 · 파리 · 베를린 · 로마(도) · 마드리드 · 바르샤바 · 이스탄불 · 멕시코시티 · 뉴욕시 · 토론토 · 그레이터 시드니 · 뭄바이 · 요하네스버그 · 부에노스아이레스시.",
    "<p>고른 23곳: 서울 · 도쿄 · 방콕 · 마닐라 · 런던 · 파리 · 베를린 · 로마 · 마드리드 · 바르샤바 · 이스탄불 · 멕시코시티 · 뉴욕 · 토론토 · 시드니 · 요하네스버그 · 부에노스아이레스 · 브뤼셀 · 프라하 · 스톡홀름 · 아테네 · 산티아고 · 보고타. 인구 1,000만 명 이상인 나라만 넣었고, 인도는 가장 최근 자료가 2001→2011 센서스라 뺐다.")
fix("필리핀은 마닐라 수도권 한 단위다. 인도는 2001→2011 센서스, 아르헨티나는 2010→2022, 남아공은 추계 인구다.", "필리핀은 수도권 전체가 한 단위다. 아르헨티나는 2010→2022, 남아공은 추계 인구다.")
fix("기준을 ±0.5%p로 하면 11 · 1 · 6, ±2%p로 하면 6 · 11 · 1이다. 총부양비로 세면 18곳 모두 나라보다 낮고 10년 판정은 9 · 2 · 7이다.",
    "기준을 ±0.5%p로 하면 15 · 2 · 6, ±2%p로 하면 8 · 14 · 1이다. 총부양비로 세면 23곳 모두 나라보다 낮고 10년 판정은 12 · 5 · 6이다.")
fix("끝 해에 나라보다 젊은 곳이 10곳이고 10년 판정은 8 · 4 · 6이다.", "끝 해에 나라보다 젊은 곳이 13곳이고 10년 판정은 12 · 4 · 7이다.")
fix("도시가 아닌 지역도 섞여 있다(프랑스 22곳, 인도 413곳 등).", "도시가 아닌 지역도 섞여 있다(프랑스 22곳 등).")
fix("질문 1의 가장 큰 도시 18곳 가운데 질문 2 표본에도 있는 8곳은", "질문 1의 가장 큰 도시 23곳 가운데 질문 2 표본에도 있는 11곳은")
fix("가장 큰 도시 13곳 가운데 질문 1의 18곳과 겹치는 곳은", "가장 큰 도시 13곳 가운데 질문 1의 23곳과 겹치는 곳은")
fix("점 하나가 도시 하나(106곳). 가운데 띠는 ±1%p, 선은 최소제곱 회귀선.", "점 하나가 도시 하나(111곳). 가운데 띠는 ±1%p, 선은 최소제곱 회귀선.")
fix("95% 구간 +0.02 ~ +0.23 (도시를 다시 뽑는 부트스트랩 1만 회), 상관 0.24", "95% 구간 +0.02 ~ +0.23 (도시를 다시 뽑는 부트스트랩 1만 회), 상관 0.24")
fix("기울기가 −0.15(95% 구간 −0.23 ~ −0.08)로 반대였다.", "기울기가 −0.14(95% 구간 −0.22 ~ −0.07)로 반대였다.")
fix("회귀한 것이다(상관 −0.37). 비율이 낮아진 도시는 106곳 중 52곳이다. 가장 큰 도시 18곳만으로는 격차 기울기가 +0.04(95% 구간 −0.30 ~ +0.49)였다.",
    "회귀한 것이다(상관 −0.35). 비율이 낮아진 도시는 111곳 중 56곳이다. 가장 큰 도시 23곳만으로는 격차 기울기가 +0.05(95% 구간 −0.23 ~ +0.37)였다.")
# 도시 이름만 쓴다. 단위가 무엇인지는 부록 '자료와 단위'의 설명에 남긴다
fix("도쿄도도 −6.6%p로 통근권(−2.4%p)보다", "도쿄 역시 −6.6%p로 통근권(−2.4%p)보다")
# 이름이 받침 있는 말로(뉴욕시 → 뉴욕), 받침 없는 말로(마닐라 수도권 → 마닐라) 바뀌면 조사도 바꾼다
html = re.sub(r"뉴욕시(\([^)<]*\))?(는|가|를|와|로)(?=[\s,.])",
              lambda m: "뉴욕" + (m.group(1) or "") + {"는": "은", "가": "이", "를": "을", "와": "과", "로": "으로"}[m.group(2)], html)
html = re.sub(r"마닐라 수도권(은|이|을|과|으로)(?=[\s,.])", lambda m: "마닐라" + {"은": "는", "이": "가", "을": "를", "과": "와", "으로": "로"}[m.group(1)], html)
for _old, _new in (("도쿄도", "도쿄"), ("그레이터 런던", "런던"), ("그레이터 시드니", "시드니"), ("로마(도)", "로마"),
                   ("마닐라 수도권", "마닐라"), ("뉴욕시", "뉴욕"), ("부에노스아이레스시", "부에노스아이레스")):
    html = html.replace(_old, _new)
# 줄 끝에 한두 낱말만 남던 문장은 문장 단위로 줄을 바꾼다
fix("</mark>이 가려진다. 이 연구는 이 두 빈자리에서 출발했다.</p>", "</mark>이 가려진다.<br>이 연구는 이 두 빈자리에서 출발했다.</p>")
fix("예외는 파리와 시드니다. 유지 · 늙어짐 9곳에서는 요하네스버그 한 곳만 나라보다 더 늘었다.</p>", "예외는 파리와 시드니다.<br>유지 · 늙어짐 11곳에서는 산티아고 · 스톡홀름 ·<br>요하네스버그만 나라보다 더 늘었다.</p>")
fix('<p>65세 이상이 나라보다 느리게 늘어난 곳도 젊어진 9곳 중 <mark class="hl">7곳</mark>이었다(예외 로마 · 런던). 두 가지가 함께 나타난 곳은 바르샤바 · 도쿄 · 토론토 · 베를린 · 마드리드다.</p>',
    '<p>65세 이상이 나라보다 느리게 늘어난 곳도<br>젊어진 12곳 중 <mark class="hl">10곳</mark>이었다(예외 로마 · 런던).<br>두 가지가 함께 나타난 곳은 바르샤바 · 도쿄 ·<br>브뤼셀 · 토론토 · 프라하 · 베를린 · 마드리드 · 아테네다.</p>')
fix("서울은 15~64세가 나라보다 6.3%p 덜 늘었고 65세 이상도 6.1%p 덜 늘어, 나라와 견준 노년부양비가 거의 그대로였다. 0~14세가 나라보다 더 늘어난 곳은 23곳 중 9곳이다.</p>",
    "서울은 15~64세가 나라보다 6.3%p 덜 늘었고<br>65세 이상도 6.1%p 덜 늘어,<br>나라와 견준 노년부양비가 거의 그대로였다.</p>"
    '<p class="small" style="margin:0">15~64세 점이 65세 이상 점보다 오른쪽에 있는 곳은 23곳 중 13곳이다. 판정은 비율이 아니라 격차(%p)로 내려서, 런던은 젊어짐이고 산티아고 · 부에노스아이레스는 유지다.</p>')
fix("가장 큰 도시 13곳 대 다른 대도시 60곳. 차이의 95% 구간은 +0.1 ~ +47.4%p(부트스트랩 1만 회). 도심 20대가 +10% 이상인 곳은 13곳 중 12곳, 60곳 중 41곳이다.",
    "가장 큰 도시 13곳 대 다른 대도시 60곳.<br>차이의 95% 구간은 +0.1 ~ +47.4%p(부트스트랩 1만 회).<br>도심 20대가 +10% 이상인 곳은 13곳 중 12곳, 60곳 중 41곳이다.")
fix('<p>도심 30대는 가장 큰 도시 13곳 모두에서 빠졌다(다른 대도시는 60곳 중 51곳). 중앙값은 <mark class="hl">−12.5% 대 −5.5%</mark>였고, 차이의 95% 구간은 −12.4 ~ +2.6%p로 0을 걸쳤다.</p>',
    '<p>도심 30대는 가장 큰 도시 13곳 모두에서 빠졌다<br>(다른 대도시는 60곳 중 51곳).<br>중앙값은 <mark class="hl">−12.5% 대 −5.5%</mark>였고,<br>차이의 95% 구간은 −12.4 ~ +2.6%p로 0을 걸쳤다.</p>')
fix('30대가 60km 안 전체에서 줄어든 <mark class="hl">런던형 8곳 중 4곳</mark>이 가장 큰 도시였다(런던 · 뉴욕 · 파리 · 시드니). 가장 큰 도시의 유형은 도쿄형 3 · 서울형 3 · 런던형 4 · 중간 2 · 20대 순유입이 작은 도시 1이고, 다른 대도시는 17 · 13 · 4 · 7 · 19였다.</p>',
    '30대가 60km 안 전체에서 줄어든<br><mark class="hl">런던형 8곳 중 4곳</mark>이 가장 큰 도시였다<br>(런던 · 뉴욕 · 파리 · 시드니).<br>가장 큰 도시의 유형은 도쿄형 3 · 서울형 3 · 런던형 4 ·<br>중간 2 · 20대 순유입이 작은 도시 1이고,<br>다른 대도시는 17 · 13 · 4 · 7 · 19였다.</p>')
fix("도심에 20대가 많이 드는 도시일수록 30대가 더 많이 빠졌다(67곳 상관 −0.49, 순열검정 p &lt; 0.001).</p>", "도심에 20대가 많이 드는 도시일수록 30대가 더 많이 빠졌다<br>(67곳 상관 −0.49, 순열검정 p &lt; 0.001).</p>")
fix("런던은 27%였다. 누가 어디로 옮겼고 왜 옮겼는지는 이동 자료로 확인해야 한다.", "런던은 27%였다.<br>누가 어디로 옮겼고 왜 옮겼는지는 이동 자료로 확인해야 한다.")
# 2026-12-13 저녁: 23곳 기준으로 바뀌는 나머지 문장
fix('<h2>젊어진 9곳 가운데 7곳은 <mark class="hl">15~64세가 나라보다 빨리 늘었다</mark></h2>', '<h2>젊어진 12곳 가운데 10곳은 <mark class="hl">15~64세가 나라보다 빨리 늘었다</mark></h2>')
fix('<p class="tag">젊어진 9곳 중 15~64세가 나라보다 더 늘어난 곳</p>', '<p class="tag">젊어진 12곳 중 15~64세가 나라보다 더 늘어난 곳</p>')
fix('<div class="big"><mark class="hl">7 / 9</mark></div>', '<div class="big"><mark class="hl">10 / 12</mark></div>')
fix("위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는 시 · 군 크기 단위로 잰 10개국.", "위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는 시 · 군 크기 단위로 잰 11개국.")
fix("판정이 젊어짐인 9곳에서 런던을 뺀 8곳과 부에노스아이레스다.", "판정이 젊어짐인 12곳에서 런던을 뺀 11곳과 산티아고 · 부에노스아이레스다.")
fix("평균연령 차는 팀 비교 사이트의 도시 비교 값(도시 평균연령 − 나라 평균연령)이고,", "평균연령 차는 팀 비교 사이트의 도시 비교 값(도시 평균연령 − 나라 평균연령)이고 나중에 더한 6개국은 같은 식으로 계산했다. 평균연령 차는")
fix("방향이 다른 곳은 파리와 런던이다.", "방향이 다른 곳은 파리 · 런던 · 스톡홀름이다.")
fix("판정이 갈렸다(젊어짐 도쿄 · 파리 · 시드니 · 런던, 유지 서울 · 마닐라, 늙어짐 뉴욕 · 방콕).", "판정이 갈렸다(젊어짐 도쿄 · 브뤼셀 · 파리 · 시드니 · 아테네 · 런던, 유지 서울 · 스톡홀름 · 마닐라, 늙어짐 뉴욕 · 방콕).")
fix("도쿄 · 서울 · 런던 · 뉴욕 · 파리 · 시드니 · 방콕 · 마닐라 8곳이다. 빈 · 브뤼셀 · 스톡홀름 · 코펜하겐 · 아테네는 질문 1의 시 단위 자료에 없는 나라의 도시다.",
    "도쿄 · 서울 · 런던 · 뉴욕 · 파리 · 시드니 · 방콕 · 마닐라 · 브뤼셀 · 스톡홀름 · 아테네 11곳이다. 빈과 코펜하겐은 인구 1,000만 명이 안 되는 나라의 도시라 질문 1에 없다.")
fix("겹치는 8곳의 질문 1 판정은 도쿄 −6.6 · 파리 −2.3 · 시드니 −1.4 · 런던 −1.0%p(젊어짐), 서울 −0.9 · 마닐라 +0.5%p(유지), 뉴욕 +1.0 · 방콕 +2.8%p(늙어짐)이다.",
    "겹치는 11곳의 질문 1 판정은 도쿄 −6.6 · 브뤼셀 −4.8 · 파리 −2.3 · 시드니 −1.4 · 아테네 −1.2 · 런던 −1.0%p(젊어짐), 서울 −0.9 · 스톡홀름 −0.3 · 마닐라 +0.5%p(유지), 뉴욕 +1.0 · 방콕 +2.8%p(늙어짐)이다.")
fix("스페인 · 태국 10개국은 시 · 군 크기의 기초 단위로 2012년 이후 10년을 잰다. 프랑스 · 이탈리아 · 튀르키예 · 멕시코는 도 · 주 단위,",
    "스페인 · 태국 · 스웨덴 11개국은 시 · 군 크기의 기초 단위로 2012년 이후 10년을 잰다. 프랑스 · 이탈리아 · 튀르키예 · 멕시코 · 벨기에 · 체코 · 그리스 · 칠레 · 콜롬비아는 도 · 주 크기의 단위,")
fix("미국 · 독일 · 프랑스 · 튀르키예는 2014→2024, 폴란드는 2015→2024, 스페인은 2012→2022,",
    "미국 · 독일 · 프랑스 · 튀르키예 · 벨기에 · 그리스는 2014→2024, 폴란드는 2015→2024, 스페인 · 체코 · 스웨덴 · 칠레 · 콜롬비아는 2012→2022,")
fix("미국 인구 추계의 기준이 2020년 센서스로 바뀌었는데, 그 영향이 섞였는지는 확인하지 못했다.</p>",
    "미국 인구 추계의 기준이 2020년 센서스로 바뀌었는데, 그 영향이 섞였는지는 확인하지 못했다. 단위에 따라 판정이 달라지는 곳도 있다. 스톡홀름은 시(코뮌)로 재면 −0.3%p로 유지이고 주로 재면 −1.5%p로 젊어짐이다. 아테네는 중앙 구역으로 재면 −1.2%p(젊어짐), 옛 아테네 현의 네 구역으로 재면 +0.4%p(유지)다.</p>")
fix("평균연령 차(도시 − 나라, 팀 비교 사이트의 도시 비교)로는", "평균연령 차(도시 − 나라, 팀 비교 사이트의 도시 비교. 더한 6개국은 같은 식으로 계산)로는")
fix("미국 46곳이고, 폴란드와 태국에는 없다.", "미국 46곳이고, 폴란드 · 태국 · 스웨덴에는 없다.")
fix("위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는 시 · 군 크기 단위로 잰 11개국.",
    "위에서부터 노년부양비 격차가 많이 내려간 순서이고, 바탕색은 판정이다. 이름 앞 ●는 시 · 군 크기 단위로 잰 11개국.")
fix("판정이 젊어짐인 12곳에서 런던을 뺀 11곳과 산티아고 · 부에노스아이레스다.", "판정이 젊어짐인 12곳에서 런던을 뺀 11곳과 산티아고 · 부에노스아이레스다. 0~14세가 나라보다 더 늘어난 곳은 23곳 중 9곳이다.")
fix("기간은 대부분 2015→2025이고 미국", "기간은 2015→2025가 7곳으로 가장 많고, 미국")
fix("도시 단위 계산(대부분 2015→2025)과 2년 어긋나고", "도시 단위 계산(13곳 중 6곳이 2015→2025)과 2년쯤 어긋나고")
assert sum(c["period"] == "2015→2025" for c in _c1) == 7 and sum(c["period"] == "2015→2025" and c["fua_od"] is not None for c in _c1) == 6
_vis = re.sub(r"<script.*?</script>", "", html, flags=re.S)
# ---------------------------------------------------------------- 2026-12-13 밤: 화면을 읽기 쉽게
# 3 · 9쪽은 뜻 단위로 줄을 나눈다. 8쪽은 글만 있던 것을 점 그림 셋으로, 11쪽은 숫자만 늘어놓던 유형별 도시 수를 표로,
# 12쪽은 긴 문단을 숫자와 설명을 짝지은 목록으로 바꾼다. 13쪽은 상자 글을 뜻 단위로 나눈다. 숫자는 그대로다.
def resub(pat, new):
    global html
    html, _n = re.subn(pat, lambda m: new, html, count=1, flags=re.S)
    assert _n == 1, pat[:40]


fix(" · 무엇이 보였나 · ", " · 결과 · ", 2)
fix('<mark class="hl">도시와 나라의 노년부양비 차이</mark>가 10년 동안', '<mark class="hl">도시와 나라의 노년부양비 차이</mark>가<br>10년 동안')
fix('같은 거리로 잘라, <mark class="hl">같은 세대가', '같은 거리로 잘라,<br><mark class="hl">같은 세대가')
fix("(도시 − 나라, 또는 나라 = 1). 나라 전체가", "(도시 − 나라, 또는 나라 = 1).<br>나라 전체가")
fix("나눈 값이다. 20대(10대→20대)", "나눈 값이다.<br>20대(10대→20대)")

# 8쪽: 23곳을 점으로. 첫 줄 12개 · 둘째 줄 11개로 놓아 둘째 카드의 첫 줄이 곧 젊어진 12곳이 되게 한다.
_j = [c["judge"] for c in S1["cities"]]
assert (len(_j), _j.count("젊어짐"), _j.count("유지"), _j.count("늙어짐")) == (23, 12, 8, 3)
assert S1["top"]["younger_end"] == 19 and sum(c["o1"] < 0 for c in S1["cities"]) == 19


def _dots(*groups):
    return '<div class="dots">' + "".join('<i class="%s"></i>' % k * n for k, n in groups) + "</div>"


resub(r'<section class="sc dark" id="rq1-ans".*?</section>', """<section class="sc dark" id="rq1-ans" data-sec="rq1">
  <div class="in">
    <p class="kicker">질문 1 · 정리</p>
    <h2>가장 큰 도시는 대체로 나라보다 젊었지만, 10년 사이 <mark class="hl">더 젊어진 곳은 절반</mark>이었다</h2>
    <div class="a3">
      <div class="acard">
        <p class="tag">끝 해에 나라보다 젊은 도시</p>
        <p class="num"><b>19</b><span>/ 23곳</span></p>
        """ + _dots(("w", 19), ("e", 4)) + """
        <p class="cap">젊지 않은 4곳은 마드리드 · 방콕 ·<br>멕시코시티 · 부에노스아이레스다.</p>
      </div>
      <div class="acard">
        <p class="tag">10년 사이 더 젊어진 도시</p>
        <p class="num"><b>12</b><span>/ 23곳</span></p>
        """ + _dots(("y", 12), ("s", 8), ("o", 3)) + """
        <p class="leg"><span><i class="y"></i>젊어짐 12</span><span><i class="s"></i>유지 8</span><span><i class="o"></i>늙어짐 3</span></p>
        <p class="cap">서울은 유지였고, 뉴욕 · 멕시코시티 · 방콕은<br>격차가 1%p 이상 올라갔다.</p>
      </div>
      <div class="acard">
        <p class="tag">15~64세가 나라보다 빨리 늘어난 도시</p>
        <p class="num"><b>10</b><span>/ 젊어진 12곳</span></p>
        """ + _dots(("y", 10), ("ye", 2)) + """
        <p class="num two"><b>3</b><span>/ 나머지 11곳</span></p>
        """ + _dots(("s", 3), ("e", 8)) + """
        <p class="cap">찬 점이 15~64세가 나라보다 빨리 늘어난 도시다.</p>
      </div>
    </div>
    <p class="next">도시 전체의 값으로는 어떤 나이가 도시 안 어디에서 늘고 줄었는지 보이지 않는다.<br>질문 2에서는 도시를 도심에서 같은 거리로 잘라 20대와 30대의 움직임을 따라갔다.</p>
  </div>
</section>""")

# 11쪽: 유형별 도시 수를 표로
_rf = load_js("rq2_first.js")["cities"]
_TY = ["도쿄형", "서울형", "런던형", "중간", "20대 순유입이 작은 도시"]
_cnt = lambda first: [sum(1 for c in _rf if bool(c["first"]) == first and c["type"] == t) for t in _TY]
assert _cnt(True) == [3, 3, 4, 2, 1] and _cnt(False) == [17, 13, 4, 7, 19], (_cnt(True), _cnt(False))
resub(r'<p class="fx">30대가 60km 안 전체에서 줄어든.*?</p>', """<div class="tywrap">
          <table class="typetbl">
            <tr><th>유형 <em>도심 30대가 어떻게 됐나</em></th><th class="n">가장 큰 도시<em>13곳</em></th><th class="n">다른 대도시<em>60곳</em></th></tr>
            <tr><td><i style="background:var(--tk)"></i>도쿄형 <em>도심에 남음</em></td><td class="n">3</td><td class="n">17</td></tr>
            <tr><td><i style="background:var(--se)"></i>서울형 <em>바깥 띠에서 늘어남</em></td><td class="n">3</td><td class="n">13</td></tr>
            <tr class="hi"><td><i style="background:var(--ld)"></i>런던형 <em>60km 안 전체에서 줄어듦</em></td><td class="n">4</td><td class="n">4</td></tr>
            <tr><td><i style="background:#8A94A6"></i>중간</td><td class="n">2</td><td class="n">7</td></tr>
            <tr><td><i style="background:#AEB7C4"></i>20대 순유입이 작은 도시</td><td class="n">1</td><td class="n">19</td></tr>
          </table>
          <p class="tycap"><mark class="hl">런던형 8곳 중 4곳</mark>이 가장 큰 도시였다(런던 · 뉴욕 · 파리 · 시드니).</p>
        </div>""")

# 12쪽: 문단을 숫자 + 설명으로
resub(r'<p>도심의 20대 순유입률은.*?</p>', """<table class="c3">
            <tr><th></th><th>도심의 20대 순유입률</th><th>나라 안에서 20대가 빠져나간 곳</th></tr>
            <tr><td class="c tk">도쿄</td><td class="v"><mark class="k"><b>+84%</b></mark><i class="tk" style="width:100%"></i></td><td>일본 시정촌의 <b>93%</b></td></tr>
            <tr><td class="c se">서울</td><td class="v"><mark class="k"><b>+27%</b></mark><i class="se" style="width:32%"></i></td><td>한국 시군의 <b>81%</b></td></tr>
            <tr><td class="c ld">런던</td><td class="v"><mark class="k"><b>+65%</b></mark><i class="ld" style="width:77%"></i></td><td>영국 지방자치단체의 <b>83%</b></td></tr>
          </table>
          <p class="fnote">나라 전체로 보면 20대는 수도로 모였다(2015→2025).</p>""")
resub(r'<p>20대 100명이 들어올 때.*?</p>', """<ul class="facts">
            <li><b><mark class="k">8명</mark></b><span>도심에 20대 100명이 들어올 때 나간 30대<em>20대 55.7만 명 순유입 · 30대 4.5만 명 순유출</em></span></li>
            <li><b>+4.7%</b><span>15~30km의 주거 연면적이 나라보다 더 늘어난 폭<em>30~60km는 +4.4% · 2018→2023</em></span></li>
            <li><b>2.94세</b><span>도심이 나라보다 젊은 정도<em>10년 전에는 1.47세</em></span></li>
            <li><b>8곳</b><span>30대가 가장 많이 늘어난 시정촌 10곳 가운데 도쿄역 60km 안<em>전국 지도에서 도쿄의 30대는 −2%로 거의 그대로</em></span></li>
          </ul>""")
resub(r'<p>도심에서 20대가 27\.1만.*?</p>', """<ul class="facts">
            <li><b>98%</b><span>도심의 20대 순유입에 견준 30대 순유출<em>20대 27.1만 명 순유입 · 30대 26.6만 명 순유출</em></span></li>
            <li><b><mark class="k">77%</mark></b><span>그 30대 순유출에 견준 15~60km의 30대 순유입<em>15~60km 순유입 20.3만 명</em></span></li>
            <li><b>+16.9%</b><span>30~60km의 주택 수가 나라보다 더 늘어난 폭<em>도심은 6.7% 덜 늘었다 · 2015→2025</em></span></li>
            <li><b>70%</b><span>30대가 늘어난 시군의 증가분 가운데 서울시청 60km 안<em>화성 · 하남 · 김포 · 시흥 등</em></span></li>
          </ul>""")
resub(r'<p>도심에서 20대가 39\.4만.*?</p>', """<ul class="facts">
            <li><b>66%</b><span>도심의 20대 순유입에 견준 30대 순유출<em>20대 39.4만 명 순유입 · 30대 26.0만 명 순유출</em></span></li>
            <li><b><mark class="k">27%</mark></b><span>그 30대 순유출에 견준 15~60km의 30대 순유입</span></li>
            <li><b>40%</b><span>런던을 순으로 떠난 30~49세 가운데 60km 밖으로 간 몫<em>2019년 6.1만 명 · 영국 통계청 이동 자료</em></span></li>
            <li><b>+0.4%</b><span>30~60km의 침실 수가 나라보다 더 늘어난 폭<em>나라와 거의 같게 늘었다</em></span></li>
            <li><b>48%</b><span>30대 증가분 가운데 런던에서 150km 넘게 떨어진 곳<em>30대가 늘어난 지방자치단체는 299곳 중 242곳</em></span></li>
          </ul>""")

fix('<h3>서울은 도심에서 30대가 줄고 <mark class="k">30~60km 수도권</mark>에서 늘었다</h3>', '<h3>서울은 도심에서 30대가 줄고<br><mark class="k">30~60km 수도권</mark>에서 늘었다</h3>')

# 13쪽: 상자 글을 뜻 단위로 나눈다. 밝아진 도시의 상자는 조금 커진다(css/talk10.css)
fix('30대도 권역 안에 머물러 <mark class="hl">도심과 15~30km가 함께 젊어졌다</mark><br><span class="s">도심 −1.47 → −2.94 · 15~30km −2.14 → −2.39 · 30~60km는 나라와 비슷(+0.08)</span>',
    '30대도 권역 안에 머물러<br><mark class="hl">도심과 15~30km가 함께 젊어졌다</mark><br><span class="s">도심 −1.47 → −2.94 · 15~30km −2.14 → −2.39<br>30~60km는 나라와 비슷(+0.08)</span>')
fix('도심에서 30대가 줄고 30~60km에서 늘어 <mark class="hl">가장 젊은 곳은 바깥 띠</mark><br><span class="s">30~60km −2.26 · 15~30km −0.73 · 도심 −0.31세</span>',
    '도심에서 30대가 줄고 30~60km에서 늘어<br><mark class="hl">가장 젊은 곳은 바깥 띠</mark><br><span class="s">30~60km −2.26 · 15~30km −0.73 · 도심 −0.31세<br>모두 나라보다 젊다</span>')
fix('20대가 도심을 채우지만 <mark class="hl">30대와 아이 세대는 60km 안에서 줄었다</mark><br><span class="s">도심 −4.78 → −4.47세(덜 젊어짐) · 60km 안 30대 −8%, 아이 −7%(나라 기준 대비)</span>',
    '20대가 도심을 채우지만<br><mark class="hl">30대와 아이 세대는 60km 안에서 줄었다</mark><br><span class="s">도심 −4.78 → −4.47세(덜 젊어짐)<br>60km 안 30대 −8%, 아이 −7%(나라 기준 대비)</span>')


# 16쪽 '두 답을 이으면'(2026-12-13 밤, 현주 지적): 30대가 줄어든 것과 젊어짐의 상관을 보려던 연구가 아니므로
# '관계가 없었다(−0.04)'를 결론 줄에서 빼고, 질문 2에서 본 것(20대가 많이 드는 도시일수록 30대가 더 빠졌고, 30대가 늘어난 곳이 달랐다)으로 바꾼다.
fix("<p><b>도심의 30대가 줄었는지는 도시 전체가 젊어졌는지와 관계가 없었다</b>(상관 −0.04).<br>그 대신 세 도시는 가장 젊은 띠가 달랐다. 도쿄는 도심과 15~30km, 서울은 30~60km, 런던은 도심이다(평균연령 기준).</p>",
    "<p><b>도시끼리 갈린 것은 30대였다.</b> 도심에 20대가 많이 드는 도시일수록 도심의 30대는 더 많이 빠졌다(67곳 상관 −0.49).<br>그 30대가 어디에서 늘었는지는 도시마다 달랐다.<br>도쿄는 도심 가까이에 남았고, 서울은 30~60km에서 늘었고, 런던은 60km 안 전체에서 줄었다.</p>")
fix("맨 아래 줄의 ‘가장 젊은 띠’만 띠 평균연령 − 나라 평균연령으로 본 것이고 45곳으로 검정한 것은 아니다. 끝 해에 도쿄는 도심 −2.94 · 15~30km −2.39세, 서울은 30~60km −2.26세, 런던은 도심 −4.47세다.",
    "도심의 20대와 30대의 상관 −0.49는 73곳에서 6곳을 뺀 67곳의 값이다(11번 화면). 도심 30대 순유입률과 도시 전체의 10년 변화는 45곳에서 관계가 거의 없었다(순위상관 −0.04, 15번 화면).")

for bad in ("18곳", "18개국", "106곳", "16개국 중", "(16개국", "뭄바이", "도쿄도", "그레이터", "뉴욕시", "서울특별시", "9 · 6 · 3", "그 사이 유지",
            "17곳", "17개국 중", "(17개국", "15개국", " 42곳", "(42곳", "겹치는 42곳", " 31곳", "대체로 늙어", "기간은 대부분 2015", "대부분 2015→2025", "84곳", "9 · 5 · 3", "55 · 37", "7 / 9", "뉴욕는", "뉴욕가 ", "뉴욕를", "뉴욕와 ", "마닐라은", "마닐라이 ", "마닐라을", "마닐라과"):
    assert bad not in _vis, (bad, re.findall(".{0,40}%s.{0,30}" % re.escape(bad), _vis, flags=re.S)[:3])

# ---------------------------------------------------------------- 검사
ids = re.findall(r'<section class="sc[^"]*" id="([^"]+)"', html)
assert len(ids) == len(set(ids)) == 25, ids
assert ids.index("refs") == 17 and ids[16] == "next" and ids[-1] == "limits", ids
assert "data-b=" not in html, re.findall(r'.{40}data-b=.{20}', html)[:3]
assert "[발표자 이름]" not in html and "blank-hint" not in html
talk = html[:html.index('id="refs"')]
q1 = talk[talk.index('id="rq1"'):talk.index('id="rq2"')]
for bad in ("도시권", "통근권", "FUA", "서울·인천", "110곳"):
    assert bad not in q1, bad
for cid in ("r1top", "r1how", "r1map", "r2types", "r2first", "storymap", "yt3d", "q12", "r1cmp", "r1scatter"):
    assert html.count('id="%s"' % cid) == 1, cid

# 지도는 처음부터 '10년 변화' 색으로 연다(발표에서 단추를 누르지 않도록)
js = (SITE / "js" / "interactive_v5.js").read_text(encoding="utf-8")
js = once(js, "let met = 'o1';", "let met = 'od';")
# 세 도시 지도: 나라 전체를 보여 주는 시간과 확대 시간을 줄인다(0.9초 + 1.3초 → 0.45초 + 0.95초. 0.2초 + 0.55초는 너무 빨랐다)
js = once(js, "HOLD_MS = 900, ZOOM_MS = 1300;", "HOLD_MS = 450, ZOOM_MS = 950;")
# 106곳 지도: 점에 판정 이름표(jd-y · jd-m · jd-o)를 붙여 화면에 들어올 때 젊어짐 → 유지 → 늙어짐 순으로 나타나게 한다(css/talk10.css)
js = once(js, "L.circleMarker([u.lat, u.lon], { radius: 7, weight: 1.2, color: '#1D2840', fillOpacity: 0.95, fillColor: fill(u) });",
          "L.circleMarker([u.lat, u.lon], { radius: 7, weight: 1.2, color: '#1D2840', fillOpacity: 0.95, fillColor: fill(u), "
          "className: 'jd-' + ({ 젊어짐: 'y', 유지: 'm', 늙어짐: 'o' }[u.judge] || 'm') });")
(SITE / "js" / "interactive_talk10.js").write_text(js, encoding="utf-8")
(SITE / "index_talk10.html").write_text(html, encoding="utf-8")

# ---------------------------------------------------------------- dist_talk10
FILES = {
    "css": ["deck.css", "app.css", "v2.css", "v3.css", "talk10.css"],
    "js": ["interactive_talk10.js", "rq1_largest_sigun.js", "rq2_types_talk10.js", "rq2_first.js", "q12_link.js", "three3d.js", "talk10.js", "present.js"],
    "data": ["world50m.js", "WORLD_ATLAS_LICENSE", "rq1_world_city_talk10.js", "rq2_types.js", "rq2_bands.js", "units_geo.js", "nation_units.js",
             "rq1_largest_sigun_talk10.js", "rq1_allunits.js", "rq2_first.js", "q12_link_talk10.js"],
}
if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
for d, names in FILES.items():
    (DIST / d).mkdir()
    for n in names:
        shutil.copy2(SITE / d / n, DIST / d / n)
shutil.copytree(SITE / "lib", DIST / "lib", ignore=shutil.ignore_patterns(".DS_Store"))
shutil.copy2(SITE / "index_talk10.html", DIST / "index.html")
for ref in re.findall(r'(?:src|href)="((?:css|js|data|lib)/[^"]+)"', html):
    assert (DIST / ref).exists(), ref

print(len(ids), "장:", " ".join(ids))
print("발표 17장 + 참고문헌 1장 + 부록 7장 →", SITE / "index_talk10.html", "/", DIST)
