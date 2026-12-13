"""index_v3.html(현주 12-07 최종본 + 제1도시 4장)에서 제1도시 중심 구성안 index_v4.html을 만든다.

바꾸는 것
  1. 질문 1의 장 순서: 지표 → 계산 예 → 가장 큰 도시 18곳(4장) → 통근권으로 넓힌 110곳(3장) → 수도와 2티어 → 소결
  2. 가장 큰 도시 4장은 시·군 방식 단위(시 경계)로 다시 계산한 값으로 통째로 바꿈
     (계산 analysis/q1_largest_sigun.py, 자료 data/rq1_largest_sigun.js, 그림 js/rq1_largest_sigun.js)
  3. 표지 · 질문과 방식 · 질문 1 소결 · 해석(질문 1)의 글을 가장 큰 도시 중심으로 고침
  4. 질문 2에 '가장 큰 도시 13곳과 다른 대도시 60곳' 장을 하나 더함(자료 data/rq2_first.js, 그림 js/rq2_first.js)

2026-12-12 이전 판(가장 큰 도시를 OECD 도시권 22곳으로 계산)은 build_v4_fua.py와 site_src/index_v4_fua.html에 그대로 두었다.

index_v3.html은 건드리지 않는다. 바꿀 문장을 원문에서 정확히 한 번 찾지 못하면 멈춘다(현주 판이 또 바뀌면 여기서 걸린다).
쓰기: python build_v4.py  →  site_src/index_v4.html, dist/index_v4.html과 새 자료 · 그림 파일(dist/data, dist/js)
"""
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "site_src"
DIST = HERE / "dist"

Q1_ORDER = ["rq1", "rq1-ex", "rq1-top", "rq1-top2", "rq1-how", "rq1-share",
            "rq1-seen", "rq1-map", "rq1-beta", "rq1-core", "rq1-ans"]

