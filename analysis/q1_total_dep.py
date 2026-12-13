"""질문 1을 총부양비로 다시 계산해 노년부양비 결과와 견준다.

총부양비 = (0~14세 + 65세 이상) ÷ 15~64세 × 100 = 유소년부양비 + 노년부양비.
분모가 같으므로 격차도 더해진다: 총부양비 격차 = 유소년 격차(y) + 노년 격차(o).
rq1_world.js 의 o0·o1·od(노년), y1·yd(유소년, y0 = y1 − yd)로 110곳 모두 계산한다.
(유소년 값은 OECD 원자료 2015·2020년 값과 r 0.98·0.94로 맞는 것을 확인했다.)

출력: q1_total_dep.json, q1_total_dep_units.csv
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site_src"
SEED, REPS = 20261205, 10000


def load_js(p):
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def judge(v, t=1.0):
    return "젊어짐" if v <= -t else ("늙어짐" if v >= t else "유지")


def counts(v, t):
    v = np.asarray(v)
    return [int((v <= -t).sum()), int((np.abs(v) < t).sum()), int((v >= t).sum())]


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
    return float(y.mean() - b * x.mean()), float(b)


def boot(x, y, seed):
    rng, x, y, out = np.random.default_rng(seed), np.asarray(x, float), np.asarray(y, float), []
    for _ in range(REPS):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) > 0:
            out.append(ols(x[i], y[i])[1])
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def mixed_countries(units, key):
    by = {}
    for u in units:
        by.setdefault(u["country"], set()).add(judge(u[key]))
    multi = [c for c in by if sum(1 for u in units if u["country"] == c) >= 2]
    return len(multi), sum(1 for c in multi if len(by[c]) > 1)


def summary(units, k0, k1, kd, seed):
    x, y = [u[k0] for u in units], [u[kd] for u in units]
    a, b = ols(x, y)
    nm, nmix = mixed_countries(units, kd)
    return {"n": len(units), "below_nation_end": int(sum(u[k1] < 0 for u in units)),
            "judge_1": counts(y, 1), "judge_05": counts(y, 0.5), "judge_2": counts(y, 2),
            "median_change": float(np.median(y)), "slope": b, "slope_ci": boot(x, y, seed),
            "multi_countries": nm, "mixed_countries": nmix}


def main():
    W = load_js(SITE / "data" / "rq1_world.js")
    L = load_js(SITE / "data" / "rq1_largest.js")
    top = {c["code"] for c in L["cities"]}
    U = []
    for u in W["units"]:
        y0 = u["y1"] - u["yd"]
        U.append(dict(u, y0=y0, t0=u["o0"] + y0, t1=u["o1"] + u["y1"], td=u["od"] + u["yd"], top=u["code"] in top))

    T = [u for u in U if u["top"]]
    R = [u for u in U if not u["top"]]
    out = {}
    for name, grp in (("all", U), ("top", T), ("rest", R)):
        out[name] = {"old": summary(grp, "o0", "o1", "od", SEED), "total": summary(grp, "t0", "t1", "td", SEED),
                     "youth_median_change": float(np.median([u["yd"] for u in grp]))}

    # 판정이 바뀐 곳(±1%p)
    flips = [(u["name"], u["country"], judge(u["od"]), judge(u["td"]), round(u["od"], 2), round(u["yd"], 2), round(u["td"], 2))
             for u in U if judge(u["od"]) != judge(u["td"])]
    out["flips"] = {"n": len(flips), "rows": flips,
                    "pairs": {f"{a}→{b}": sum(1 for f in flips if (f[2], f[3]) == (a, b))
                              for a in ("젊어짐", "유지", "늙어짐") for b in ("젊어짐", "유지", "늙어짐") if a != b}}
    od, td, yd = (np.array([u[k] for u in U]) for k in ("od", "td", "yd"))
    out["corr"] = {"od_td": float(np.corrcoef(od, td)[0, 1]), "od_yd": float(np.corrcoef(od, yd)[0, 1])}
    # 끝 해에 나라보다 '젊은'(노년 격차 < 0)데 총부양비는 나라보다 높은 곳: 아이가 많아서
    out["young_but_high_total"] = [(u["name"], u["country"], round(u["o1"], 2), round(u["y1"], 2), round(u["t1"], 2))
                                   for u in U if u["o1"] < 0 and u["t1"] >= 0]
    # 같은 나라 안: 가장 큰 도시가 다른 도시 평균보다 총부양비 변화가 작았나
    w = []
    for c in {u["country"] for u in T}:
        rs = [u for u in R if u["country"] == c]
        t = next(u for u in T if u["country"] == c)
        if rs:
            w.append((t["name"], t["td"] - float(np.mean([u["td"] for u in rs]))))
    out["top_within_total"] = {"countries": len(w), "top_lower": sum(1 for _, g in w if g < 0),
                               "exceptions": [n for n, g in w if g >= 0]}

    (HERE / "q1_total_dep.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with (HERE / "q1_total_dep_units.csv").open("w", newline="", encoding="utf-8-sig") as f:
        ks = ["code", "name", "country", "src", "period", "top", "o0", "o1", "od", "y0", "y1", "yd", "t0", "t1", "td"]
        wr = csv.DictWriter(f, fieldnames=ks + ["judge_old", "judge_total"])
        wr.writeheader()
        for u in U:
            wr.writerow({**{k: u[k] for k in ks}, "judge_old": judge(u["od"]), "judge_total": judge(u["td"])})
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
