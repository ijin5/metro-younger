"""질문 2를 나라별 제1도시만으로 다시 보면 어떻게 되나.

입력(SCGC 공유 폴더 4_Working outputs/intl_subnational_age_20261128/tables 에서 읽기만 함)
  radius_city_types.csv  도시별 유형, 도심 20대 · 띠별 30대 세대 순유입률(%), 0~15km 인구(만 명)
  band_age_city.csv      도시별 띠 평균연령 − 나라(d_age), 처음 해와 10년 변화
제1도시: 질문 1에서 고른 나라별 가장 큰 OECD 도시권과 같은 도시(질문 2 표본 73곳 안에 있을 때).
  질문 1에 없는 태국 · 필리핀은 방콕 · 마닐라. 베를린 · 마드리드는 질문 2 표본에 없어 빠진다.
출력: q2_largest.json
"""
import csv
import json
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

TAB = _team_root() / "4_Working outputs" / "intl_subnational_age_20261128" / "tables"
FIRST = {"한국": "서울", "일본": "도쿄", "영국": "런던", "미국": "뉴욕", "호주": "시드니", "프랑스": "파리",
         "오스트리아": "빈", "벨기에": "브뤼셀", "스웨덴": "스톡홀름", "덴마크": "코펜하겐", "그리스": "아테네",
         "태국": "방콕", "필리핀": "마닐라", "독일": "베를린", "스페인": "마드리드"}
SEED, REPS = 20261205, 10000


def read(name):
    with (TAB / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def corr(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def boot_corr(x, y, seed):
    rng, x, y, out = np.random.default_rng(seed), np.asarray(x), np.asarray(y), []
    for _ in range(REPS):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0:
            out.append(corr(x[i], y[i]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def ols(X, y):
    X = np.column_stack([np.ones(len(y)), *X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b


def main():
    types = {(r["country"], r["city"]): r for r in read("radius_city_types.csv")}
    ages = {(r["country"], r["city"]): r for r in read("band_age_city.csv")}
    rows = []
    for k, r in types.items():
        if r["type"] == "기간이나 자료 기준이 다른 도시":
            continue
        a = ages[k]
        rows.append({"country": k[0], "city": k[1], "type": r["type"], "t": f"{r['t0']}→{r['t1']}",
                     "x20": float(r["20대 0~15km"]), "y30": float(r["30대 0~15km"]),
                     "b30_60": float(r["30대 60km 이내"]),
                     "g0": float(a["d_age_처음 0~15km"]), "dg": float(a["chg_d_age 0~15km"]),
                     "first": FIRST.get(k[0]) == k[1]})
    assert len(rows) == 73, len(rows)
    F = [r for r in rows if r["first"]]
    missing = [f"{c} {n}" for c, n in FIRST.items() if not any(r["country"] == c and r["city"] == n for r in rows)]

    def stats(G, seed):
        x20, y30, g0, dg = (np.array([r[k] for r in G]) for k in ("x20", "y30", "g0", "dg"))
        b = ols([x20 / 10, y30 / 10, g0], dg)  # 발표와 같은 단위(순유입률 10%p)
        types_ = {}
        for r in G:
            types_[r["type"]] = types_.get(r["type"], 0) + 1
        by = {}
        for t in ("도쿄형", "서울형", "런던형"):
            gg = [r for r in G if r["type"] == t]
            if gg:
                by[t] = {"n": len(gg), "g0_mean": float(np.mean([r["g0"] for r in gg])), "dg_mean": float(np.mean([r["dg"] for r in gg]))}
        return {"n": len(G), "types": types_, "r_x20_y30": corr(x20, y30), "r_ci": boot_corr(x20, y30, seed),
                "r_y30_dg": corr(y30, dg), "r_y30_dg_ci": boot_corr(y30, dg, seed + 1),
                "beta_m30_with_g0": float(b[2]), "by_type": by,
                "dg_younger": int((dg < 0).sum()), "dg_median": float(np.median(dg))}

    out = {"all73": stats(rows, SEED), "first": stats(F, SEED), "missing_first": missing,
           "first_rows": sorted([{k: r[k] for k in ("country", "city", "type", "t", "x20", "y30", "b30_60", "g0", "dg")} for r in F],
                                key=lambda r: r["y30"])}
    (HERE / "q2_largest.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("all73", "first", "missing_first")}, ensure_ascii=False, indent=1))
    for r in out["first_rows"]:
        print(f"{r['country']:5s} {r['city']:6s} {r['type']:14s} {r['t']} x20={r['x20']:+6.1f} y30={r['y30']:+6.1f} 60km30={r['b30_60']:+5.1f} g0={r['g0']:+.2f} dg={r['dg']:+.2f}")


if __name__ == "__main__":
    main()
