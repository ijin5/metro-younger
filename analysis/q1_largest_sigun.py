"""질문 1의 '나라에서 가장 큰 도시'를 시·군 방식 단위로 다시 계산한다(OECD 도시권 대신).

단위와 규칙은 모두 팀 비교 사이트(SCGC 공유 폴더 4_Working outputs/intl_subnational_age_20261128)에서 이미 쓰는 것을 따른다.
  단위        시·군 방식(code/sigun.py). 가장 작은 기초 단위이고 공식 대도시는 하나로 묶는다(서울, 도쿄도, 그레이터 런던, 뉴욕시 등).
  가장 큰 도시  code/cities.py의 '최대 도시'(시 경계 인구가 가장 많은 도시). 아래 CITY에 그대로 옮겼다.
  기간        tables/country_metrics_sigun.csv의 y0→y1(나라마다 최근 연도와 그 10년 전).
  다른 대도시   code/bigcities.py와 같이 끝 연도 인구 100만 명 이상인 시·군 방식 단위(가장 큰 도시 제외).
  나라 값      tables/unit_level_sigun.csv에 있는 단위의 합(cities.py와 같은 범위).
  시·군급 나라  tables/country_rank.csv의 comparable(기초 단위, 평균 50만 명 이하, 2012년 이후 10년)인 10개국.
              나머지 8개국은 도·주 단위이거나 시기가 달라 따로 표시한다.

지표는 발표의 질문 1과 같다.
  노년부양비 = 65세 이상 ÷ 15~64세 × 100, 격차 = 도시 − 나라(%p), 10년 변화 od = 끝 해 격차 − 처음 해 격차
  판정: od ≤ −t 젊어짐, |od| < t 유지, od ≥ +t 늙어짐 (t = 1, 0.5, 2)
  나눠 보기: ln(도시/나라) 노년부양비 변화 = [65세 이상 증가(도시) − 나라] − [15~64세 증가(도시) − 나라] (로그 증가율, y0→y1)

입력(읽기만): 위 폴더의 tables/age17s_<키>.csv.gz, korea_sigun161_single_age.csv.gz, unit_level_sigun.csv,
              country_metrics_sigun.csv, country_rank.csv, 그리고 ../site_src/data/rq1_largest.js(도시권 값과 견주려고)
출력: ../site_src/data/rq1_largest_sigun.js (window.RQ1S), q1_largest_sigun.json, q1_largest_sigun_cities.csv

10분 발표용 판(2026-12-13): Q1_VARIANT=talk10 으로 실행하면 인도(2001→2011 센서스라 자료가 오래됨)를 빼고,
도시 이름을 행정 명칭 없이(도쿄도 → 도쿄, 그레이터 런던 → 런던) 써서 *_talk10 파일에 따로 쓴다. 전체판이 읽는 파일은 그대로 둔다.

10분판에 더한 6개국(2026-12-13 저녁): 인구 1,000만 명 이상인 OECD 회원국 가운데 팀 비교 사이트에 없던 나라를 더했다(EXTRA).
  벨기에 · 그리스  팀 결과표 tables/age17_<나라>_OECDTL3.csv.gz (OECD 지역 통계 TL3, 2014→2024)
  체코 · 칠레 · 콜롬비아  팀 폴더 2_Data/raw/intl_subnational/OECD/oecd_regional_age_<해>.csv (OECD TL3, 2012→2022)
  스웨덴  팀 결과표 tables/age17_SWE_KOM.csv.gz (코뮌, 2012→2022). 기초 단위라 시·군 크기 단위로 센다.
  나라 값은 다른 나라처럼 그 표에 있는 단위의 합이다. 네덜란드와 포르투갈도 1,000만 명 이상이지만
  암스테르담 · 리스본 단위가 처음 해 자료에 없어 넣지 못했다(단위 코드가 바뀌었다).
"""
import csv
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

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
T = _team_root() / "4_Working outputs" / "intl_subnational_age_20261128" / "tables"
AGES = ["Y_LT5"] + [f"Y{a}T{a+4}" for a in range(5, 80, 5)] + ["Y_GE80"]
K_COLS, W_COLS, E_COLS = AGES[0:3], AGES[3:13], AGES[13:17]
BIG = 1_000_000
SEED, REPS = 20261212, 10000

