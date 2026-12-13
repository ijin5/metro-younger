"""index_v4.html에서 index_v5.html을 만든다: 질문 1을 '도시 하나' 단위로만 답한다(2026-12-12 사용자 지시).

v4에는 질문 1 뒤쪽에 OECD 도시권(통근권) 110곳 장 셋과 수도 · 2티어 장이 남아 있었다. v5는
  1. 지표 · 계산 예 장을 도시 하나 단위(서울, 도쿄도)로 고쳐 쓰고
  2. 110곳 통계 · 세계 지도 · 출발점 장을 100만 도시 106곳(가장 큰 도시 18 + 다른 100만 도시 88)으로 바꾸고
     (자료 data/rq1_world_city.js, 계산 analysis/q1_city_units.py. 지도와 산점도 코드는 js/interactive_v3.js를 몇 줄 고친 js/interactive_v5.js)
  3. 수도 · 2티어 장(도시권 값)을 빼고 그 자리에 '도시 하나와 통근권' 비교 한 장을 둔다(견주어 보는 용도, RQ1_CMP를 빼면 없어진다)
  4. 질문과 방식 · 질문 2 첫 장 메모 · 해석 · 한계에 남은 도시권 숫자를 도시 단위 숫자로 바꾼다.
평균연령 차는 팀 비교 사이트의 도시 비교 결과(tables/city_compare.csv)를 가져온 값이다.

순서: python build_v4.py → python build_v5.py.  index_v3.html, index_v4.html은 건드리지 않는다.
"""
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "site_src"
DIST = HERE / "dist"
SEC = re.compile(r'<section class="sc[^"]*" id="([^"]+)"[^>]*>.*?</section>', re.S)


def once(html, old, new):
    n = html.count(old)
    assert n == 1, f"{n}번 나옴: {old[:70]}"
    return html.replace(old, new)


def section(html, sid):
    m = re.search(r'<section class="sc[^"]*" id="%s"[^>]*>.*?</section>' % re.escape(sid), html, re.S)
    assert m, sid
    return m


def swap(html, sid, new):
    m = section(html, sid)
    return html[:m.start()] + new + html[m.end():]


def note(html, sid, new):
    m = section(html, sid)
    s, n = re.subn(r'<aside class="note">.*?</aside>', lambda _: new, m.group(0), flags=re.S)
    assert n == 1, sid
    return html[:m.start()] + s + html[m.end():]


RQ1_EX = '''<section class="sc" id="rq1-ex" data-sec="rq1">
  <div class="in">
    <p class="kicker">3 · 질문 1 · 계산 예와 함께 본 것</p>
    <h2>계산 예: 도쿄도는 ‘젊어짐’, 서울은 ‘유지’로 읽는다</h2>
    <div class="gside" style="grid-template-columns:minmax(0,1fr) 34rem">
      <div class="example">
        <p class="ex-t">도시 하나와 나라의 노년부양비 (2015 → 2025)</p>
        <table>
          <tr><th></th><th class="n">2015</th><th class="n">2025</th></tr>
          <tr><td>도쿄도 노년부양비</td><td class="n">34.6</td><td class="n">35.8</td></tr>
          <tr><td>일본 노년부양비</td><td class="n">42.4</td><td class="n">50.1</td></tr>
          <tr><td><b>격차</b></td><td class="n"><b>−7.78</b></td><td class="n"><b>−14.35</b></td></tr>
          <tr><td>서울 노년부양비</td><td class="n">16.7</td><td class="n">28.8</td></tr>
          <tr><td>한국 노년부양비</td><td class="n">18.0</td><td class="n">31.0</td></tr>
          <tr><td><b>격차</b></td><td class="n"><b>−1.27</b></td><td class="n"><b>−2.13</b></td></tr>
        </table>
        <p class="say" style="margin:1.2rem 0 0">도쿄도는 격차가 <mark data-b="1">6.57%p 벌어져 ‘젊어짐’</mark>이다. 서울도 나라보다 덜 늙었지만 격차는 0.86%p 벌어지는 데 그쳐 <mark data-b="2">‘유지’</mark>로 읽는다.</p>
      </div>
      <div>
        <p class="tag"><mark data-b="3">같은 질문을 다른 각도에서 함께 보았다</mark></p>
        <ul class="mini fx" data-b="3">
          <li><b>같은 나라의 다른 100만 도시 88곳</b>가장 큰 도시만 젊어지는지</li>
          <li><b>나이대별 인구 증가율</b>15~64세가 더 늘어서인지, 65세 이상이 덜 늘어서인지</li>
          <li><b>평균연령 차</b>지표를 바꿔도 같은 방향인지 (±0.3세)</li>
          <li><b>출발점과 변화의 관계</b>처음에 젊었던 곳이 더 젊어지는지 (β-수렴)</li>
        </ul>
      </div>
    </div>
  </div>
  <aside class="note"><p>도쿄도는 도 전체를, 서울은 서울특별시를 한 단위로 본다. 나라 값은 그 나라 기초 단위를 모두 더한 값이다. 평균연령 차(도시 평균연령 − 나라 평균연령)로 보면 서울은 +0.13세에서 −0.50세로 0.64세 내려가 젊어짐이고(±0.3세), 도쿄도는 −1.31세에서 −2.40세로 내려갔다.</p><p>출발점과 변화의 관계는 10년 변화를 처음 해 격차에 회귀한 기울기로 보았다(Barro &amp; Sala-i-Martin 1992; Kashnitsky 외 2017).</p></aside>
</section>'''