REPLACE = [
    # 표지
    ('나라 전체가 늙어 가는 가운데, 나라의 대도시는 <mark data-b="1">상대적으로 젊어지고</mark> 있을까. 같은 세계 대도시인데 나이 변화가 서로 다르다면, 도시 안에서 <mark data-b="2">어떤 나이가 어디로 움직였기</mark> 때문일까.',
     '나라 전체가 늙어 가는 가운데, 나라에서 가장 큰 도시는 <mark data-b="1">상대적으로 젊어지고</mark> 있을까. 젊어졌다면 도시 안에서 <mark data-b="2">어떤 나이가 어디로 움직였고</mark>, 다른 대도시와는 무엇이 달랐을까.'),
    ('<a href="#rq1"><span>질문 1</span>세계 대도시는 나라보다 젊어지는가</a>',
     '<a href="#rq1"><span>질문 1</span>나라에서 가장 큰 도시는 나라보다 젊어지는가</a>'),
    ('<a href="#rq2"><span>질문 2</span>같은 세계 대도시인데 왜 나이 변화가 다른가</a>',
     '<a href="#rq2"><span>질문 2</span>가장 큰 도시와 다른 대도시는 도시 안에서 무엇이 달랐는가</a>'),
    # 질문과 방식
    ('<h3>세계 대도시는 나라보다 젊어지는가</h3>',
     '<h3>나라에서 가장 큰 도시는 나라보다 젊어지는가</h3>'),
    ('<dt>살펴본 자료</dt><dd>OECD 도시권 110곳(22개국), 나라별 수도와 2티어 도시 60곳(24개국), 보조 16곳(각국 통계청 평균연령)</dd>',
     '<dt>살펴본 자료</dt><dd>나라별 가장 큰 도시 18곳(18개국, 시 경계)을 먼저 보고, 통근권으로 넓힌 OECD 도시권 110곳(22개국)과 나라별 수도 · 2티어 도시 60곳(24개국)에 견주었다. 보조 16곳은 각국 통계청 평균연령이다</dd>'),
    ('<h3>같은 세계 대도시인데 왜 나이 변화가 다른가</h3>',
     '<h3>가장 큰 도시와 다른 대도시는 도시 안에서 무엇이 달랐는가</h3>'),
    ('<dt>살펴본 자료</dt><dd>대도시권 73곳의 기초 단위 연령별 인구,',
     '<dt>살펴본 자료</dt><dd>대도시권 73곳(나라별 가장 큰 도시 13곳과 다른 대도시 60곳)의 기초 단위 연령별 인구,'),
    # 질문 1 · 지표
    ('<p class="kicker">3 · 질문 1 · 세계 대도시는 나라보다 젊어지는가</p>',
     '<p class="kicker">3 · 질문 1 · 나라에서 가장 큰 도시는 나라보다 젊어지는가</p>'),
    ('나라 안에서 대도시가 상대적으로 젊어지는지 늙어 가는지 이해하기 위해',
     '나라에서 가장 큰 도시가 나라보다 젊어지는지 늙어 가는지 이해하기 위해'),
    ('0~14세를 더한 총부양비로 계산해도 나라보다 낮은 곳 83 / 110, 10년 판정 50 · 33 · 27로 결론은 같았다.',
     '0~14세를 더한 총부양비로 계산하면 가장 큰 도시 18곳 모두 나라보다 낮고 10년 판정은 9 · 2 · 7이다. OECD 도시권 110곳으로는 83곳이 나라보다 낮고 판정은 50 · 33 · 27이다.'),
    # 질문 1 · 110곳
    ('<p class="kicker">3 · 질문 1 · 무엇이 보였나</p>',
     '<p class="kicker">3 · 질문 1 · 통근권으로 넓힌 OECD 도시권 110곳</p>'),
    ('<h2>대부분 나라보다 젊었지만, 10년 사이 모두 더 젊어진 것은 아니었다</h2>',
     '<h2>단위를 통근권으로 넓히고 다른 대도시까지 넣어도, 10년 사이 모두 더 젊어진 것은 아니었다</h2>'),
    ('나라와의 차이가 더 벌어진 곳은 110곳 중 46곳이었다. 46곳은 그대로였고 18곳은 오히려 나라 쪽으로 늙어 갔다. 기준을 바꿔도',
     '도시를 통근권까지 넓힌 OECD 도시권 110곳(22개국)에서 나라와의 차이가 더 벌어진 곳은 46곳이었다. 46곳은 그대로였고 18곳은 오히려 나라 쪽으로 늙어 갔다. 이 단위에서 늙어 간 18곳은 모두 그 나라의 둘째 이하 도시권이었다. 기준을 바꿔도'),
    # 질문 1 · 소결
    ('<p class="say">세계 대도시는 대체로 나라보다 젊었지만(<mark data-b="1">110곳 중 89곳</mark>), 10년 사이 <mark data-b="2">모두 더 젊어진 것은 아니었다</mark>(젊어짐 46 · 유지 46 · 늙어짐 18). 같은 나라 안에서도 판정이 갈렸고, 출발점과 변화 사이의 관계도 뚜렷하지 않았다.</p>',
     '<p class="say">나라에서 가장 큰 도시는 대체로 나라보다 젊었고(<mark data-b="1">18곳 중 14곳</mark>), 10년 사이 <mark data-b="2">9곳이 더 젊어졌다</mark>(유지 6 · 늙어짐 3). 서울은 유지였고, 뉴욕시 · 멕시코시티 · 방콕은 나라 쪽으로 늙어 갔다.</p>'),
    ('<p class="say fx" data-b="3">나라마다 가장 큰 도시 하나만 보면 22곳 중 <mark data-b="3">15곳이 더 젊어졌고 늙어 간 곳은 없었다</mark>. 늙어 간 18곳은 모두 둘째 이하 도시였고, 가장 큰 도시의 젊어짐은 주로 15~64세가 나라보다 빨리 늘어난 데서 왔다.</p>',
     '<p class="say fx" data-b="3">젊어진 9곳 가운데 7곳은 <mark data-b="3">15~64세가 나라보다 빨리 늘었고</mark>, 나머지 9곳 가운데 8곳은 나라보다 느리게 늘었다. 통근권으로 넓힌 OECD 도시권 110곳에서도 더 젊어진 곳은 46곳이었다.</p>'),
    ('<p class="next fx" data-b="4">도시권 전체의 평균만으로는 이 차이가 어디서 오는지 보이지 않아, 질문 2에서 <mark data-b="4">도시 안을 들여다보았다</mark>.</p>',
     '<p class="next fx" data-b="4">도시 전체의 값으로는 15~64세 가운데 어떤 나이가 도시 안 어디에서 늘고 줄었는지 보이지 않는다. 질문 2에서는 가장 큰 도시와 다른 대도시를 함께 놓고 <mark data-b="4">도시 안을 들여다보았다</mark>.</p>'),
    # 질문 2
    ('<p class="kicker">4 · 질문 2 · 같은 세계 대도시인데 왜 나이 변화가 다른가</p>',
     '<p class="kicker">4 · 질문 2 · 가장 큰 도시와 다른 대도시는 도시 안에서 무엇이 달랐는가</p>'),
    # 해석 · 질문 1
    ('110곳 중 89곳이 나라보다 젊었지만, 10년 동안 차이가 더 벌어진 곳은 46곳이었다(그대로 46 · 늙어 감 18).',
     '나라에서 가장 큰 도시 18곳은 14곳이 나라보다 젊었고, 9곳이 10년 동안 더 젊어졌다(그대로 6 · 늙어 감 3). 통근권으로 넓힌 OECD 도시권 110곳에서는 89곳이 나라보다 젊었지만, 10년 동안 차이가 더 벌어진 곳은 46곳이었다(그대로 46 · 늙어 감 18).'),
    # 새 자료와 그림
    ('<script src="data/rq1_largest.js"></script>\n<script src="data/rq1_largest_more.js"></script>',
     '<script src="data/rq1_largest_sigun.js"></script>'),
    ('<script src="js/rq1_largest.js"></script>',
     '<script src="js/rq1_largest_sigun.js"></script>\n<script src="data/rq2_first.js"></script>\n<script src="js/rq2_first.js"></script>'),
]