# 키, 나라, 가장 큰 도시 이름, 시·군 방식 단위(code/cities.py의 '최대 도시' 또는 '수도·최대 도시')
CITY = [
    ("KOR", "한국", "서울", ["서울"]),
    ("JPN", "일본", "도쿄도", ["13"]),
    ("THA", "태국", "방콕", ["TH10"]),
    ("PHL", "필리핀", "마닐라 수도권", ["NCR"]),
    ("GBR", "영국", "그레이터 런던", ["LONDON"]),
    ("FRA_OECDTL3", "프랑스", "파리", ["FR101"]),
    ("DEU_OECDTL3", "독일", "베를린", ["DE300"]),
    ("ITA", "이탈리아", "로마(도)", ["Roma"]),
    ("ESP", "스페인", "마드리드", ["28079"]),
    ("POL", "폴란드", "바르샤바", ["07141286501"]),
    ("TUR_OECDTL3", "튀르키예", "이스탄불", ["TR100"]),
    ("MEX_OECDTL3", "멕시코", "멕시코시티", ["ME09R1", "ME09R2"]),
    ("USA", "미국", "뉴욕시", ["NYC"]),
    ("CAN", "캐나다", "토론토", ["2021A00033520"]),
    ("AUS", "호주", "그레이터 시드니", ["1GSYD"]),
    ("IND", "인도", "뭄바이", ["MUMBAI"]),
    ("ZAF", "남아공", "요하네스버그", ["ZA798"]),
    ("ARG", "아르헨티나", "부에노스아이레스시", ["CABA"]),
]
# 10분 발표용 판: 인도를 빼고 도시 이름만 쓴다
VARIANT = os.environ.get("Q1_VARIANT", "")
assert VARIANT in ("", "talk10"), VARIANT
SUF = "_" + VARIANT if VARIANT else ""
SHORT = {"도쿄도": "도쿄", "마닐라 수도권": "마닐라", "그레이터 런던": "런던", "로마(도)": "로마", "뉴욕시": "뉴욕",
         "그레이터 시드니": "시드니", "부에노스아이레스시": "부에노스아이레스", "그레이터 멜버른": "멜버른", "그레이터 브리즈번": "브리즈번",
         "그레이터 애들레이드": "애들레이드", "그레이터 퍼스": "퍼스", "메트로 밴쿠버": "밴쿠버", "하노버 지역": "하노버"}
# 10분판에 더한 6개국: 키 → (자료, 처음 해, 끝 해, 단위 설명, 시·군 크기 단위인가)
EXTRA = {
    "BEL_OECDTL3": ("team:age17_BEL_OECDTL3", 2014, 2024, "OECD TL3(아롱디스망)", False),
    "CZE_OECDTL3": ("oecd:CZE", 2012, 2022, "OECD TL3(주)", False),
    "SWE_KOM": ("team:age17_SWE_KOM", 2012, 2022, "코뮌", True),
    "GRC_OECDTL3": ("team:age17_GRC_OECDTL3", 2014, 2024, "OECD TL3(지역 단위)", False),
    "CHL_OECDTL3": ("oecd:CHL", 2012, 2022, "OECD TL3(도)", False),
    "COL_OECDTL3": ("oecd:COL", 2012, 2022, "OECD TL3", False),
}
if VARIANT == "talk10":
    CITY = [(k, c, SHORT.get(n, n), ids) for k, c, n, ids in CITY if k != "IND"]
    CITY += [("BEL_OECDTL3", "벨기에", "브뤼셀", ["BE100"]), ("CZE_OECDTL3", "체코", "프라하", ["CZ010"]),
             ("SWE_KOM", "스웨덴", "스톡홀름", ["0180"]), ("GRC_OECDTL3", "그리스", "아테네", ["EL303"]),
             ("CHL_OECDTL3", "칠레", "산티아고", ["CL131"]), ("COL_OECDTL3", "콜롬비아", "보고타", ["CO1101"])]
# 도시권(OECD FUA) 계산과 견줄 때 쓰는 이름 짝
FUA_NAME = {"한국": "서울·인천", "일본": "도쿄·요코하마", "영국": "런던", "프랑스": "파리", "독일": "베를린", "스페인": "마드리드",
            "폴란드": "바르샤바", "튀르키예": "이스탄불", "미국": "뉴욕", "캐나다": "토론토", "호주": "시드니",
            "남아공": "요하네스버그", "아르헨티나": "부에노스아이레스"}


def load_js(p):
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def age17(key):
    if key == "KOR":   # code/analyze_countries.py와 같은 방법: 시군 161 1세 자료를 17구간으로
        L = pd.read_csv(T / "korea_sigun161_single_age.csv.gz", index_col=[0, 1])
        L.columns = L.columns.astype(int)
        kor = pd.DataFrame({AGES[k]: L.loc[:, 5 * k:5 * k + 4].sum(axis=1) for k in range(16)})
        kor[AGES[16]] = L.loc[:, 80:].sum(axis=1)
        kor = kor.reset_index().rename(columns={"unit": "unit_id"})
        kor["unit_name"] = kor["unit_id"]
        return kor
    return pd.read_csv(T / f"age17s_{key}.csv.gz", dtype={"unit_id": str})