RQ1_SEEN = '''<section class="sc alt" id="rq1-seen" data-sec="rq1">
  <div class="in">
    <p class="kicker">3 · 질문 1 · 다른 100만 도시까지 넣은 106곳</p>
    <h2>다른 100만 도시까지 넣어도 대부분 나라보다 젊었고, 10년 사이 더 젊어진 곳은 절반이었다</h2>
    <div class="stats">
      <div class="stat"><b><mark data-b="1">85 / 106</mark></b><span>끝 해에 나라보다 젊은 도시</span></div>
      <div class="stat"><b><mark data-b="2">55 · 38 · 13</mark></b><span>10년 동안 젊어짐 · 유지 · 늙어짐 (±1%p)</span></div>
      <div class="stat dm" data-b="3"><b>63 · 23 · 20</b><span>기준을 ±0.5%p로 했을 때</span></div>
      <div class="stat dm" data-b="3"><b>33 · 68 · 5</b><span>기준을 ±2%p로 했을 때</span></div>
    </div>
    <p class="say">가장 큰 도시 18곳에, 시 · 군 크기 단위로 잰 8개국의 다른 100만 도시 88곳을 더했다. 나라와의 차이가 더 벌어진 곳은 55곳이었고, 38곳은 그대로, 13곳은 나라 쪽으로 늙어 갔다. 100만 도시가 두 곳 이상인 <mark data-b="4">8개국 중 6개국</mark>은 같은 나라 안에서도 판정이 섞였다. 독일과 스페인만 모두 젊어짐이었다.</p>
  </div>
  <aside class="note"><p>나라별 판정(젊어짐 · 유지 · 늙어짐): 미국 47곳 22 · 19 · 6, 일본 12곳 8 · 3 · 1, 한국 10곳 4 · 3 · 3, 캐나다 8곳 5 · 2 · 1, 영국 7곳 3 · 4 · 0, 독일 5곳 5 · 0 · 0, 호주 5곳 3 · 2 · 0, 스페인 2곳 2 · 0 · 0. 106곳 중 47곳이 미국이라, 미국을 빼고도 세었다. 59곳 중 48곳이 나라보다 젊고 판정은 33 · 19 · 7이다.</p><p>다른 100만 도시는 끝 해 인구가 100만 명 이상인 단위다. 미국은 카운티(뉴욕시는 하나)라 로스앤젤레스 카운티처럼 여러 시를 묶은 곳이 있고, 코네티컷은 주 전체가 한 단위라 뺐다. 도 · 주 단위인 8개국은 가장 큰 도시만 넣었다.</p></aside>
</section>'''

