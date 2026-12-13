"""나라별 가장 큰 도시권(제1도시) 추가 분석.

q1_largest.py가 고른 22곳 중 OECD 도시권(FUA) 값이 있는 18곳을 대상으로 한다.

1) 어떻게 젊어졌나: 노년부양비 = 65세 이상 ÷ 15~64세. 나라와 견준 노년부양비의 변화를
   ln(도시/나라) 변화 = [65세 이상 증가(도시) − 나라] − [15~64세 증가(도시) − 나라] (로그 증가율)로 나눈다.
   OECD 원자료의 해가 2010·2015·2020·2024라, 18곳 모두 값이 있는 2015→2020(5년)으로 계산한다.
   같은 나라의 다른 도시권(같은 110곳 안)도 같은 식으로 계산해 견준다.
2) 아이 쪽: 발표 자료(rq1_world.js)의 유소년부양비 격차 10년 변화(yd)를 가장 큰 도시와 나머지로 견준다.
3) 크기와 성장: 2015년 나라 인구 중 그 도시권 비중, 2015→2020 인구 증가(나라 대비)와 10년 변화(od)의 순위상관.

입력: ../site_src/data/rq1_largest.js, ../site_src/data/rq1_world.js, oecd_fua_raw_age.csv, oecd_nat65.csv
출력: q1_largest_more.json, ../site_src/data/rq1_largest_more.js (window.RQ1M)
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site_src"
Y0, Y1 = 2015, 2020
SEED, REPS = 20261205, 10000
ISO = {"포르투갈": "PRT", "폴란드": "POL", "프랑스": "FRA", "이탈리아": "ITA", "덴마크": "DNK", "일본": "JPN",
       "오스트리아": "AUT", "노르웨이": "NOR", "영국": "GBR", "독일": "DEU", "네덜란드": "NLD", "호주": "AUS",
       "벨기에": "BEL", "스웨덴": "SWE", "한국": "KOR", "캐나다": "CAN", "미국": "USA", "스페인": "ESP"}


def load_js(p):
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def read_fua():
    out = {}
    with (HERE / "oecd_fua_raw_age.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["TERRITORIAL_LEVEL"] != "FUA" or not r["_T"]:
                continue
            out[(r["REF_AREA"], int(r["year"]))] = {"W": float(r["Y15T64"]), "E": float(r["Y_GE65"]),
                                                     "K": float(r["Y_LT15"]), "T": float(r["_T"])}
    return out


def read_nat():
    out = {}
    with (HERE / "oecd_nat65.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            T, E, K = float(r["tot"]), float(r["Y_GE65"]), float(r["Y_LT15"])
            out[(r["COUNTRY"], int(r["year"]))] = {"W": T - E - K, "E": E, "K": K, "T": T}
    return out


def lg(a, b):
    return float(np.log(b / a))


def decomp(code, iso, F, N):
    c0, c1, n0, n1 = F.get((code, Y0)), F.get((code, Y1)), N[(iso, Y0)], N[(iso, Y1)]
    if not (c0 and c1):
        return None
    e = lg(c0["E"], c1["E"]) - lg(n0["E"], n1["E"])   # 65세 이상이 나라보다 더(+) 덜(−) 늘었나
    w = lg(c0["W"], c1["W"]) - lg(n0["W"], n1["W"])   # 15~64세가 나라보다 더(+) 덜(−) 늘었나
    k = lg(c0["K"], c1["K"]) - lg(n0["K"], n1["K"])   # 0~14세
    t = lg(c0["T"], c1["T"]) - lg(n0["T"], n1["T"])   # 전체 인구
    return {"e": e * 100, "w": w * 100, "k": k * 100, "t": t * 100, "rel_oadr": (e - w) * 100,
            "share": c0["T"] / n0["T"] * 100}


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def boot_ci(x, y, rng):
    x, y, n, out = np.asarray(x), np.asarray(y), len(x), []
    for _ in range(REPS):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) == 0 or np.ptp(y[i]) == 0:
            continue
        out.append(spearman(x[i], y[i]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def med(v):
    return float(np.median(v)) if len(v) else None


def main():
    L = load_js(SITE / "data" / "rq1_largest.js")
    W = load_js(SITE / "data" / "rq1_world.js")
    F, N = read_fua(), read_nat()
    top_codes = {c["code"] for c in L["cities"]}

    rows = []
    for u in W["units"]:
        if u["src"] != "FUA":
            continue
        d = decomp(u["code"], ISO[u["country"]], F, N)
        if d is None:
            continue
        rows.append(dict(d, code=u["code"], name=u["name"], country=u["country"], od=u["od"], yd=u["yd"],
                         y1=u["y1"], top=u["code"] in top_codes))
    top = [r for r in rows if r["top"]]
    rest = [r for r in rows if not r["top"]]
    assert len(top) == 18, len(top)

    def block(rs):
        return {"n": len(rs),
                "w_med": med([r["w"] for r in rs]), "e_med": med([r["e"] for r in rs]),
                "k_med": med([r["k"] for r in rs]), "t_med": med([r["t"] for r in rs]),
                "rel_med": med([r["rel_oadr"] for r in rs]),
                "w_pos": int(sum(r["w"] > 0 for r in rs)), "e_pos": int(sum(r["e"] > 0 for r in rs)),
                "k_pos": int(sum(r["k"] > 0 for r in rs)),
                "rel_neg": int(sum(r["rel_oadr"] < 0 for r in rs)),
                # 나라 대비 노년부양비가 낮아진 곳에서 그 몫이 15~64세 쪽(−w)에서 더 컸던 곳
                "w_dominant": int(sum((r["rel_oadr"] < 0) and (r["w"] > 0) and (r["w"] >= -r["e"]) for r in rs)),
                "yd_med": med([r["yd"] for r in rs]), "yd_neg": int(sum(r["yd"] < 0 for r in rs)),
                "yd_pos": int(sum(r["yd"] > 0 for r in rs))}

    rng = np.random.default_rng(SEED)
    share = [r["share"] for r in top]
    tgrow = [r["t"] for r in top]
    od = [r["od"] for r in top]
    rel = {
        "share_od": {"rho": spearman(share, od), "ci": boot_ci(share, od, rng)},
        "grow_od": {"rho": spearman(tgrow, od), "ci": boot_ci(tgrow, od, np.random.default_rng(SEED + 1))},
    }
    # 같은 나라 안: 가장 큰 도시의 15~64세 증가가 그 나라 나머지 도시 평균보다 컸나
    within = []
    for t in top:
        rs = [r for r in rest if r["country"] == t["country"]]
        if rs:
            within.append({"country": t["country"], "name": t["name"],
                           "w_gap": t["w"] - float(np.mean([r["w"] for r in rs])),
                           "e_gap": t["e"] - float(np.mean([r["e"] for r in rs])),
                           "k_gap": t["k"] - float(np.mean([r["k"] for r in rs]))})
    out = {
        "period": f"{Y0}→{Y1}",
        "top": block(top), "rest": block(rest),
        "within": {"countries": len(within), "w_higher": int(sum(x["w_gap"] > 0 for x in within)),
                   "e_higher": int(sum(x["e_gap"] > 0 for x in within)),
                   "k_higher": int(sum(x["k_gap"] > 0 for x in within)),
                   "w_gap_med": med([x["w_gap"] for x in within]), "e_gap_med": med([x["e_gap"] for x in within]),
                   "rows": within},
        "rel": rel,
        "cities": sorted([{k: r[k] for k in ("code", "name", "country", "share", "t", "w", "e", "k", "rel_oadr", "od", "yd", "y1")}
                          for r in top], key=lambda r: r["rel_oadr"]),
    }
    (HERE / "q1_largest_more.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (SITE / "data" / "rq1_largest_more.js").write_text(
        "window.RQ1M=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("period", "top", "rest", "rel")}, ensure_ascii=False, indent=1))
    print({k: v for k, v in out["within"].items() if k != "rows"})
    for c in out["cities"]:
        print(f"{c['country']:6s} {c['name']:10s} share={c['share']:5.1f} T={c['t']:+5.1f} W={c['w']:+5.1f} E={c['e']:+5.1f} K={c['k']:+5.1f} relOADR={c['rel_oadr']:+5.1f} od={c['od']:+.2f} yd={c['yd']:+.2f} y1={c['y1']:+.2f}")


if __name__ == "__main__":
    main()