def _oecd_raw(iso, year):
    """OECD 지역 통계 원자료에서 한 나라의 TL3 단위 × 17개 연령 구간을 꺼낸다."""
    raw = _team_root() / "2_Data" / "raw" / "intl_subnational" / "OECD" / f"oecd_regional_age_{year}.csv"
    df = pd.read_csv(raw, low_memory=False)
    df = df[(df.COUNTRY == iso) & (df.TERRITORIAL_LEVEL == "TL3") & df.AGE.isin(AGES)]
    p = df.pivot_table(index="REF_AREA", columns="AGE", values="OBS_VALUE", aggfunc="first").reindex(columns=AGES)
    assert len(p) and p.notna().all().all(), (iso, year)
    p.index.name = "unit_id"
    p["unit_name"] = p.index
    return p


_TABLES = {}


def frames(key):
    """한 나라의 처음 해 · 끝 해 단위 표(unit_id 색인)와 기간, 단위 설명, 시·군 크기 단위 여부."""
    if key in EXTRA:
        src, y0, y1, kind, comparable = EXTRA[key]
        how, name = src.split(":")
        if how == "oecd":
            a0, a1 = _oecd_raw(name, y0), _oecd_raw(name, y1)
        else:
            A = pd.read_csv(T / f"{name}.csv.gz", dtype={"unit_id": str})
            a0, a1 = A[A.year == y0].set_index("unit_id"), A[A.year == y1].set_index("unit_id")
            assert a0[AGES].notna().all().all() and a1[AGES].notna().all().all(), key
        assert len(a0) and set(a0.index) == set(a1.index), (key, len(a0), len(a1))
        return a0, a1, y0, y1, kind, comparable
    if not _TABLES:
        _TABLES["M"] = pd.read_csv(T / "country_metrics_sigun.csv").set_index("key")
        _TABLES["R"] = pd.read_csv(T / "country_rank.csv").set_index("key")
        _TABLES["U"] = pd.read_csv(T / "unit_level_sigun.csv", dtype={"unit_id": str})
    M, R, U = _TABLES["M"], _TABLES["R"], _TABLES["U"]
    y0, y1 = int(M.loc[key, "y0"]), int(M.loc[key, "y1"])
    assert y1 > y0, key
    A = age17(key)
    keep = set(U.loc[U.key == key, "unit_id"])
    A = A[A.unit_id.isin(keep) & A.year.isin([y0, y1])]
    return (A[A.year == y0].set_index("unit_id"), A[A.year == y1].set_index("unit_id"), y0, y1,
            str(M.loc[key, "unit"]), bool(R.loc[key, "comparable"]))


MID = np.array([2.5] + [a + 2.5 for a in range(5, 80, 5)] + [86.0])   # 팀 코드 analyze_countries.py와 같은 구간 중간값


def mean_age(df):
    v = df[AGES].to_numpy(float).sum(axis=0)
    return float(v @ MID / v.sum())


def kwe(df):
    return {"K": float(df[K_COLS].to_numpy().sum()), "W": float(df[W_COLS].to_numpy().sum()),
            "E": float(df[E_COLS].to_numpy().sum())}


def oadr(g):
    return 100 * g["E"] / g["W"]


def lg(a, b):
    return float(np.log(b / a))


def measure(c0, c1, n0, n1):
    o0, o1 = oadr(c0) - oadr(n0), oadr(c1) - oadr(n1)
    tot = lambda g: g["K"] + g["W"] + g["E"]
    e = lg(c0["E"], c1["E"]) - lg(n0["E"], n1["E"])
    w = lg(c0["W"], c1["W"]) - lg(n0["W"], n1["W"])
    k = lg(c0["K"], c1["K"]) - lg(n0["K"], n1["K"])
    t = lg(tot(c0), tot(c1)) - lg(tot(n0), tot(n1))
    od = o1 - o0
    tdr = lambda g: 100 * (g["K"] + g["E"]) / g["W"]   # 총부양비(0~14세 + 65세 이상) ÷ 15~64세
    t1gap, tdd = tdr(c1) - tdr(n1), (tdr(c1) - tdr(n1)) - (tdr(c0) - tdr(n0))
    ydr = lambda g: 100 * g["K"] / g["W"]              # 유소년부양비 0~14세 ÷ 15~64세
    y1gap, ydd = ydr(c1) - ydr(n1), (ydr(c1) - ydr(n1)) - (ydr(c0) - ydr(n0))
    return {"y1gap": y1gap, "ydd": ydd, "t1gap": t1gap, "tdd": tdd, "o0": o0, "o1": o1, "od": od, "cityOADR": [oadr(c0), oadr(c1)], "natOADR": [oadr(n0), oadr(n1)],
            "judge": "젊어짐" if od <= -1 else "늙어짐" if od >= 1 else "유지",
            "e": e * 100, "w": w * 100, "k": k * 100, "t": t * 100, "rel_oadr": (e - w) * 100,
            "share": 100 * tot(c0) / tot(n0), "pop_y1": tot(c1)}


