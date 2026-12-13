"""질문 1의 지도 · 출발점 그림 · 요약값을 '도시 하나' 단위로 만든다(OECD 도시권을 쓰지 않는다).

대상 = 나라별 가장 큰 도시 18곳 + 시·군 크기 단위 8개국의 다른 100만 도시(q1_largest_sigun.py 결과).
발표 웹의 세계 지도와 출발점 산점도가 읽는 window.RQ1W와 같은 모양으로 쓴다(units, aux, meta).
평균연령 차는 팀 비교 사이트의 도시 비교 결과(tables/city_compare.csv, code/cities.py)를 그대로 가져온다.

입력(읽기만): ../site_src/data/rq1_largest_sigun.js, 팀 폴더 tables/city_compare.csv, web/dist/geo/USA.json(미국 카운티 이름과 위치)
출력: ../site_src/data/rq1_world_city.js (window.RQ1W), q1_city_units.json

10분 발표용 판(2026-12-13): Q1_VARIANT=talk10 으로 실행하면 rq1_largest_sigun_talk10.js(인도 제외, 도시 이름만)를 읽고
*_talk10 파일에 따로 쓴다.
"""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def _team_root():
    """팀 공유 폴더(SCGC Seminar Final Project)를 찾는다. 이 폴더가 공유 폴더 안에 있어도, 과목 폴더에 있어도 된다."""
    for p in HERE.parents:
        if (p / "4_Working outputs").is_dir():
            return p
        if (p / "SCGC Seminar Final Project" / "4_Working outputs").is_dir():
            return p / "SCGC Seminar Final Project"
    raise FileNotFoundError("SCGC Seminar Final Project 폴더를 찾지 못했다")

SITE = HERE.parent / "site_src"
TEAM = _team_root() / "4_Working outputs" / "intl_subnational_age_20261128"
SEED, REPS = 20261212, 10000
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from q1_largest_sigun import EXTRA, SHORT, SUF, VARIANT  # noqa: E402

# 단위 id → (우리말 이름, 위도, 경도). 위치는 시청 근처의 대략 값이고 지도에 점을 찍는 데만 쓴다
POS = {
    "서울": ("서울", 37.57, 126.98), "13": ("도쿄도", 35.68, 139.69), "TH10": ("방콕", 13.75, 100.50), "NCR": ("마닐라 수도권", 14.60, 120.98),
    "LONDON": ("그레이터 런던", 51.51, -0.13), "FR101": ("파리", 48.86, 2.35), "DE300": ("베를린", 52.52, 13.40), "Roma": ("로마(도)", 41.90, 12.50),
    "28079": ("마드리드", 40.42, -3.70), "07141286501": ("바르샤바", 52.23, 21.01), "TR100": ("이스탄불", 41.01, 28.98),
    "ME09R1+ME09R2": ("멕시코시티", 19.43, -99.13), "NYC": ("뉴욕시", 40.71, -74.01), "2021A00033520": ("토론토", 43.65, -79.38),
    "1GSYD": ("그레이터 시드니", -33.87, 151.21), "MUMBAI": ("뭄바이", 19.08, 72.88), "ZA798": ("요하네스버그", -26.20, 28.05),
    "CABA": ("부에노스아이레스시", -34.60, -58.38),
    "BE100": ("브뤼셀", 50.85, 4.35), "CZ010": ("프라하", 50.08, 14.44), "0180": ("스톡홀름", 59.33, 18.07),
    "EL303": ("아테네", 37.98, 23.73), "CL131": ("산티아고", -33.45, -70.67), "CO1101": ("보고타", 4.71, -74.07),
    "271004": ("오사카시", 34.69, 135.50), "141305": ("가와사키시", 35.53, 139.70), "231002": ("나고야시", 35.18, 136.91),
    "111007": ("사이타마시", 35.86, 139.65), "141003": ("요코하마시", 35.44, 139.64), "261009": ("교토시", 35.01, 135.77),
    "401307": ("후쿠오카시", 33.59, 130.40), "341002": ("히로시마시", 34.39, 132.46), "281000": ("고베시", 34.69, 135.20),
    "041009": ("센다이시", 38.27, 140.87), "011002": ("삿포로시", 43.06, 141.35),
    "2021A00032466": ("몬트리올", 45.50, -73.57), "2021A00033506": ("오타와", 45.42, -75.70), "2021A00035915": ("메트로 밴쿠버", 49.28, -123.12),
    "2021A00033521": ("필(온타리오)", 43.65, -79.75), "2021A00034811": ("에드먼턴(11구역)", 53.55, -113.49),
    "2021A00034806": ("캘거리(6구역)", 51.05, -114.07), "2021A00033519": ("요크(온타리오)", 44.00, -79.47),
    "2GMEL": ("그레이터 멜버른", -37.81, 144.96), "3GBRI": ("그레이터 브리즈번", -27.47, 153.03),
    "4GADE": ("그레이터 애들레이드", -34.93, 138.60), "5GPER": ("그레이터 퍼스", -31.95, 115.86),
    "DE600": ("함부르크", 53.55, 9.99), "DE212": ("뮌헨", 48.14, 11.58), "DEA23": ("쾰른", 50.94, 6.96), "DE929": ("하노버 지역", 52.37, 9.73),
    "08019": ("바르셀로나", 41.39, 2.17),
    "MET_웨스트미들랜즈": ("웨스트미들랜즈", 52.48, -1.89), "MET_그레이터 맨체스터": ("그레이터 맨체스터", 53.48, -2.24),
    "MET_사우스요크셔": ("사우스요크셔", 53.38, -1.47), "MET_웨스트요크셔": ("웨스트요크셔", 53.80, -1.55),
    "MET_머지사이드": ("머지사이드", 53.41, -2.98), "MET_타인 앤드 위어": ("타인 앤드 위어", 54.98, -1.61),
    "경기 용인시": ("용인", 37.24, 127.18), "경기 수원시": ("수원", 37.26, 127.03), "광주": ("광주", 35.16, 126.85),
    "경기 고양시": ("고양", 37.66, 126.83), "인천": ("인천", 37.46, 126.71), "대전": ("대전", 36.35, 127.38),
    "울산": ("울산", 35.54, 129.31), "대구": ("대구", 35.87, 128.60), "부산": ("부산", 35.18, 129.08),
}
# 팀 비교 사이트 도시 비교표의 (키, unit_ids) → 이 파일의 단위 id
CC_ID = {"ME09R1 ME09R2": "ME09R1+ME09R2"}


