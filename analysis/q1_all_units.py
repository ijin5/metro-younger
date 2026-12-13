"""질문 1 보조: 가장 큰 도시를 뺀 나머지 시·군 방식 단위 전체의 노년부양비 격차 10년 변화(2026-12-13).

q1_largest_sigun.py는 다른 단위 가운데 100만 명 이상인 곳만 셌다. 여기서는 100만 명이 안 되는 단위까지 모두 넣어
나라마다 '다른 시·군은 얼마나 늙어 갔는가'를 한 값으로 요약한다. 단위, 기간, 나라 값, 계산식은 q1_largest_sigun.py와 같다.

요약은 단위 하나를 한 표로 센 중앙값이다. 인구를 더해 계산하면 나머지 전체가 나라 인구의 대부분이라 나라 값과 거의 같아져
(0 근처) 쓸 수 없다. 작은 마을의 극단값에 끌리지 않게 평균 대신 중앙값을 쓴다. 단위 크기가 나라마다 달라
이 값의 크기는 나라끼리 견주지 않고, 같은 나라의 가장 큰 도시와만 견준다.

10분 발표용 판에서만 쓴다. Q1_VARIANT=talk10 으로 실행한다(인도 제외, 도시 이름만).

입력(읽기만): q1_largest_sigun.py와 같은 팀 공유 폴더의 표
출력: ../site_src/data/rq1_allunits.js (window.RQ1ALL), q1_all_units.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q1_largest_sigun as Q  # noqa: E402  (CITY, T, AGES, W_COLS, E_COLS, age17, kwe, oadr, measure)


def main():
    assert Q.VARIANT == "talk10", "Q1_VARIANT=talk10 으로 실행한다"
    rows = {}
    for key, country, name, ids in Q.CITY:
        a0, a1, y0, y1, _kind, comparable = Q.frames(key)
        assert a0.index.is_unique and a1.index.is_unique, key
        n0, n1 = Q.kwe(a0), Q.kwe(a1)          # 나라 값 = 표에 있는 단위의 합(q1_largest_sigun.py와 같다)
        N0, N1 = Q.oadr(n0), Q.oadr(n1)
        # 두 해 모두 값이 있는 다른 단위. 미국 코네티컷(주 전체가 한 단위)은 q1_largest_sigun.py처럼 뺀다
        common = [u for u in a0.index.intersection(a1.index) if u not in ids and not str(u).endswith("WHOLE_STATE")]
        w0, e0 = a0.loc[common, Q.W_COLS].sum(axis=1), a0.loc[common, Q.E_COLS].sum(axis=1)
        w1, e1 = a1.loc[common, Q.W_COLS].sum(axis=1), a1.loc[common, Q.E_COLS].sum(axis=1)
        ok = (w0 > 0) & (w1 > 0)
        od = ((100 * e1 / w1 - N1) - (100 * e0 / w0 - N0))[ok]
        pop1 = a1.loc[od.index, Q.AGES].sum(axis=1)
        city = Q.measure(Q.kwe(a0.loc[ids]), Q.kwe(a1.loc[ids]), n0, n1)["od"]
        rows[country] = {
            "key": key, "name": name, "comparable": comparable, "period": f"{y0}→{y1}",
            "n": int(len(od)), "n_dropped": int((~ok).sum()), "median_pop": float(pop1.median()),
            "med": float(od.median()), "q25": float(od.quantile(0.25)), "q75": float(od.quantile(0.75)),
            "min": float(od.min()), "max": float(od.max()),
            "younger": int((od <= -1).sum()), "older": int((od >= 1).sum()),
            "city_od": float(city), "city_below_med": bool(city < od.median()),
            "city_rank": int((od < city).sum()) + 1,   # 더 많이 젊어진 순서로 가장 큰 도시가 몇 번째인가(다른 단위 n곳과 견줌)
        }
    comp = [r for r in rows.values() if r["comparable"]]
    out = {
        "meta": {"unit": "시·군 방식(가장 작은 기초 단위, 공식 대도시는 하나)", "stat": "단위 하나를 한 표로 센 중앙값(인구 가중 아님)",
                 "rule": "가장 큰 도시를 뺀, 두 해 모두 값이 있는 단위 전체"},
        "sum": {"all": {"n": len(rows), "city_below_med": int(sum(r["city_below_med"] for r in rows.values())),
                        "units": int(sum(r["n"] for r in rows.values()))},
                "comparable": {"n": len(comp), "city_below_med": int(sum(r["city_below_med"] for r in comp)),
                               "units": int(sum(r["n"] for r in comp))}},
        "rows": rows,
    }
    (Q.SITE / "data" / "rq1_allunits.js").write_text(
        "window.RQ1ALL=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    (HERE / "q1_all_units.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out["sum"], ensure_ascii=False))
    for c, r in sorted(rows.items(), key=lambda kv: kv[1]["city_od"]):
        print(f'{c:8s} {"●" if r["comparable"] else " "} n {r["n"]:5d}  도시 {r["city_od"]:+5.1f}  중앙값 {r["med"]:+5.1f}  '
              f'({r["q25"]:+.1f} ~ {r["q75"]:+.1f})  젊어짐 {r["younger"]} · 늙어짐 {r["older"]}')


if __name__ == "__main__":
    main()