RQ1_BETA = '''<section class="sc alt" id="rq1-beta" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 출발점과 변화</p>
    <h2>처음에 젊었던 도시가 더 젊어졌는지는 <mark data-b="3">지표에 따라 달랐다</mark></h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1scatter"></div>
        <figcaption>가로: 처음 해 노년부양비 격차, 세로: 10년 변화. 점 하나가 도시 하나(106곳). 가운데 띠는 ±1%p, 선은 최소제곱 회귀선.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">처음 해 격차 → 10년 변화의 기울기</p><div class="big"><mark data-b="1">+0.12</mark></div><p class="small" style="margin:0">95% 구간 +0.02 ~ +0.23 (도시를 다시 뽑는 부트스트랩 1만 회), 상관 0.24</p></div>
        <p>격차(%p)로 보면 처음에 젊었던 도시가 <mark data-b="2">조금 더 젊어지는 쪽</mark>이었다.</p>
        <p class="fx" data-b="3">도시와 나라 노년부양비의 비율로 다시 보면 기울기가 −0.15(95% 구간 −0.23 ~ −0.08)로 반대였다. 격차는 나라의 노년부양비가 오르면 비율이 같아도 벌어진다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>비율 계산은 처음 해 ln(도시 ÷ 나라 노년부양비)에 그 10년 변화를 회귀한 것이다(상관 −0.37). 비율이 낮아진 도시는 106곳 중 52곳이다. 가장 큰 도시 18곳만으로는 격차 기울기가 +0.04(95% 구간 −0.30 ~ +0.49)였다.</p></aside>
</section>'''

RQ1_CMP = '''<section class="sc" id="rq1-cmp" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 견주어 보기 · 도시 하나와 통근권</p>
    <h2>같은 도시를 통근권까지 넓혀 재면 <mark data-b="1">13곳 중 4곳의 판정이 달라졌다</mark></h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1cmp"></div>
        <figcaption>찬 점은 도시 하나의 10년 변화, 빈 마름모는 같은 도시를 OECD가 정한 통근권으로 넓힌 값. 두 값이 모두 있는 13곳. 이름 앞 ●는 시 · 군 크기 단위로 잰 나라. 가운데 띠는 ±1%p.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">판정이 같은 곳</p><div class="big"><mark data-b="1">9 / 13</mark></div><p class="small" style="margin:0">달라진 곳은 서울 · 토론토 · 마드리드 · 뉴욕이다.</p></div>
        <p>서울은 도시 하나로 −0.9%p(유지), 서울 · 인천 · 경기 통근권으로 −1.1%p(젊어짐)다. 뉴욕은 시로 +1.0%p(늙어짐), 통근권으로 −0.5%p(유지)다.</p>
        <p class="fx" data-b="2">토론토(−4.0 대 −0.8%p)와 마드리드(−3.1 대 +0.2%p)는 도시 하나가 통근권보다 더 젊어졌다. 도쿄도도 −6.6%p로 통근권(−2.4%p)보다 크게 내려갔다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>통근권 값은 OECD Regions and Cities의 기능적 도시권(FUA) 노년부양비다. 기간이 대부분 2013→2023이라 도시 단위 계산(대부분 2015→2025)과 2년 어긋나고, 토론토 통근권은 2011→2021이다. 질문 1은 도시 하나 단위로 답했다. 이 장은 단위를 바꾸면 판정이 얼마나 달라지는지 견주어 본 것이다.</p></aside>
</section>'''

RQ1_NOTE = '<aside class="note"><p><b>단위</b> 도시는 서울, 도쿄도, 그레이터 런던처럼 도시 하나다. 나라마다 가장 작은 기초 단위를 쓰고 공식 대도시는 하나로 묶었다(한국 시군 161곳, 일본 시정촌, 미국 카운티 등). 자료는 각국 통계청의 기초 단위 연령별 인구다.</p><p><b>근거</b> 노년부양비는 인구 고령화를 나타낼 때 쓰는 기본 지표다(Preston, Himes &amp; Eggers 1989). 도시 값을 나라 값과 견주는 방식은 OECD 『Regions and Cities at a Glance 2024』를, 지역과 나라의 고령화 격차가 좁혀지는지 보는 방식은 Kashnitsky 외(2017)를 따랐다.</p><p><b>±1%p 기준</b> 작은 오르내림을 변화로 읽지 않으려고 둔 기준이다.</p><p><b>다른 지표</b> 총부양비는 (0~14세 + 65세 이상) ÷ 15~64세 × 100이다. 100만 도시 106곳에서 끝 해에 나라보다 낮은 곳은 92곳(노년부양비 85곳), 10년 판정은 61 · 24 · 21(노년부양비 55 · 38 · 13)이다. 평균연령 차는 팀 비교 사이트의 도시 비교 값(도시 평균연령 − 나라 평균연령)이고, 가장 큰 도시 18곳 중 16곳에서 노년부양비 격차와 같은 방향으로 움직였다. 방향이 다른 곳은 파리와 런던이다.</p></aside>'

