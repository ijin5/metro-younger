"""index_v3.html(현주 12-07 최종본 + 제1도시 4장)에서 제1도시 중심 구성안 index_v4.html을 만든다.

바꾸는 것
  1. 질문 1의 장 순서: 지표 → 계산 예 → 가장 큰 도시 22곳(4장) → 다른 대도시까지 넣은 110곳(3장) → 수도와 2티어 → 소결
  2. 표지 · 질문과 방식 · 질문 1 소결 · 해석(질문 1)의 글을 가장 큰 도시 중심으로 고침
  3. 질문 2에 '가장 큰 도시 13곳과 다른 대도시 60곳' 장을 하나 더함(자료 data/rq2_first.js, 그림 js/rq2_first.js)

index_v3.html은 건드리지 않는다. 바꿀 문장을 원문에서 정확히 한 번 찾지 못하면 멈춘다(현주 판이 또 바뀌면 여기서 걸린다).
쓰기: python build_v4.py  →  site_src/index_v4.html, dist/index_v4.html, dist/data/rq2_first.js, dist/js/rq2_first.js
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
     '<dt>살펴본 자료</dt><dd>나라별 가장 큰 도시권 22곳(22개국)을 먼저 보고, 다른 대도시까지 넣은 OECD 도시권 110곳과 나라별 수도 · 2티어 도시 60곳(24개국)에 견주었다. 보조 16곳은 각국 통계청 평균연령이다</dd>'),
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
     '0~14세를 더한 총부양비로 계산하면 가장 큰 도시 22곳 중 21곳이 나라보다 낮고 10년 판정은 16 · 3 · 3이다. 110곳 전체로는 83곳, 50 · 33 · 27이다.'),
    # 질문 1 · 가장 큰 도시 22곳
    ('<p class="kicker">3 · 질문 1 · 나라별 가장 큰 도시만</p>',
     '<p class="kicker">3 · 질문 1 · 무엇이 보였나 · 나라별 가장 큰 도시 22곳</p>'),
    ('나라마다 가장 큰 도시 하나만 보면 <mark data-b="1">거의 모두 나라보다 젊었고</mark>, <mark data-b="2">늙어 간 곳은 없었다</mark>',
     '나라에서 가장 큰 도시는 <mark data-b="1">거의 모두 나라보다 젊었고</mark>, 10년 사이 <mark data-b="2">늙어 간 곳은 없었다</mark>'),
    ('22개국에서 인구가 가장 많은 도시권을 하나씩 골라 같은 계산을 다시 했다. 나라보다 젊지 않은 곳은 부에노스아이레스 하나였고, 15곳은 10년 동안 나라와의 차이가 더 벌어졌다. 110곳 전체에서 늙어 간 18곳은 <mark data-b="4">모두 그 나라의 둘째 이하 도시</mark>였다.',
     '22개국에서 인구가 가장 많은 도시권을 하나씩 골랐다. 나라보다 젊지 않은 곳은 부에노스아이레스 하나였다. 15곳은 10년 동안 나라와의 차이가 더 벌어졌고 <mark data-b="4">나머지 7곳은 그대로였다</mark>.'),
    ('가장 큰 도시 22곳이 <mark data-b="2">−1.75%p</mark>, 나머지 88곳이 −0.31%p였다.',
     '가장 큰 도시 22곳이 <mark data-b="2">−1.75%p</mark>, 같은 자료의 다른 도시권 88곳이 −0.31%p였다.'),
    ('다음 장의 수도 비교는 행정 시 단위라 이 장의 도시권 값과 다르다.',
     '뒤에 나오는 수도 비교는 행정 시 단위라 이 장의 도시권 값과 다르다.'),
    # 질문 1 · 110곳
    ('<p class="kicker">3 · 질문 1 · 무엇이 보였나</p>',
     '<p class="kicker">3 · 질문 1 · 다른 대도시까지 넣은 110곳</p>'),
    ('<h2>대부분 나라보다 젊었지만, 10년 사이 모두 더 젊어진 것은 아니었다</h2>',
     '<h2>다른 대도시까지 넣으면 10년 사이 모두 더 젊어진 것은 아니었다</h2>'),
    ('나라와의 차이가 더 벌어진 곳은 110곳 중 46곳이었다. 46곳은 그대로였고 18곳은 오히려 나라 쪽으로 늙어 갔다. 기준을 바꿔도',
     'OECD 도시권 110곳 전체에서 나라와의 차이가 더 벌어진 곳은 46곳이었다. 46곳은 그대로였고 18곳은 오히려 나라 쪽으로 늙어 갔다. 늙어 간 18곳은 모두 그 나라의 둘째 이하 도시였다(가장 큰 도시를 뺀 88곳의 판정 31 · 39 · 18). 기준을 바꿔도'),
    # 질문 1 · 소결
    ('<p class="say">세계 대도시는 대체로 나라보다 젊었지만(<mark data-b="1">110곳 중 89곳</mark>), 10년 사이 <mark data-b="2">모두 더 젊어진 것은 아니었다</mark>(젊어짐 46 · 유지 46 · 늙어짐 18). 같은 나라 안에서도 판정이 갈렸고, 출발점과 변화 사이의 관계도 뚜렷하지 않았다.</p>',
     '<p class="say">나라에서 가장 큰 도시는 거의 모두 나라보다 젊었고(<mark data-b="1">22곳 중 21곳</mark>), 10년 사이 <mark data-b="2">15곳이 더 젊어졌으며 늙어 간 곳은 없었다</mark>. 같은 나라의 다른 도시와 견주어도 16개국 중 15개국에서 가장 큰 도시가 더 젊어졌다.</p>'),
    ('<p class="say fx" data-b="3">나라마다 가장 큰 도시 하나만 보면 22곳 중 <mark data-b="3">15곳이 더 젊어졌고 늙어 간 곳은 없었다</mark>. 늙어 간 18곳은 모두 둘째 이하 도시였고, 가장 큰 도시의 젊어짐은 주로 15~64세가 나라보다 빨리 늘어난 데서 왔다.</p>',
     '<p class="say fx" data-b="3">이 젊어짐은 주로 <mark data-b="3">15~64세가 나라보다 빨리 늘어난 데서</mark> 왔고, 65세 이상은 나라와 비슷한 속도로 늘었다. 다른 대도시까지 넣은 110곳에서는 46곳만 더 젊어졌고, 늙어 간 18곳은 모두 둘째 이하 도시였다.</p>'),
    ('<p class="next fx" data-b="4">도시권 전체의 평균만으로는 이 차이가 어디서 오는지 보이지 않아, 질문 2에서 <mark data-b="4">도시 안을 들여다보았다</mark>.</p>',
     '<p class="next fx" data-b="4">도시권 전체의 값으로는 15~64세 가운데 어떤 나이가 도시 안 어디에서 늘었는지 보이지 않는다. 질문 2에서는 가장 큰 도시와 다른 대도시를 함께 놓고 <mark data-b="4">도시 안을 들여다보았다</mark>.</p>'),
    # 질문 2
    ('<p class="kicker">4 · 질문 2 · 같은 세계 대도시인데 왜 나이 변화가 다른가</p>',
     '<p class="kicker">4 · 질문 2 · 가장 큰 도시와 다른 대도시는 도시 안에서 무엇이 달랐는가</p>'),
    # 해석 · 질문 1
    ('110곳 중 89곳이 나라보다 젊었지만, 10년 동안 차이가 더 벌어진 곳은 46곳이었다(그대로 46 · 늙어 감 18).',
     '나라에서 가장 큰 도시 22곳은 21곳이 나라보다 젊었고, 15곳이 10년 동안 더 젊어졌다. 다른 대도시까지 넣은 110곳에서는 89곳이 나라보다 젊었지만, 10년 동안 차이가 더 벌어진 곳은 46곳이었다(그대로 46 · 늙어 감 18).'),
    # 새 자료와 그림
    ('<script src="js/rq1_largest.js"></script>',
     '<script src="js/rq1_largest.js"></script>\n<script src="data/rq2_first.js"></script>\n<script src="js/rq2_first.js"></script>'),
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
  <aside class="note"><p>가장 큰 도시는 질문 1에서 고른 나라별 가장 큰 도시권과 같은 도시다. 질문 1의 22곳 중 11곳(도쿄 · 서울 · 런던 · 뉴욕 · 파리 · 시드니 · 빈 · 브뤼셀 · 스톡홀름 · 코펜하겐 · 아테네)이 질문 2 표본에 있다. 질문 1에 없는 태국과 필리핀은 방콕과 마닐라를 넣어 13곳이다. 독일과 스페인은 베를린과 마드리드가 표본에 없어 다른 대도시만 있다.</p><p>질문 1은 OECD 도시권 전체의 값이고 질문 2는 도심에서 60km까지의 원이라, 같은 도시라도 재는 범위가 다르다. 13곳뿐이라 구간이 넓다. 13곳만으로 본 도심 20대와 30대 순유입률의 상관은 −0.39(95% 구간 −0.91 ~ +0.17)로, 73곳 전체(−0.49)와 방향이 같다.</p><p>다른 대도시 가운데 런던형은 로스앤젤레스 · 시카고 · 샌프란시스코 · 뮌헨이다. 유형 문턱은 정수 %로 반올림해 적용했다.</p></aside>
</section>

'''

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
    shutil.copy2(SRC / "data" / "rq2_first.js", DIST / "data" / "rq2_first.js")
    shutil.copy2(SRC / "js" / "rq2_first.js", DIST / "js" / "rq2_first.js")
    print(len(ids), "장:", " ".join(ids))


if __name__ == "__main__":
    main()
