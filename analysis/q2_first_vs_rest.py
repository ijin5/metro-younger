"""질문 2 표본 73곳을 나라별 가장 큰 도시(제1도시)와 나머지 대도시로 나눠 견준다.

입력
  ../site_src/data/rq2_types.js   발표 페이지의 질문 2 자료(window.RQ2T, 73곳: 유형, 도심 20대 · 30대 세대 순유입률)
  ../site_src/data/rq1_largest.js 질문 1에서 고른 나라별 가장 큰 도시권 22곳(window.RQ1L)

제1도시 규칙은 q2_largest.py와 같다.
  질문 1에서 고른 나라별 가장 큰 OECD 도시권과 같은 도시(질문 2 표본 안에 있을 때).
  질문 1에 없는 태국 · 필리핀은 방콕 · 마닐라. 독일 · 스페인은 베를린 · 마드리드가 질문 2 표본에 없어 제1도시가 없다.

출력
  ../site_src/data/rq2_first.js  (window.RQ2F)
  q2_first_vs_rest.json
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site_src"
FIRST = {"한국": "서울", "일본": "도쿄", "영국": "런던", "미국": "뉴욕", "호주": "시드니", "프랑스": "파리",
         "오스트리아": "빈", "벨기에": "브뤼셀", "스웨덴": "스톡홀름", "덴마크": "코펜하겐", "그리스": "아테네",
         "태국": "방콕", "필리핀": "마닐라", "독일": "베를린", "스페인": "마드리드"}
# 질문 1의 도시권 이름과 질문 2의 도시 이름이 다른 곳
Q1_NAME = {"서울·인천": "서울", "도쿄·요코하마": "도쿄"}
TYPES = ["도쿄형", "서울형", "런던형", "중간", "20대 순유입이 작은 도시"]
SEED, REPS = 20261212, 10000


def load_js(path):
    s = path.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))


def group(rows):
    x = np.array([r["x20"] for r in rows])
    y = np.array([r["y30"] for r in rows])
    b = np.array([r["b30_60"] for r in rows])
    return {
        "n": len(rows),
        "types": {t: int(sum(r["type"] == t for r in rows)) for t in TYPES},
        "x20_ge10": int((np.round(x) >= 10).sum()),      # 유형 문턱은 정수 %로 반올림해 적용한다
        "y30_neg": int((y < 0).sum()),
        "b60_neg": int((b < 0).sum()),
        "x20_median": float(np.median(x)),
        "y30_median": float(np.median(y)),
        "b60_median": float(np.median(b)),
    }


def boot_median_diff(a, b, rng):
    a, b, out = np.asarray(a), np.asarray(b), []
    for _ in range(REPS):
        out.append(np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def main():
    T = load_js(SITE / "data" / "rq2_types.js")
    Q1 = load_js(SITE / "data" / "rq1_largest.js")
    rows = [dict(r, first=(FIRST.get(r["country"]) == r["city"])) for r in T["cities"]]
    first = [r for r in rows if r["first"]]
    rest = [r for r in rows if not r["first"]]
    assert len(rows) == 73 and len(first) == 13, (len(rows), len(first))

    q1_names = {Q1_NAME.get(c["name"], c["name"]) for c in Q1["cities"]}
    in_q1 = sorted(r["city"] for r in first if r["city"] in q1_names)
    q1_missing = sorted(q1_names - {r["city"] for r in first})

    rng = np.random.default_rng(SEED)
    out = {
        "first": group(first), "rest": group(rest), "all": group(rows),
        "diff_ci": {
            "x20_median": boot_median_diff([r["x20"] for r in first], [r["x20"] for r in rest], rng),
            "y30_median": boot_median_diff([r["y30"] for r in first], [r["y30"] for r in rest], rng),
            "b60_median": boot_median_diff([r["b30_60"] for r in first], [r["b30_60"] for r in rest], rng),
        },
        "first_by_type": {t: sorted(r["city"] for r in first if r["type"] == t) for t in TYPES},
        "london_type_rest": sorted(f"{r['city']}({r['country']})" for r in rest if r["type"] == "런던형"),
        "q1_overlap": {"n_q1": len(q1_names), "in_q2": in_q1, "not_in_q2": q1_missing,
                       "q2_only": sorted(r["city"] for r in first if r["city"] not in q1_names)},
        "meta": {"rule": "질문 1에서 고른 나라별 가장 큰 도시권과 같은 도시. 태국 · 필리핀은 방콕 · 마닐라. 독일 · 스페인은 제1도시가 표본에 없음",
                 "seed": SEED, "reps": REPS},
    }
    keep = ["city", "country", "type", "t0", "t1", "x20", "y30", "b30_60", "first"]
    page = dict(out, cities=[{k: r[k] for k in keep} for r in rows])
    (SITE / "data" / "rq2_first.js").write_text(
        "window.RQ2F=" + json.dumps(page, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (HERE / "q2_first_vs_rest.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