RQ2_FIRST = '''<!-- 추가(2026-12-12): 질문 2 표본을 나라별 가장 큰 도시 13곳과 다른 대도시 60곳으로 나눠 봄. 계산 analysis/q2_first_vs_rest.py, 자료 data/rq2_first.js -->
<section class="sc alt" id="rq2-first" data-sec="rq2">
  <div class="in fill">
    <p class="kicker">4 · 질문 2 · 가장 큰 도시 13곳과 다른 대도시 60곳</p>
    <h2>가장 큰 도시는 다른 대도시보다 <mark data-b="1">도심에 20대가 더 많이 들었고</mark>, <mark data-b="3">런던형</mark>이 많았다</h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r2first"></div>
        <figcaption>점 하나가 도시 하나(73곳). 이름표가 붙은 찬 점은 나라에서 가장 큰 도시 13곳, 빈 점은 다른 대도시 60곳이고 색은 유형이다. 점선은 유형을 나눈 문턱.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">도심 20대 순유입률의 중앙값</p><div class="big"><mark data-b="1">+34% 대 +18%</mark></div><p class="small" style="margin:0">가장 큰 도시 13곳 대 다른 대도시 60곳. 차이의 95% 구간은 +0.1 ~ +47.4%p(부트스트랩 1만 회). 도심 20대가 +10% 이상인 곳은 13곳 중 12곳, 60곳 중 41곳이다.</p></div>
        <p>도심 30대는 가장 큰 도시 13곳 모두에서 빠졌다(다른 대도시는 60곳 중 51곳). 중앙값은 <mark data-b="2">−12.5% 대 −5.5%</mark>였고, 차이의 95% 구간은 −12.4 ~ +2.6%p로 0을 걸쳤다.</p>
        <p class="fx" data-b="3">30대가 권역 밖으로 나가는 <mark data-b="3">런던형 8곳 중 4곳</mark>이 가장 큰 도시였다(런던 · 뉴욕 · 파리 · 시드니). 가장 큰 도시의 유형은 도쿄형 3 · 서울형 3 · 런던형 4 · 중간 2 · 20대 순유입이 작은 도시 1이고, 다른 대도시는 17 · 13 · 4 · 7 · 19였다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>가장 큰 도시 13곳 가운데 질문 1의 18곳과 겹치는 곳은 도쿄 · 서울 · 런던 · 뉴욕 · 파리 · 시드니 · 방콕 · 마닐라 8곳이다. 빈 · 브뤼셀 · 스톡홀름 · 코펜하겐 · 아테네는 질문 1의 시 단위 자료에 없는 나라의 도시다. 독일과 스페인은 베를린과 마드리드가 질문 2 표본에 없어 다른 대도시만 있다. 겹치는 8곳의 질문 1 판정은 도쿄 −6.6 · 파리 −2.3 · 시드니 −1.4 · 런던 −1.0%p(젊어짐), 서울 −0.9 · 마닐라 +0.5%p(유지), 뉴욕 +1.0 · 방콕 +2.8%p(늙어짐)이다.</p><p>질문 1은 시 경계 안의 값이고 질문 2는 도심에서 60km까지의 원이라, 같은 도시라도 재는 범위가 다르다. 13곳뿐이라 구간이 넓다. 13곳만으로 본 도심 20대와 30대 순유입률의 상관은 −0.39(95% 구간 −0.91 ~ +0.17)로, 73곳 전체(−0.49)와 방향이 같다.</p><p>다른 대도시 가운데 런던형은 로스앤젤레스 · 시카고 · 샌프란시스코 · 뮌헨이다. 유형 문턱은 정수 %로 반올림해 적용했다.</p></aside>
</section>

'''