REPLACE = [
    # 질문과 방식
    ('<p class="kicker">질문 1 · 도시권 전체</p>', '<p class="kicker">질문 1 · 도시 전체</p>'),
    ('<mark data-b="1">도시권과 나라의 노년부양비 차이</mark>가', '<mark data-b="1">도시와 나라의 노년부양비 차이</mark>가'),
    ('<dt>살펴본 자료</dt><dd>나라별 가장 큰 도시 18곳(18개국, 시 경계)을 먼저 보고, 통근권으로 넓힌 OECD 도시권 110곳(22개국)과 나라별 수도 · 2티어 도시 60곳(24개국)에 견주었다. 보조 16곳은 각국 통계청 평균연령이다</dd>',
     '<dt>살펴본 자료</dt><dd>나라별 가장 큰 도시 18곳(18개국)을 서울 · 도쿄도처럼 도시 하나 단위로 먼저 보고, 같은 나라의 다른 100만 도시 88곳(8개국)과 견주었다. 자료는 각국 통계청의 기초 단위 연령별 인구다</dd>'),
    # 질문 1 · 지표
    ('<mark data-b="2">도시권 노년부양비 − 나라 노년부양비</mark>', '<mark data-b="2">도시 노년부양비 − 나라 노년부양비</mark>'),
    ('OECD 『Regions and Cities at a Glance 2024』의 도시권-나라 비교', '도시 값을 나라 값과 견주는 방식(OECD 『Regions and Cities at a Glance 2024』)'),
    ('0~14세를 더한 총부양비로 계산하면 가장 큰 도시 18곳 모두 나라보다 낮고 10년 판정은 9 · 2 · 7이다. OECD 도시권 110곳으로는 83곳이 나라보다 낮고 판정은 50 · 33 · 27이다.',
     '0~14세를 더한 총부양비로 계산하면 가장 큰 도시 18곳 모두 나라보다 낮고 10년 판정은 9 · 2 · 7이다. 평균연령 차(±0.3세)로 세면 8 · 4 · 6이다.'),
    # 가장 큰 도시 18곳
    ('<div class="stat dm" data-b="3"><b>11 · 1 · 6</b><span>기준을 ±0.5%p로 했을 때 (±2%p는 6 · 11 · 1)</span></div>',
     '<div class="stat dm" data-b="3"><b>8 · 4 · 6</b><span>평균연령 차로 셀 때 (±0.3세)</span></div>'),
    ('<p>총부양비로 세면 18곳 모두 나라보다 낮고, 10년 판정은 9 · 2 · 7이다. 같은 도시를 OECD 도시권(통근권)으로 넓혀 계산한 값이 있는 13곳 가운데 9곳은 판정이 같았다. 달라진 곳은 서울(시 −0.9 유지, 도시권 −1.1 젊어짐), 토론토(시 −4.0 젊어짐, 도시권 −0.8 유지), 마드리드(시 −3.1 젊어짐, 도시권 +0.2 유지), 뉴욕(시 +1.0 늙어짐, 도시권 −0.5 유지)이다.</p>',
     '<p>기준을 ±0.5%p로 하면 11 · 1 · 6, ±2%p로 하면 6 · 11 · 1이다. 총부양비로 세면 18곳 모두 나라보다 낮고 10년 판정은 9 · 2 · 7이다. 평균연령 차(도시 − 나라, 팀 비교 사이트의 도시 비교)로는 끝 해에 나라보다 젊은 곳이 10곳이고 10년 판정은 8 · 4 · 6이다. 서울은 +0.13세에서 −0.50세로 내려가 젊어짐이고, 런던은 −4.05세에서 −3.65세로 올라 늙어짐이다.</p>'),
    ('0.9%p 벌어져 유지 판정이다.</p>', '0.9%p 벌어져 유지 판정이다. 평균연령 차로는 +0.13세에서 −0.50세로 내려갔다.</p>'),
    ('<p>서울을 서울 · 인천 · 경기 통근권을 묶은 OECD 도시권으로 넓히면 10년 변화는 −1.1%p(젊어짐)다. 기간은 2013→2023으로 시 단위 계산(2015→2025)과 다르다.</p>', ''),
    # 세계 지도
    ('그 도시권의 노년부양비(도시·나라), 격차, 10년 변화와 판정이 나온다.', '그 도시의 노년부양비(도시 · 나라), 격차, 10년 변화와 판정이 나온다.'),
    ('<figcaption>OECD 도시권(FUA) 110곳과 OECD 값이 없는 보조 16곳(속 빈 회색 원). 대부분 2013→2023. 자료: OECD Regions and Cities</figcaption>',
     '<figcaption>가장 큰 도시 18곳과 시 · 군 크기 단위 8개국의 다른 100만 도시 88곳. 기간은 나라마다 가장 최근 해와 그 10년 전. 자료: 각국 통계청 기초 단위 연령별 인구(팀 비교 사이트)</figcaption>'),
    ('<aside class="note"><p>튀르키예·아르헨티나·남아공·그리스는 OECD 지역(TL2·TL3) 값이다. 지도는 클릭한 뒤에 휠로 확대된다.</p></aside>',
     '<aside class="note"><p>점의 위치는 시청 근처의 대략 값이다. 미국은 카운티 단위라 점이 47곳으로 가장 많다. 지도는 클릭한 뒤에 휠로 확대된다.</p></aside>'),
    # 소결
    ('나머지 9곳 가운데 8곳은 나라보다 느리게 늘었다. 통근권으로 넓힌 OECD 도시권 110곳에서도 더 젊어진 곳은 46곳이었다.</p>',
     '나머지 9곳 가운데 8곳은 나라보다 느리게 늘었다. 다른 100만 도시까지 넣은 106곳에서는 55곳이 더 젊어졌고, 한국에서는 용인 · 수원이 젊어지고 부산 · 대구 · 울산이 늙어 갔다.</p>'),
    # 질문 2 첫 장 메모
    ('<p>도시권 평균 뒤에서 어떤 나이가 어디로 움직였는지를 보았다. 질문 1에서 나눈 도시권 유형으로는 이 차이가 갈리지 않았다. 질문 2의 세 모습과 질문 1의 유형이 모두 있는 18곳을 겹쳐 보면, 세 모습 모두 ‘처음부터 젊고 더 젊어진’ 도시권이 가장 많았다(4 · 3 · 4곳).</p>',
     '<p>질문 1의 도시 전체 값 뒤에서 어떤 나이가 어디로 움직였는지를 보았다. 질문 1의 가장 큰 도시 18곳 가운데 질문 2 표본에도 있는 8곳은 판정이 갈렸다(젊어짐 도쿄 · 파리 · 시드니 · 런던, 유지 서울 · 마닐라, 늙어짐 뉴욕 · 방콕).</p>'),
    # 해석
    ('통근권으로 넓힌 OECD 도시권 110곳에서는 89곳이 나라보다 젊었지만, 10년 동안 차이가 더 벌어진 곳은 46곳이었다(그대로 46 · 늙어 감 18). 처음 해 격차와 10년 변화 사이의 기울기는 −0.015로 0에 가까웠고, 같은 나라 안에서도 판정이 갈렸다.',
     '다른 100만 도시까지 넣은 106곳에서는 85곳이 나라보다 젊었고, 10년 동안 차이가 더 벌어진 곳은 55곳이었다(그대로 38 · 늙어 감 13). 같은 나라 안에서도 판정이 갈렸다.'),
    ('‘젊다’는 한 해에 찍은 사진(2023년에 나라보다 젊은가)이고', '‘젊다’는 한 해에 찍은 사진(끝 해에 나라보다 젊은가)이고'),
    ('2023년에 나라보다 젊은 도시권은 110곳 중 89곳으로 흔했지만, 10년 사이 차이가 더 벌어진 곳은 46곳으로 절반이 안 되었다.',
     '끝 해에 나라보다 젊은 도시는 106곳 중 85곳으로 흔했지만, 10년 사이 차이가 더 벌어진 곳은 55곳으로 절반 남짓이었다.'),
    ('쏠림도 수렴도 뚜렷하지 않았다(기울기 −0.015, 95% 구간 −0.13 ~ +0.10).',
     '격차로는 처음에 젊었던 도시가 조금 더 젊어졌지만(기울기 +0.12, 95% 구간 +0.02 ~ +0.23), 비율로 보면 방향이 반대였다(−0.15). 쏠림이라고도 수렴이라고도 하기 어려웠다.'),
    ('16개국 중 10개국에서 판정이 섞였고, 수도와 2티어 도시의 판정이 모두 같은 나라는 23개국 중 12개국이었다.',
     '100만 도시가 두 곳 이상인 8개국 중 6개국에서 판정이 섞였다. 한국은 용인 · 수원이 젊어지고 서울은 유지, 부산 · 대구 · 울산은 늙어 갔다.'),
    # 한계
    ('OECD 도시권, 행정 시, 60km 원은 서로 범위가 다르다.',
     '질문 1의 시 경계와 질문 2의 60km 원은 범위가 다르고, 시 경계는 나라마다 넓이가 다르다. 격차(%p)는 나라의 부양비가 오르면 도시와 나라의 비율이 같아도 벌어진다.'),
    # 자료와 그림
    ('<script src="data/rq1_world.js"></script>', '<script src="data/rq1_world_city.js"></script>'),
    ('<script src="data/rq1_core.js"></script>\n', ''),
    ('<script src="js/interactive_v3.js"></script>', '<script src="js/interactive_v5.js"></script>'),
]