def judge_counts(od, t):
    od = np.asarray(od)
    return [int((od <= -t).sum()), int((np.abs(od) < t).sum()), int((od >= t).sum())]


def ols_slope(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def boot(fn, x, y, seed):
    rng, x, y, out = np.random.default_rng(seed), np.asarray(x, float), np.asarray(y, float), []
    for _ in range(REPS):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) == 0 or np.ptp(y[i]) == 0:
            continue
        out.append(fn(x[i], y[i]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def block(rs):
    od = [r["od"] for r in rs]
    med = lambda k: float(np.median([r[k] for r in rs])) if rs else None
    return {"n": len(rs), "countries": len({r["country"] for r in rs}),
            "younger_end": int(sum(r["o1"] < 0 for r in rs)),
            "judge_1": judge_counts(od, 1.0), "judge_05": judge_counts(od, 0.5), "judge_2": judge_counts(od, 2.0),
            "median_od": med("od"), "median_o1": med("o1"),
            "tdr_lower_end": int(sum(r["t1gap"] < 0 for r in rs)), "tdr_judge_1": judge_counts([r["tdd"] for r in rs], 1.0),
            "w_med": med("w"), "e_med": med("e"), "k_med": med("k"),
            "w_pos": int(sum(r["w"] > 0 for r in rs)), "e_pos": int(sum(r["e"] > 0 for r in rs)),
            "k_pos": int(sum(r["k"] > 0 for r in rs)), "rel_neg": int(sum(r["rel_oadr"] < 0 for r in rs)),
            # 나라 대비 노년부양비가 낮아진 곳에서 그 몫이 15~64세 쪽에서 더 컸던 곳
            "w_dominant": int(sum((r["rel_oadr"] < 0) and (r["w"] > 0) and (r["w"] >= -r["e"]) for r in rs))}


def main():
    fua = {c["name"]: c for c in load_js(SITE / "data" / "rq1_largest.js")["cities"]}

    top, rest = [], []
    for key, country, name, ids in CITY:
        a0, a1, y0, y1, unit_kind, comparable = frames(key)
        assert set(ids) <= set(a0.index) and set(ids) <= set(a1.index), (key, ids)
        n0, n1 = kwe(a0), kwe(a1)
        base = {"key": key, "country": country, "period": f"{y0}→{y1}", "unit_kind": unit_kind,
                "n_units": int(len(a1)), "comparable": comparable}
        t = dict(base, name=name, top=True, unit_id="+".join(ids), **measure(kwe(a0.loc[ids]), kwe(a1.loc[ids]), n0, n1))
        # 평균연령 차(도시 − 나라, 세). 팀 도시 비교표에 없는 나라(EXTRA)에서 q1_city_units.py가 쓴다
        t["age_gap"] = [mean_age(a0.loc[ids]) - mean_age(a0), mean_age(a1.loc[ids]) - mean_age(a1)]
        # 다른 대도시: 끝 연도 인구 100만 명 이상인 다른 단위(두 해 모두 값이 있는 곳)
        others = []
        tot1 = a1[AGES].sum(axis=1)
        for uid in tot1.index[(tot1 >= BIG) & ~tot1.index.isin(ids)]:
            if uid not in a0.index or uid.endswith("WHOLE_STATE"):   # 미국 코네티컷은 주 전체가 한 단위라 도시로 세지 않는다
                continue
            others.append(dict(base, name=str(a1.loc[uid, "unit_name"]), unit_id=uid, top=False,
                               **measure(kwe(a0.loc[[uid]]), kwe(a1.loc[[uid]]), n0, n1)))
        t["n_big_others"] = len(others)
        t["rest_mean_od"] = float(np.mean([o["od"] for o in others])) if others else None
        t["rest_mean_w"] = float(np.mean([o["w"] for o in others])) if others else None
        f = fua.get(FUA_NAME.get(country))
        t["fua_name"], t["fua_od"], t["fua_judge"] = (f["name"], f["od"], f["judge"]) if f else (None, None, None)
        top.append(t)
        rest += others

    top.sort(key=lambda r: r["od"])
    comp = [r for r in top if r["comparable"]]
    rest_comp = [r for r in rest if r["comparable"]]
    multi = [r for r in top if r["rest_mean_od"] is not None]
    multi_c = [r for r in multi if r["comparable"]]

    def within(rs):
        return {"countries": len(rs), "top_lower": int(sum(r["od"] < r["rest_mean_od"] for r in rs)),
                "exceptions": [r["name"] for r in rs if not r["od"] < r["rest_mean_od"]],
                "median_gap": float(np.median([r["od"] - r["rest_mean_od"] for r in rs])),
                "w_higher": int(sum(r["w"] > r["rest_mean_w"] for r in rs))}

    def rel(rs, seed):
        o0, od, sh = [r["o0"] for r in rs], [r["od"] for r in rs], [r["share"] for r in rs]
        return {"slope": ols_slope(o0, od), "slope_ci": boot(ols_slope, o0, od, seed),
                "share_od_rho": spearman(sh, od), "share_od_ci": boot(spearman, sh, od, seed + 1)}

    both = [r for r in top if r["fua_od"] is not None]
    out = {
        "top": dict(block(top), within=within(multi), **rel(top, SEED)),
        "top_comparable": dict(block(comp), within=within(multi_c), **rel(comp, SEED + 10)),
        "rest": block(rest), "rest_comparable": block(rest_comp),
        "fua_compare": {"n": len(both),
                        "same_judge": int(sum(r["judge"] == r["fua_judge"] for r in both)),
                        "rows": [{"country": r["country"], "sigun": r["name"], "sigun_od": r["od"], "sigun_judge": r["judge"],
                                  "fua": r["fua_name"], "fua_od": r["fua_od"], "fua_judge": r["fua_judge"]} for r in both]},
        "meta": {"unit": "시·군 방식(가장 작은 기초 단위, 공식 대도시는 하나)", "big": BIG, "seed": SEED, "reps": REPS,
                 "rule": "code/cities.py의 최대 도시(시 경계 인구 기준), 기간은 country_metrics_sigun.csv의 y0→y1"},
    }
    keep = ["key", "country", "name", "period", "unit_kind", "comparable", "o0", "o1", "od", "judge", "cityOADR", "natOADR",
            "w", "e", "k", "t", "rel_oadr", "share", "pop_y1", "t1gap", "tdd", "y1gap", "ydd", "unit_id", "n_big_others", "rest_mean_od", "rest_mean_w",
            "fua_name", "fua_od", "fua_judge"] + (["age_gap"] if VARIANT == "talk10" else [])
    cities = [{k: r.get(k) for k in keep} for r in top]
    # 다른 100만 도시는 시·군 크기 단위인 나라만 싣는다(도·주 단위 나라는 도시가 아닌 지역이 섞여 평균에만 썼다)
    others = [{k: r.get(k) for k in ["key", "country", "name", "unit_id", "period", "unit_kind", "comparable", "o0", "o1", "od", "judge",
                                     "cityOADR", "natOADR", "w", "e", "k", "pop_y1", "t1gap", "tdd", "y1gap", "ydd"]}
              for r in sorted(rest_comp, key=lambda r: r["od"])]
    (SITE / "data" / f"rq1_largest_sigun{SUF}.js").write_text(
        "window.RQ1S=" + json.dumps(dict(out, cities=cities, others=others), ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    (HERE / f"q1_largest_sigun{SUF}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    with (HERE / f"q1_largest_sigun{SUF}_cities.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=keep)
        w.writeheader()
        for r in cities:
            w.writerow({k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()})

    for r in top:
        print(f"{'*' if r['comparable'] else ' '} {r['country']:6s} {r['name']:12s} {r['period']} o0={r['o0']:+6.2f} o1={r['o1']:+6.2f} "
              f"od={r['od']:+5.2f} {r['judge']} w={r['w']:+5.1f} e={r['e']:+5.1f} share={r['share']:4.1f}% "
              f"다른 100만={r['n_big_others']} 평균={r['rest_mean_od']} | 도시권 {r['fua_name']} {r['fua_od']} {r['fua_judge']}")
    print(json.dumps({k: out[k] for k in ("top", "top_comparable", "rest", "rest_comparable")}, ensure_ascii=False, indent=1))
    print("fua same judge", out["fua_compare"]["same_judge"], "/", out["fua_compare"]["n"])


if __name__ == "__main__":
    main()