# 가장 큰 도시 4장: 시·군 방식 단위(시 경계)로 다시 계산한 값. 숫자는 analysis/q1_largest_sigun.json과 맞춘다
NEW_SEC = {
"rq1-top": '''<section class="sc" id="rq1-top" data-sec="rq1">
  <!-- 2026-12-12 다시 계산: 나라별 가장 큰 도시 18곳, 시·군 방식 단위. 계산 analysis/q1_largest_sigun.py, 자료 data/rq1_largest_sigun.js -->
  <div class="in">
    <p class="kicker">3 · 질문 1 · 무엇이 보였나 · 나라별 가장 큰 도시 18곳</p>
    <h2>나라에서 가장 큰 도시는 <mark data-b="1">대체로 나라보다 젊었고</mark>, 10년 사이 <mark data-b="2">절반이 더 젊어졌다</mark></h2>
    <div class="stats">
      <div class="stat"><b><mark data-b="1">14 / 18</mark></b><span>끝 해에 나라보다 젊은 가장 큰 도시</span></div>
      <div class="stat"><b><mark data-b="2">9 · 6 · 3</mark></b><span>10년 동안 젊어짐 · 유지 · 늙어짐 (±1%p)</span></div>
      <div class="stat dm" data-b="3"><b>7 · 1 · 2</b><span>시 · 군 크기 단위로 잰 10개국만 셀 때</span></div>
      <div class="stat dm" data-b="3"><b>11 · 1 · 6</b><span>기준을 ±0.5%p로 했을 때 (±2%p는 6 · 11 · 1)</span></div>
    </div>
    <p class="say">18개국에서 시 경계 인구가 가장 많은 도시를 하나씩 골라 시 단위로 계산했다. 10년 동안 9곳은 나라와의 차이가 더 벌어졌고, 뉴욕시 · 멕시코시티 · 방콕 3곳은 나라 쪽으로 늙어 갔다. <mark data-b="4">서울은 −0.9%p로 유지</mark>였다. 끝 해에 나라보다 젊지 않은 곳은 마드리드 · 방콕 · 멕시코시티 · 부에노스아이레스시 4곳이다.</p>
    <p class="src1"><b>고른 기준</b> 시 경계 인구가 가장 많은 도시. 단위는 나라마다 가장 작은 기초 단위이고, 공식 대도시는 하나로 묶었다(서울, 도쿄도, 그레이터 런던, 뉴욕시 5개 구). 기간은 나라마다 가장 최근 해와 그 10년 전이다.</p>
  </div>
  <aside class="note"><p>고른 18곳: 서울 · 도쿄도 · 방콕 · 마닐라 수도권 · 그레이터 런던 · 파리 · 베를린 · 로마(도) · 마드리드 · 바르샤바 · 이스탄불 · 멕시코시티 · 뉴욕시 · 토론토 · 그레이터 시드니 · 뭄바이 · 요하네스버그 · 부에노스아이레스시. 한국 · 일본 · 영국 · 미국 · 캐나다 · 호주 · 독일 · 폴란드 · 스페인 · 태국 10개국은 시 · 군 크기의 기초 단위로 2012년 이후 10년을 잰다. 프랑스 · 이탈리아 · 튀르키예 · 멕시코는 도 · 주 단위, 필리핀은 마닐라 수도권 한 단위다. 인도는 2001→2011 센서스, 아르헨티나는 2010→2022, 남아공은 추계 인구다.</p><p>기간은 대부분 2015→2025이고 미국 · 독일 · 프랑스 · 튀르키예는 2014→2024, 폴란드는 2015→2024, 스페인은 2012→2022, 필리핀 · 멕시코는 2010→2020, 이탈리아는 2009→2019이다. 런던(−1.04%p)과 뉴욕시(+1.04%p)는 ±1%p 문턱 바로 옆이다. 뉴욕시는 이 기간에 미국 인구 추계의 기준이 2020년 센서스로 바뀌었는데, 그 영향이 섞였는지는 확인하지 못했다.</p><p>총부양비로 세면 18곳 모두 나라보다 낮고, 10년 판정은 9 · 2 · 7이다. 같은 도시를 OECD 도시권(통근권)으로 넓혀 계산한 값이 있는 13곳 가운데 9곳은 판정이 같았다. 달라진 곳은 서울(시 −0.9 유지, 도시권 −1.1 젊어짐), 토론토(시 −4.0 젊어짐, 도시권 −0.8 유지), 마드리드(시 −3.1 젊어짐, 도시권 +0.2 유지), 뉴욕(시 +1.0 늙어짐, 도시권 −0.5 유지)이다.</p></aside>
</section>''',
"rq1-top2": '''<section class="sc alt" id="rq1-top2" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 가장 큰 도시와 같은 나라의 다른 100만 도시</p>
    <h2>같은 나라의 다른 100만 도시보다 더 젊어진 가장 큰 도시는 <mark data-b="1">절반</mark>이었다</h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1top"></div>
        <figcaption>점 하나가 한 나라의 가장 큰 도시(18곳, 시 경계). 찬 점의 색은 판정(±1%p), 빈 회색 원은 같은 나라에서 인구 100만 명 이상인 다른 단위의 평균(16개국). 이름 앞 ●는 시 · 군 크기 단위로 잰 10개국. 가운데 띠는 ±1%p.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">같은 나라 다른 100만 도시보다 더 젊어진 나라</p><div class="big"><mark data-b="1">8 / 16</mark></div><p class="small" style="margin:0">시 · 군 크기 단위인 8개국에서는 4개국(도쿄도 · 토론토 · 시드니 · 서울). 베를린 · 마드리드 · 런던 · 뉴욕시는 다른 100만 도시의 평균이 더 내려갔다.</p></div>
        <p>10년 변화의 중앙값은 가장 큰 도시 18곳이 <mark data-b="2">−0.9%p</mark>였다. 시 · 군 크기 단위 10개국만 보면 가장 큰 도시 10곳이 −2.3%p, 다른 100만 도시 88곳이 −1.1%p였다.</p>
        <p class="fx" data-b="3">처음 해 격차에 10년 변화를 회귀한 기울기는 +0.04(95% 구간 −0.30 ~ +0.49)여서, 처음부터 젊었던 도시가 더 젊어졌다고 보기는 어려웠다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>다른 100만 도시는 끝 해 인구가 100만 명 이상인 다른 단위다. 시 · 군 크기 단위인 나라에서는 한국 9곳, 일본 11곳, 영국 6곳, 캐나다 7곳, 호주 4곳, 독일 4곳, 스페인 1곳(바르셀로나), 미국 46곳이고, 폴란드와 태국에는 없다. 도 · 주 단위인 나라는 100만 명을 넘는 곳에 도시가 아닌 지역도 섞여 있다(프랑스 22곳, 인도 413곳 등).</p><p>한국의 다른 100만 도시 9곳은 용인 −3.8 · 수원 −3.4 · 광주 −1.6 · 고양 −1.1%p(젊어짐), 인천 −0.5 · 대전 −0.4%p(유지), 울산 +2.0 · 대구 +2.1 · 부산 +5.8%p(늙어짐)이다. 부트스트랩은 도시를 다시 뽑아 10,000번 계산했다.</p></aside>
</section>''',
"rq1-how": '''<section class="sc" id="rq1-how" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 가장 큰 도시는 어떻게 젊어졌나</p>
    <h2>젊어진 9곳 가운데 7곳은 <mark data-b="1">15~64세가 나라보다 빨리 늘었다</mark></h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1how"></div>
        <figcaption>가장 큰 도시 18곳, 나라마다 10년. 나이대별 인구 증가율에서 나라의 증가율을 뺀 값(로그 증가율, %p). 위에서부터 노년부양비 격차가 많이 내려간 순서이고, 이름 앞 ●는 시 · 군 크기 단위로 잰 10개국.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">젊어진 9곳 중 15~64세가 나라보다 더 늘어난 곳</p><div class="big"><mark data-b="1">7 / 9</mark></div><p class="small" style="margin:0">예외는 파리와 시드니다. 유지 · 늙어짐 9곳에서는 요하네스버그 한 곳만 나라보다 더 늘었다.</p></div>
        <p>65세 이상이 나라보다 느리게 늘어난 곳도 젊어진 9곳 중 <mark data-b="2">7곳</mark>이었다(예외 로마 · 런던). 두 가지가 함께 나타난 곳은 바르샤바 · 도쿄도 · 토론토 · 베를린 · 마드리드다.</p>
        <p class="fx" data-b="3">서울은 15~64세가 나라보다 6.3%p 덜 늘었고 65세 이상도 6.1%p 덜 늘어, 나라와 견준 노년부양비가 거의 그대로였다. 0~14세가 나라보다 더 늘어난 곳은 18곳 중 6곳이다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>노년부양비는 65세 이상 ÷ 15~64세라서, 나라 대비 노년부양비의 로그 변화는 (65세 이상 증가율 차) − (15~64세 증가율 차)로 정확히 나뉜다. 이렇게 비율로 보면 나라 대비 노년부양비가 낮아진 곳은 18곳 중 9곳으로, 판정이 젊어짐인 9곳에서 런던을 뺀 8곳과 부에노스아이레스시다.</p><p>격차(%p)는 나라의 노년부양비가 오르면 도시와 나라의 비율이 같아도 벌어진다. 런던은 격차가 1.0%p 벌어졌지만 15~64세가 나라보다 0.8%p, 65세 이상이 1.3%p 더 늘어 비율로는 조금 올랐다. 서울은 노년부양비가 16.7에서 28.8로, 나라는 18.0에서 31.0으로 올라 비율이 거의 같았다.</p><p>뉴욕시는 15~64세가 나라보다 7.2%p 덜 늘었다. 2014→2024 사이 미국 인구 추계의 기준이 2020년 센서스로 바뀐 영향이 섞였는지는 확인하지 못했다.</p></aside>
</section>''',
"rq1-share": '''<section class="sc alt" id="rq1-share" data-sec="rq1">
  <div class="in fill">
    <p class="kicker">3 · 질문 1 · 가장 큰 도시의 크기와 서울</p>
    <h2>나라 인구에서 차지하는 몫이 큰 도시가 <mark data-b="1">더 젊어진 것은 아니었다</mark></h2>
    <div class="gside grow" style="grid-template-columns:minmax(0,1fr) 30rem">
      <figure>
        <div class="chart" id="r1share"></div>
        <figcaption>가로: 처음 해 나라 인구 중 그 도시의 비중(%), 세로: 노년부양비 격차의 10년 변화(%p). 점 하나가 한 나라의 가장 큰 도시(18곳, 시 경계). 가운데 띠는 ±1%p.</figcaption>
      </figure>
      <div class="side-say">
        <div><p class="tag">나라 인구 비중과 10년 변화의 순위상관</p><div class="big"><mark data-b="1">+0.06</mark></div><p class="small" style="margin:0">95% 구간 −0.40 ~ +0.51(부트스트랩 1만 회). 18곳뿐이라 구간이 넓다.</p></div>
        <p>서울은 나라 인구의 <mark data-b="2">19%</mark>로 시드니(21%) 다음으로 비중이 컸다. 노년부양비 격차는 −1.3%p에서 −2.1%p로 0.9%p 벌어져 유지 판정이다.</p>
        <p class="fx" data-b="3">한국의 다른 100만 도시 9곳에서는 <mark data-b="3">용인(−3.8%p)과 수원(−3.4%p)</mark>이 서울보다 더 젊어졌고, 부산(+5.8%p) · 대구(+2.1%p) · 울산(+2.0%p)은 나라 쪽으로 늙어 갔다.</p>
      </div>
    </div>
  </div>
  <aside class="note"><p>비중은 처음 해 그 도시 인구 ÷ 나라 인구다. 큰 곳은 시드니 20.7% · 서울 19.4% · 이스탄불 18.5% · 런던 13.3%, 작은 곳은 뭄바이 1.2% · 뉴욕시 2.6% · 파리 3.5%다.</p><p>같은 나라의 다른 100만 도시와 견주어 15~64세가 더 늘어난 가장 큰 도시는 16개국 중 7개국이었다. 서울은 15~64세가 나라보다 6.3%p 덜 늘었고, 다른 한국 100만 도시 9곳의 평균은 −0.3%p였다.</p><p>서울을 서울 · 인천 · 경기 통근권을 묶은 OECD 도시권으로 넓히면 10년 변화는 −1.1%p(젊어짐)다. 기간은 2013→2023으로 시 단위 계산(2015→2025)과 다르다.</p></aside>
</section>''',
}

