"""질문 1을 나라별 가장 큰 도시 하나씩만 골라 다시 계산한다.

입력
  ../site_src/data/rq1_world.js   발표 페이지의 질문 1 자료(window.RQ1W, 110곳: OECD FUA 105 + OECD 지역 5)
  oecd_fua_raw_age.csv            OECD Regions and Cities FUA 연령별 인구(2010·2015·2020·2024),
                                  SCGC 공유 폴더 6_Research notes/pilot_metro_age 에서 복사

고르는 규칙
  FUA가 있는 18개국: 2015년 FUA 총인구가 가장 큰 곳(분석 처음 해 2013에 가장 가까운 해).
    끝 해 인구로 고르면 그 사이에 커진(젊어졌을 가능성이 큰) 도시를 고르게 되므로 처음 쪽 인구를 쓴다.
  OECD 지역 값만 있는 4개국: 튀르키예는 이스탄불(TR100), 나머지 3개국은 자료가 한 곳뿐이라 그곳.

계산은 원래 질문 1과 같다.
  격차 = 도시권 노년부양비 − 나라 노년부양비(%p), 10년 변화 od = 끝 해 격차 − 처음 해 격차
  판정: od ≤ −t 젊어짐, |od| < t 유지, od ≥ +t 늙어짐 (t = 1, 0.5, 2)
  출발점과 변화: od를 처음 해 격차 o0에 최소제곱 회귀, 도시를 다시 뽑는 부트스트랩 95% 구간

출력
  ../site_src/data/rq1_largest.js  (window.RQ1L)
  q1_largest_cities.csv, q1_largest_summary.json
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site_src"
RAW = HERE / "oecd_fua_raw_age.csv"
SEED, REPS = 20261205, 10000
REG_PICK = {"튀르키예": "TR100"}  # 이스탄불. 앙카라(TR510)보다 크다


def load_js(path):
    s = path.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def fua_pop(year):
    out = {}
    with RAW.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["TERRITORIAL_LEVEL"] == "FUA" and r["year"] == str(year) and r["_T"]:
                out[r["REF_AREA"]] = float(r["_T"])
    return out


def judge_counts(od, t):
    od = np.asarray(od)
    return [int((od <= -t).sum()), int((np.abs(od) < t).sum()), int((od >= t).sum())]


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
    return float(y.mean() - b * x.mean()), float(b)


def boot_slope(x, y, rng):
    x, y = np.asarray(x, float), np.asarray(y, float)
    n, bs = len(x), []
    for _ in range(REPS):
        i = rng.integers(0, n, n)
        xi = x[i]
        if np.ptp(xi) == 0:
            continue
        bs.append(ols(xi, y[i])[1])
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def summary(units, rng):
    o0 = [u["o0"] for u in units]
    od = [u["od"] for u in units]
    a, b = ols(o0, od)
    return {
        "n": len(units),
        "countries": len({u["country"] for u in units}),
        "younger_end": int(sum(u["o1"] < 0 for u in units)),
        "judge_1": judge_counts(od, 1.0),
        "judge_05": judge_counts(od, 0.5),
        "judge_2": judge_counts(od, 2.0),
        "median_od": float(np.median(od)),
        "median_o0": float(np.median(o0)),
        "median_o1": float(np.median([u["o1"] for u in units])),
        "intercept": a,
        "slope": b,
        "slope_ci": boot_slope(o0, od, rng),
    }


def main():
    W = load_js(SITE / "data" / "rq1_world.js")
    U = W["units"]
    p15 = fua_pop(2015)

    by = {}
    for u in U:
        by.setdefault(u["country"], []).append(u)

    picks, notes = [], []
    for c, us in by.items():
        fua = [u for u in us if u["src"] == "FUA"]
        if fua:
            ranked = sorted(fua, key=lambda u: p15.get(u["code"], -1), reverse=True)
            top = ranked[0]
            assert p15.get(top["code"], -1) > 0, top["code"]
            second = ranked[1] if len(ranked) > 1 else None
            top = dict(top, pop2015=p15[top["code"]], n_country=len(us),
                       second=(second["name"] if second else None),
                       pop2015_second=(p15.get(second["code"]) if second else None))
        else:
            code = REG_PICK.get(c)
            top = next(u for u in us if u["code"] == code) if code else us[0]
            assert code or len(us) == 1, c
            top = dict(top, pop2015=None, n_country=len(us), second=None, pop2015_second=None)
        # 그 나라 나머지 도시들과 견줌(같은 나라 안에 두 곳 이상일 때)
        rest = [u for u in us if u["code"] != top["code"]]
        top["rest_mean_od"] = float(np.mean([u["od"] for u in rest])) if rest else None
        picks.append(top)

    picks.sort(key=lambda u: u["od"])
    rest_all = [u for u in U if u["code"] not in {p["code"] for p in picks}]

    rng = np.random.default_rng(SEED)
    S_all = summary(U, np.random.default_rng(SEED))
    S_top = summary(picks, rng)
    S_rest = summary(rest_all, np.random.default_rng(SEED))

    multi = [p for p in picks if p["rest_mean_od"] is not None]
    S_top["within"] = {
        "countries": len(multi),
        "top_lower": int(sum(p["od"] < p["rest_mean_od"] for p in multi)),
        "median_gap": float(np.median([p["od"] - p["rest_mean_od"] for p in multi])),
        # 그 나라 도시들 가운데 10년 변화가 가장 작은(가장 많이 젊어진) 곳이 가장 큰 도시인 나라 수
        "top_min": int(sum(p["od"] <= min(u["od"] for u in by[p["country"]]) for p in multi)),
        "exceptions": [p["name"] for p in multi if not p["od"] < p["rest_mean_od"]],
    }

    # 시드니와 멜버른은 인구가 거의 같아(2015 480만 대 467만, 2024에는 멜버른이 6천 명 많음) 바꿔 끼워 본다
    alt = [u for u in U if u["code"] == "AUS001F"][0]
    swapped = [alt if p["country"] == "호주" else p for p in picks]
    S_top["swap_melbourne"] = {
        "younger_end": int(sum(u["o1"] < 0 for u in swapped)),
        "judge_1": judge_counts([u["od"] for u in swapped], 1.0),
        "slope": ols([u["o0"] for u in swapped], [u["od"] for u in swapped])[1],
    }

    keep = ["code", "name", "en", "country", "src", "period", "lat", "lon", "o0", "o1", "od",
            "cityOADR", "natOADR", "judge", "pop2015", "n_country", "second", "pop2015_second", "rest_mean_od"]
    rows = [{k: p.get(k) for k in keep} for p in picks]

    out = {"cities": rows, "top": S_top, "rest": S_rest, "all": S_all,
           "meta": {"rule": "나라마다 2015년 OECD FUA 인구가 가장 큰 도시권 1곳(OECD 지역 값만 있는 4개국은 그 지역)",
                    "seed": SEED, "reps": REPS}}
    (SITE / "data" / "rq1_largest.js").write_text(
        "window.RQ1L=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (HERE / "q1_largest_summary.json").write_text(
        json.dumps({k: out[k] for k in ("top", "rest", "all", "meta")}, ensure_ascii=False, indent=2), encoding="utf-8")
    with (HERE / "q1_largest_cities.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keep)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()})

    print(json.dumps({k: out[k] for k in ("top", "rest", "all")}, ensure_ascii=False, indent=1))
    for r in rows:
        print(f"{r['country']:6s} {r['name']:10s} {r['src']} {r['period']} pop15={r['pop2015']} o0={r['o0']:+.2f} o1={r['o1']:+.2f} od={r['od']:+.2f} {r['judge']} rest={r['rest_mean_od']} 2nd={r['second']}")


if __name__ == "__main__":
    main()
