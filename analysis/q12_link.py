"""질문 1과 질문 2를 같은 도시에서 잇는다.

질문 1 = 도시 하나(시 경계)의 노년부양비 격차 10년 변화(data/rq1_world_city.js, rq1_largest_sigun.js)
질문 2 = 도심(0~15km) 20대 · 30대 세대 순유입률과 유형(data/rq2_first.js, 73곳)
두 자료에 모두 있는 도시를 이름으로 맞춘다(미국은 중심 도시가 든 카운티). 재는 범위와 기간이 달라 탐색용이다.

출력: ../site_src/data/q12_link.js (window.Q12), q12_link.json

환경변수 Q1_VARIANT=talk10 이면 10분 발표용 판의 질문 1 자료(rq1_world_city_talk10.js, rq1_largest_sigun_talk10.js)를 읽고,
그 판에만 있는 브뤼셀 · 스톡홀름 · 아테네를 더해 q12_link_talk10.js, q12_link_talk10.json에 따로 쓴다. 전체판 자료는 그대로다.
"""
import json
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site_src"
SEED, REPS = 20261212, 10000
VARIANT = os.environ.get("Q1_VARIANT", "")
SUF = "_talk10" if VARIANT == "talk10" else ""
# 질문 2의 (나라, 도시) → 질문 1의 단위 id
MATCH = {
    ("한국", "서울"): "서울", ("한국", "부산"): "부산", ("한국", "대구"): "대구", ("한국", "인천"): "인천", ("한국", "광주"): "광주",
    ("한국", "대전"): "대전", ("한국", "울산"): "울산",
    ("일본", "도쿄"): "13", ("일본", "오사카"): "271004", ("일본", "나고야"): "231002", ("일본", "요코하마"): "141003",
    ("일본", "교토"): "261009", ("일본", "후쿠오카"): "401307", ("일본", "히로시마"): "341002", ("일본", "고베"): "281000",
    ("일본", "센다이"): "041009", ("일본", "삿포로"): "011002",
    ("영국", "런던"): "LONDON", ("영국", "버밍엄"): "MET_웨스트미들랜즈", ("영국", "맨체스터"): "MET_그레이터 맨체스터",
    ("영국", "리버풀"): "MET_머지사이드", ("영국", "뉴캐슬"): "MET_타인 앤드 위어",
    ("호주", "시드니"): "1GSYD", ("호주", "멜버른"): "2GMEL", ("호주", "퍼스"): "5GPER", ("호주", "애들레이드"): "4GADE",
    ("독일", "뮌헨"): "DE212", ("독일", "쾰른"): "DEA23", ("스페인", "바르셀로나"): "08019",
    ("프랑스", "파리"): "FR101", ("태국", "방콕"): "TH10", ("필리핀", "마닐라"): "NCR",
    ("미국", "뉴욕"): "NYC", ("미국", "로스앤젤레스"): "06037", ("미국", "시카고"): "17031", ("미국", "휴스턴"): "48201",
    ("미국", "댈러스"): "48113", ("미국", "마이애미"): "12086", ("미국", "필라델피아"): "42101", ("미국", "시애틀"): "53033",
    ("미국", "미니애폴리스"): "27053", ("미국", "애틀랜타"): "13121",
}
if VARIANT == "talk10":   # 10분판 질문 1에만 있는 세 도시(OECD TL3 단위와 스톡홀름 코뮌)
    MATCH.update({("벨기에", "브뤼셀"): "BE100", ("스웨덴", "스톡홀름"): "0180", ("그리스", "아테네"): "EL303"})