SEC = re.compile(r'<section class="sc[^"]*" id="([^"]+)"[^>]*>.*?</section>', re.S)


def once(html, old, new):
    n = html.count(old)
    assert n == 1, f"{n}번 나옴: {old[:60]}"
    return html.replace(old, new)


def reorder_q1(html):
    start = html.index('<section class="sc alt" id="rq1"')
    end = html.index("</section>", html.index('id="rq1-ans"')) + len("</section>")
    blocks = {m.group(1): m.group(0) for m in SEC.finditer(html[start:end])}
    assert set(blocks) == set(Q1_ORDER), sorted(set(blocks) ^ set(Q1_ORDER))
    assert set(NEW_SEC) <= set(blocks)
    blocks.update(NEW_SEC)
    out = []
    for i, sid in enumerate(Q1_ORDER):
        b = blocks[sid]
        if sid != "rq1-ans":   # 바탕색을 한 장씩 번갈아 둔다(소결 장은 어두운 바탕 그대로)
            cls = "sc alt" if i % 2 == 0 else "sc"
            b = re.sub(r'^<section class="sc[^"]*"', f'<section class="{cls}"', b)
        out.append(b)
    return html[:start] + "\n\n".join(out) + html[end:]


def main():
    html = (SRC / "index_v3.html").read_text(encoding="utf-8")
    n0 = len(SEC.findall(html))
    for old, new in REPLACE:
        html = once(html, old, new)
    html = reorder_q1(html)
    html = once(html, '<section class="sc alt" id="rq2-g" data-sec="rq2">',
                RQ2_FIRST + '<section class="sc" id="rq2-g" data-sec="rq2">')
    ids = [m.group(1) for m in SEC.finditer(html)]
    assert len(ids) == n0 + 1 and len(set(ids)) == len(ids), (n0, len(ids))
    (SRC / "index_v4.html").write_text(html, encoding="utf-8")
    shutil.copy2(SRC / "index_v4.html", DIST / "index_v4.html")
    for sub, name in [("data", "rq2_first.js"), ("js", "rq2_first.js"), ("data", "rq1_largest_sigun.js"), ("js", "rq1_largest_sigun.js")]:
        shutil.copy2(SRC / sub / name, DIST / sub / name)
    assert "rq1_largest.js" not in html and "rq1_largest_more.js" not in html
    print(len(ids), "장:", " ".join(ids))


if __name__ == "__main__":
    main()