# js/interactive_v3.js(현주 판)에서 도시권 자료에 묶인 몇 줄만 고쳐 js/interactive_v5.js를 만든다
JS_REPLACE = [
    ("'경계: Natural Earth (world-atlas) · 값: OECD Regions and Cities'", "'경계: Natural Earth (world-atlas) · 값: 각국 통계청 기초 단위 연령별 인구'"),
    ("<span class=\"m\">${esc(u.en)} · ${esc(u.country)}</span>", "<span class=\"m\">${esc([u.en, u.country].filter(Boolean).join(' · '))}</span>"),
    ("<div class=\"m\">OECD ${u.src === 'REG' ? '지역(TL2·TL3)' : '도시권(FUA)'} ${esc(u.code)} · ${esc(u.period)}</div>",
     "<div class=\"m\">${esc(u.unit_kind)} · ${esc(u.period)}</div>"),
    ("      box.insertAdjacentHTML('beforeend', `<div class=\"sw\"><i style=\"background:#fff;border:2.2px solid #7C8798\"></i>보충 16곳",
     "      if (D.aux.length) box.insertAdjacentHTML('beforeend', `<div class=\"sw\"><i style=\"background:#fff;border:2.2px solid #7C8798\"></i>보충 16곳"),
    ("    // 최소제곱 회귀선: 10년 변화 = −0.649 − 0.0147 × 처음 격차 (110곳, Claude Science 셀에서 계산)\n    const A = -0.649, B = -0.0147;",
     "    // 최소제곱 회귀선의 절편과 기울기는 자료 파일에서 읽는다(analysis/q1_city_units.py가 계산)\n    const A = window.RQ1W.meta.fit.a, B = window.RQ1W.meta.fit.b;"),
    ("'처음 해 노년부양비 격차 (도시권 − 나라, %p)'", "'처음 해 노년부양비 격차 (도시 − 나라, %p)'"),
    ("formatter: '기울기 −0.015',", "formatter: '기울기 ' + sg(B, 2),"),
]


