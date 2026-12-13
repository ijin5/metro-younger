# 세계 대도시는 젊어지는가

서울대학교 환경대학원 스마트시티융합기술세미나(스마트도시데이터분석) 2026년 2학기 기말 프로젝트다. 나라 전체가 늙어 가는 동안 나라에서 가장 큰 도시가 나라보다 젊어졌는지, 대도시 안에서 20대와 30대가 어디로 움직였는지를 여러 나라의 인구 통계로 견주었다.

- 앱(발표 화면): https://metro-younger-10min.ijin500hp.workers.dev
- 팀: 김현주(환경대학원 도시설계전공 박사과정), 진익준(국제대학원 국제개발전공 석사과정)
- 발표: 2026-12-14

앱은 로그인 없이 열린다. 오른쪽 화살표나 스페이스로 넘기고, 위쪽 메뉴로 장을 옮긴다. 발표 17장, 참고문헌 1장, 부록 7장이다.

## 질문과 결과

질문 1은 나라에서 가장 큰 도시가 나라보다 젊어지는가이다. 인구 1,000만 명 이상인 23개국에서 가장 큰 도시를 하나씩 골라 노년부양비(65세 이상 ÷ 15~64세 × 100)를 나라 값과 견주었다. 도시 값에서 나라 값을 뺀 격차가 10년 동안 1%p 이상 내려가면 젊어짐, 1%p 이상 올라가면 늙어짐, 그 사이는 유지로 읽었다.

- 끝 해에는 23곳 중 19곳이 나라보다 젊었다.
- 10년 사이 더 젊어진 곳은 12곳이고, 8곳은 유지, 3곳은 늙어짐이었다. 서울은 유지다.
- 인구 100만 명이 넘는 다른 도시까지 넣은 111곳에서는 58곳이 젊어졌고, 같은 나라 안에서도 판정이 갈렸다.

질문 2는 대도시 안에서 20대와 30대가 어디로 움직였고 도시마다 무엇이 달랐는가이다. 대도시권 73곳을 도심에서 같은 거리로 잘라(15km, 30km, 60km) 띠마다 같은 세대가 10년 동안 얼마나 늘고 줄었는지를 나라와 견주었다.

- 73곳 중 53곳에서 20대가 도심으로 들어왔다.
- 이 53곳은 30대가 어디에서 줄고 늘었는지에 따라 나뉘었다. 도쿄형 20곳은 30대가 도심 가까이에 남았고, 서울형 16곳은 바깥 띠에서 늘었고, 런던형 8곳은 60km 안 전체에서 줄었다. 9곳은 중간이다.

모두 상관과 단순 비교 수준의 탐색이고 원인을 밝힌 것은 아니다. 한계는 앱의 부록 마지막 장에 적었다.

## 자료 출처

| 쓰임 | 자료 |
|---|---|
| 질문 1, 질문 2의 인구 | 각국 통계청의 기초 단위 연령별 인구. 일본 총무성 주민기본대장(e-Stat), 한국 통계청 시군구 연령별 인구(KOSIS), 영국 ONS 연앙 추계인구, 미국 센서스국 인구추계(PEP), 호주 ABS 추계 거주인구(ERP), 태국 내무부 지방행정국 주민등록, 스페인 INE 주민등록, 캐나다 통계청 추계인구, 폴란드 통계청(GUS), 스웨덴 통계청(SCB), 필리핀 PSA 인구센서스, 남아공 Stats SA 연앙 추계, 이탈리아 ISTAT, 아르헨티나 INDEC 인구센서스 |
| 기초 단위 자료가 없는 나라 | OECD Regions and Cities 데이터베이스(TL3). 독일, 튀르키예, 멕시코, 콜롬비아, 칠레, 프랑스, 체코, 벨기에, 그리스 |
| 질문 2의 주거비 | 한국 국토교통부 실거래가 공개시스템 · 국세청 · 한국부동산원, 일본 총무성 주택·토지통계조사, 영국 ONS, 미국 센서스국 ACS 5년, 호주 ABS 센서스, 스페인 SERPAVI · INE, 스웨덴 SCB, 덴마크 Statbank, 벨기에 Statbel |
| 지도 | 경계 Natural Earth(world-atlas), 배경 지도 © OpenStreetMap contributors © CARTO |

나라별 단위, 기간, 출처는 앱의 부록 "질문 1의 자료와 단위"와 "주거비 자료와 출처" 장에 표로 있다. 기초 단위 인구표는 팀이 2026-11-28에 정리한 판이고, `analysis/`의 OECD 파일은 2026-12-11에 만든 것이다.

## 폴더

| 경로 | 내용 |
|---|---|
| `analysis/` | 분석 스크립트(Python)와 결과(JSON, CSV). 질문 1의 가장 큰 도시(`q1_largest_sigun.py`), 100만 도시(`q1_city_units.py`), 같은 나라 다른 시·군의 중앙값(`q1_all_units.py`), 두 질문을 같은 도시에서 이은 것(`q12_link.py`) |
| `site_src/` | 화면 원본(HTML, CSS, JS)과 화면이 읽는 자료(`data/`). 차트는 ECharts, 지도는 Leaflet, 입체 그림은 three.js로 그렸다 |
| `build_v4.py`, `build_v5.py`, `build_talk10.py` | `site_src/index_v3.html`에서 차례로 화면을 만든다. 마지막 것이 10분 발표용 판(`site_src/index_talk10.html`, 배포 폴더 `dist_talk10/`)을 만든다 |
| `src/`, `wrangler.jsonc`, `wrangler.talk10.jsonc` | Cloudflare Worker 코드와 설정 |

## 다시 만들기

화면은 이 저장소만으로 다시 만들 수 있다.

```bash
python build_talk10.py
npx wrangler deploy -c wrangler.talk10.jsonc
```

`analysis/`의 스크립트는 팀이 나라별로 정리한 기초 단위 인구표(`tables/age17s_*.csv.gz` 등)를 읽는다. 이 표는 용량과 각 통계청의 이용 조건 때문에 저장소에 넣지 않았고, 스크립트가 만든 결과(JSON, CSV)와 화면용 자료(`site_src/data/`)를 넣었다. 10분 발표용 판의 자료는 `Q1_VARIANT=talk10`을 붙여 만든다.

```bash
Q1_VARIANT=talk10 python analysis/q1_largest_sigun.py
Q1_VARIANT=talk10 python analysis/q1_city_units.py
Q1_VARIANT=talk10 python analysis/q1_all_units.py
Q1_VARIANT=talk10 python analysis/q12_link.py
```

## 키와 개인정보

이 저장소에는 API 키가 없다. 배경 지도 타일은 Worker의 비밀값으로만 받는다(`wrangler secret put CARTO_BASEMAP_KEY`). 자료는 모두 지역 단위로 합친 통계이고 개인 단위 자료는 없다.

## 쓴 라이브러리

ECharts(Apache-2.0), Leaflet(BSD-2-Clause), three.js(MIT), KaTeX(MIT), topojson-client(ISC). 사본은 `site_src/lib/`에 있다.