def load_js(p):
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def boot(x, y, seed, fn=spearman):
    rng, x, y, out = np.random.default_rng(seed), np.asarray(x, float), np.asarray(y, float), []
    for _ in range(REPS):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) == 0 or np.ptp(y[i]) == 0:
            continue
        out.append(fn(x[i], y[i]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def main():
    W = {u["code"]: u for u in load_js(SITE / "data" / f"rq1_world_city{SUF}.js")["units"]}
    S = load_js(SITE / "data" / f"rq1_largest_sigun{SUF}.js")
    WE = {r["unit_id"]: r for r in S["cities"] + S["others"]}
    Q2 = {(c["country"], c["city"]): c for c in load_js(SITE / "data" / "rq2_first.js")["cities"]}
    rows = []
    for key, code in MATCH.items():
        assert key in Q2, key
        assert code in W, (key, code)
        q, u, r = Q2[key], W[code], WE[code]
        rows.append({"city": key[1], "country": key[0], "q1_name": u["name"], "top": u["top"], "type": q["type"],
                     "od": u["od"], "judge": u["judge"], "w": round(r["w"], 2), "e": round(r["e"], 2),
                     "x20": q["x20"], "y30": q["y30"], "b30_60": q.get("b30_60")})
    od = [r["od"] for r in rows]
    out = {"n": len(rows), "countries": len({r["country"] for r in rows})}
    for k in ("x20", "y30", "w", "e"):
        v = [r[k] for r in rows]
        out[f"od_{k}"] = {"rho": spearman(v, od), "ci": boot(v, od, SEED + len(k) + ord(k[0])), "pearson": float(np.corrcoef(v, od)[0, 1])}
    out["w_x20"] = {"rho": spearman([r["x20"] for r in rows], [r["w"] for r in rows])}
    out["w_y30"] = {"rho": spearman([r["y30"] for r in rows], [r["w"] for r in rows]),
                    "ci": boot([r["y30"] for r in rows], [r["w"] for r in rows], SEED + 7)}
    # 미국을 뺀 값, 나라 평균을 뺀 값(같은 나라 안 도시끼리)
    nus = [r for r in rows if r["country"] != "미국"]
    out["od_y30_no_usa"] = {"n": len(nus), "rho": spearman([r["y30"] for r in nus], [r["od"] for r in nus])}
    by = {}
    for r in rows:
        by.setdefault(r["country"], []).append(r)
    dm = [(r["y30"] - np.mean([t["y30"] for t in g]), r["od"] - np.mean([t["od"] for t in g]), r["x20"] - np.mean([t["x20"] for t in g]))
          for g in by.values() if len(g) >= 3 for r in g]
    out["within_country"] = {"n": len(dm), "countries": int(sum(len(g) >= 3 for g in by.values())),
                             "od_y30_pearson": float(np.corrcoef([d[0] for d in dm], [d[1] for d in dm])[0, 1]),
                             "od_x20_pearson": float(np.corrcoef([d[2] for d in dm], [d[1] for d in dm])[0, 1])}
    types = {}
    for r in rows:
        types.setdefault(r["type"], []).append(r)
    out["by_type"] = {t: {"n": len(g), "median_od": float(np.median([r["od"] for r in g])),
                          "judge": [sum(r["judge"] == j for r in g) for j in ("젊어짐", "유지", "늙어짐")],
                          "cities": [f'{r["city"]} {r["od"]:+.1f}' for r in sorted(g, key=lambda r: r["od"])]} for t, g in types.items()}
    # 도심 20대 순유입이 +10% 이상인 유형(도쿄형 · 서울형 · 런던형 · 중간)과 작은 도시의 10년 변화 중앙값 차이
    big = np.array([r["od"] for r in rows if r["type"] != "20대 순유입이 작은 도시"])
    small = np.array([r["od"] for r in rows if r["type"] == "20대 순유입이 작은 도시"])
    rng, ds = np.random.default_rng(SEED + 99), []
    for _ in range(REPS):
        ds.append(np.median(rng.choice(big, len(big))) - np.median(rng.choice(small, len(small))))
    out["big20_vs_small20"] = {"n": [len(big), len(small)], "median": [float(np.median(big)), float(np.median(small))],
                               "judge_big": [int(sum(r["judge"] == j for r in rows if r["type"] != "20대 순유입이 작은 도시")) for j in ("젊어짐", "유지", "늙어짐")],
                               "diff": float(np.median(big) - np.median(small)),
                               "ci": [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))]}
    tk = np.array([r["od"] for r in rows if r["type"] == "도쿄형"])
    ot = np.array([r["od"] for r in rows if r["type"] in ("서울형", "런던형")])
    ds = [np.median(rng.choice(tk, len(tk))) - np.median(rng.choice(ot, len(ot))) for _ in range(REPS)]
    out["tokyo_vs_seoul_london"] = {"n": [len(tk), len(ot)], "median": [float(np.median(tk)), float(np.median(ot))],
                                    "ci": [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))]}
    # 2026-12-13: '20대가 많이 들수록 더 젊어졌다'까지 말할 수 있는지 본다. 위의 난수 순서를 바꾸지 않으려고 맨 뒤에 둔다
    x, y = np.array([r["x20"] for r in rows], float), np.array(od, float)
    r0, rngp = spearman(x, y), np.random.default_rng(SEED + 13)
    perm = np.array([spearman(x, rngp.permutation(y)) for _ in range(REPS)])
    out["od_x20"]["perm_p"] = float((np.sum(np.abs(perm) >= abs(r0)) + 1) / (REPS + 1))   # 순열검정(양쪽)
    inb = [r for r in rows if r["type"] != "20대 순유입이 작은 도시"]
    assert all(r["x20"] >= 10 for r in inb) and all(r["x20"] < 10 for r in rows if r not in inb)
    out["od_x20_within_big20"] = {"n": len(inb), "rho": spearman([r["x20"] for r in inb], [r["od"] for r in inb]),
                                  "ci": boot([r["x20"] for r in inb], [r["od"] for r in inb], SEED + 31)}
    out["big20_vs_small20"]["judge_small"] = [int(sum(r["judge"] == j for r in rows if r not in inb)) for j in ("젊어짐", "유지", "늙어짐")]
    out["younger"] = {"n": int(sum(r["judge"] == "젊어짐" for r in rows)), "in_big20": int(sum(r["judge"] == "젊어짐" for r in inb))}
    # 한 나라씩 빼고 다시 잰 순위상관(3곳 이상인 나라)
    out["od_x20_leave_country_out"] = {c: spearman([r["x20"] for r in rows if r["country"] != c], [r["od"] for r in rows if r["country"] != c])
                                       for c, g in by.items() if len(g) >= 3}
    # 노년부양비의 분모(15~64세)에 20대가 들어 있다. 15~64세 증가율(w)을 순위로 통제한 뒤의 상관(순위 잔차끼리의 상관)
    rk = lambda v: np.argsort(np.argsort(v)).astype(float)
    res = lambda a, b: a - np.polyval(np.polyfit(b, a, 1), b)
    rx, ry, rw = rk(x), rk(y), rk([r["w"] for r in rows])
    out["od_x20_partial_w"] = {"rho": float(np.corrcoef(res(rx, rw), res(ry, rw))[0, 1])}
    out["top_in_link"] = [f'{r["city"]} {r["type"]} {r["od"]:+.2f} x20 {r["x20"]:+.0f} y30 {r["y30"]:+.0f}' for r in rows if r["top"]]
    (SITE / "data" / f"q12_link{SUF}.js").write_text("window.Q12=" + json.dumps({"rows": rows, "sum": out}, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (HERE / f"q12_link{SUF}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