def main():
    html = (SRC / "index_v4.html").read_text(encoding="utf-8")
    n0 = len(SEC.findall(html))
    for old, new in REPLACE:
        html = once(html, old, new)
    html = note(html, "rq1", RQ1_NOTE)
    html = swap(html, "rq1-ex", RQ1_EX)
    html = swap(html, "rq1-seen", RQ1_SEEN)
    html = swap(html, "rq1-beta", RQ1_BETA)
    html = swap(html, "rq1-core", RQ1_CMP)
    ids = [m.group(1) for m in SEC.finditer(html)]
    assert len(ids) == n0 and len(set(ids)) == len(ids), (n0, len(ids))
    # 견주어 보는 장(rq1-cmp)을 뺀 질문 1에는 도시권 자료의 흔적이 없어야 한다
    q1 = "".join(m.group(0) for m in SEC.finditer(html) if m.group(1).startswith("rq1") and m.group(1) != "rq1-cmp")
    left = [w for w in ("110곳", "FUA", "2티어", "서울·인천") if w in q1]
    assert not left, left
    (SRC / "index_v5.html").write_text(html, encoding="utf-8")

    js = (SRC / "js" / "interactive_v3.js").read_text(encoding="utf-8")
    for old, new in JS_REPLACE:
        js = once(js, old, new)
    (SRC / "js" / "interactive_v5.js").write_text(js, encoding="utf-8")

    shutil.copy2(SRC / "index_v5.html", DIST / "index_v5.html")
    for sub, name in [("data", "rq1_world_city.js"), ("data", "rq1_largest_sigun.js"), ("js", "rq1_largest_sigun.js"), ("js", "interactive_v5.js")]:
        shutil.copy2(SRC / sub / name, DIST / sub / name)
    print(len(ids), "장:", " ".join(ids))
    print("질문 1에 남은 '도시권':", q1.count("도시권"), "/ 전체:", html.count("도시권"))


if __name__ == "__main__":
    main()