def load_js(p):
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def usa_counties():
    """미국 카운티의 이름과 위치(경계 상자의 가운데)"""
    out = {}
    for f in json.loads((TEAM / "web/dist/geo/USA.json").read_text(encoding="utf-8"))["features"]:
        g, xs, ys = f["geometry"], [], []
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            for x, y in poly[0]:
                xs.append(x); ys.append(y)
        out[str(f["properties"]["id"])] = (f["properties"]["n"], (min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2)
    return out


def kind(o0, od):
    if abs(od) < 1:
        return "유지"
    return ("젊음" if o0 < 0 else "늙음") + (" 강화" if (od < 0) == (o0 < 0) else " 약화")


def counts(od, t):
    od = np.asarray(od)
    return [int((od <= -t).sum()), int((np.abs(od) < t).sum()), int((od >= t).sum())]


def fit(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    b = float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())
    return float(y.mean() - b * x.mean()), b


def main():
    S = load_js(SITE / "data" / f"rq1_largest_sigun{SUF}.js")
    US = usa_counties()
    if VARIANT == "talk10":
        for k, (n, la, lo) in list(POS.items()):
            POS[k] = (SHORT.get(n, n), la, lo)
    units = []
    for r in S["cities"] + S["others"]:
        uid = r["unit_id"]
        if uid in POS:
            name, lat, lon = POS[uid]
            en = r["name"] if r["name"] != name else ""
        else:
            assert r["key"] == "USA" and uid in US, (r["key"], uid, r["name"])
            en, lat, lon = US[uid]
            name = en.replace(" County", " 카운티")
        units.append({"code": uid, "name": name, "en": en, "country": r["country"], "src": "CITY", "top": r in S["cities"],
                      "unit_kind": r["unit_kind"], "comparable": r["comparable"], "period": r["period"],
                      "lat": round(lat, 2), "lon": round(lon, 2),
                      "o0": round(r["o0"], 2), "o1": round(r["o1"], 2), "od": round(r["od"], 2),
                      "y1": round(r["y1gap"], 2), "yd": round(r["ydd"], 2), "t1": round(r["t1gap"], 2), "td": round(r["tdd"], 2),
                      "cityOADR": [round(v, 1) for v in r["cityOADR"]], "natOADR": [round(v, 1) for v in r["natOADR"]],
                      "judge": r["judge"], "type": kind(r["o0"], r["od"]), "_od": r["od"], "_o0": r["o0"], "_o1": r["o1"], "_td": r["tdd"]})
    assert len({u["code"] for u in units}) == len(units)

    # 평균연령 차(도시 − 나라): 팀 비교 사이트의 도시 비교표에서 그대로 가져온다
    cc = {}
    with (TEAM / "tables" / "city_compare.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["gap_y0"] and r["gap_y1"]:
                cc[CC_ID.get(r["unit_ids"], r["unit_ids"])] = (float(r["gap_y0"]), float(r["gap_y1"]), f'{int(float(r["y0"]))}→{r["y1"]}')
    top = [u for u in units if u["top"]]
    # 10분판에 더한 6개국은 도시 비교표에 없어 q1_largest_sigun.py가 같은 식(구간 중간값)으로 계산한 값을 쓴다
    for r in S["cities"]:
        if r["unit_id"] not in cc:
            assert r["key"] in EXTRA, r["key"]
            cc[r["unit_id"]] = (r["age_gap"][0], r["age_gap"][1], r["period"])
    for u in top:
        assert u["code"] in cc, u["code"]
        g0, g1, per = cc[u["code"]]
        assert per == u["period"], (u["name"], per, u["period"])
        u["age0"], u["age1"], u["aged"] = round(g0, 2), round(g1, 2), round(g1 - g0, 2)
    agd = [cc[u["code"]][1] - cc[u["code"]][0] for u in top]

    def block(us):
        od, a, b = [u["_od"] for u in us], None, None
        d = {"n": len(us), "countries": len({u["country"] for u in us}),
             "younger_end": int(sum(u["_o1"] < 0 for u in us)),
             "judge_1": counts(od, 1), "judge_05": counts(od, 0.5), "judge_2": counts(od, 2),
             "tdr_lower_end": int(sum(u["t1"] < 0 for u in us)), "tdr_judge_1": counts([u["_td"] for u in us], 1),
             "median_od": float(np.median(od))}
        return d

    x, y = [u["_o0"] for u in units], [u["_od"] for u in units]
    a, b = fit(x, y)
    rng, bs = np.random.default_rng(SEED), []
    xa, ya = np.asarray(x), np.asarray(y)
    for _ in range(REPS):
        i = rng.integers(0, len(xa), len(xa))
        bs.append(fit(xa[i], ya[i])[1])
    # 같은 관계를 비율로 다시 본다: 격차(%p)는 나라 부양비가 오르면 비율이 같아도 벌어지기 때문이다
    lx = np.log([u["cityOADR"][0] / u["natOADR"][0] for u in units]) * 100
    ly = np.log([(u["cityOADR"][1] / u["natOADR"][1]) / (u["cityOADR"][0] / u["natOADR"][0]) for u in units]) * 100
    ra, rb = fit(lx, ly)
    rng2, rbs = np.random.default_rng(SEED + 1), []
    for _ in range(REPS):
        i = rng2.integers(0, len(lx), len(lx))
        rbs.append(fit(lx[i], ly[i])[1])
    ratio = {"b": rb, "ci": [float(np.percentile(rbs, 2.5)), float(np.percentile(rbs, 97.5))], "r": float(np.corrcoef(lx, ly)[0, 1]),
             "lower": int((ly < 0).sum()), "n": len(ly)}
    multi = {}
    for u in units:
        if u["comparable"]:
            multi.setdefault(u["country"], []).append(u["judge"])
    multi = {c: j for c, j in multi.items() if len(j) >= 2}
    out = {
        "all": block(units), "top": block(top), "others": block([u for u in units if not u["top"]]),
        "without_usa": block([u for u in units if u["country"] != "미국"]),
        "by_country": {c: {"n": len(j), "judge": [j.count("젊어짐"), j.count("유지"), j.count("늙어짐")]} for c, j in multi.items()},
        "mixed_countries": {"n": len(multi), "mixed": int(sum(len(set(j)) > 1 for j in multi.values())),
                            "same": [c for c, j in multi.items() if len(set(j)) == 1]},
        "fit": {"a": a, "b": b, "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], "r": float(np.corrcoef(xa, ya)[0, 1])},
        "fit_ratio": ratio,
        "mean_age_top": {"n": len(top), "younger_end": int(sum(cc[u["code"]][1] < 0 for u in top)),
                         "judge_03": counts(agd, 0.3), "same_sign_as_oadr": int(sum((d < 0) == (u["_od"] < 0) for d, u in zip(agd, top)))},
        "types": {t: sum(u["type"] == t for u in units) for t in ["젊음 강화", "젊음 약화", "유지", "늙음 약화", "늙음 강화"]},
    }
    for u in units:
        for k in ("_od", "_o0", "_o1", "_td"):
            del u[k]
    meta = {"threshold": 1.0, "unit": "도시 하나(시·군 방식 단위, 공식 대도시는 하나)", "fit": out["fit"],
            "source": "각국 통계청 기초 단위 연령별 인구(팀 비교 사이트 시·군 방식), analysis/q1_largest_sigun.py · q1_city_units.py"}
    (SITE / "data" / f"rq1_world_city{SUF}.js").write_text(
        "window.RQ1W=" + json.dumps({"units": units, "aux": [], "meta": meta, "sum": out}, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    (HERE / f"q1_city_units{SUF}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    for u in sorted(top, key=lambda u: u["od"]):
        print(f'{u["name"]:10s} 부양비 격차 변화 {u["od"]:+.2f} {u["judge"]} | 평균연령 차 {u["age0"]:+.2f} → {u["age1"]:+.2f} ({u["aged"]:+.2f}세)')


if __name__ == "__main__":
    main()
