"""질문 1 확인용: 발표의 17개국에 없는 OECD 회원국을 더해도 '가장 큰 도시' 판정이 같은 방향인지 본다.

발표 화면과 그 자료는 바꾸지 않는다. 결과는 q1_oecd_check.csv, q1_oecd_check.json에만 쓴다.

자료   팀 폴더 2_Data/raw/intl_subnational/OECD/oecd_regional_age_<해>.csv (OECD 지역 통계, 5세 연령별 인구, TL2 · TL3)
       그리스는 2012년 값이 없고 노르웨이는 2022년 TL2 · TL3 구성이 2012년과 달라,
       이 둘은 팀 결과표 tables/age17_GRC_OECDTL3.csv.gz, age17_NOR_OECDTL3.csv.gz 의 2014→2024를 쓴다.
       덴마크 · 스웨덴은 시(코뮌) 자료 tables/age17_DNK_KOM, age17_SWE_KOM 으로도 따로 잰다.
단위   도시 = 가장 큰 도시가 들어 있는 TL3 단위 하나. 시 경계와 같은 곳도 있고(빈, 프라하, 부다페스트, 브뤼셀) 주 · 도 크기인 곳도 있다.
나라   TL2 단위의 합. TL2가 두 해에 같은 구성이 아니면 TL3의 합.
기간   2012→2022 (그리스 · 노르웨이 2014→2024)
지표   q1_largest_sigun.py의 measure()와 같다(노년부양비 격차의 10년 변화, ±1%p).
뺀 나라 룩셈부르크(나라 전체가 한 단위), 코스타리카(5세 연령 값이 비어 있음),
        네덜란드 · 포르투갈(암스테르담 · 리스본 단위가 2012년 자료에 없음. 단위 코드가 바뀌었다)
"""
import csv
import json
from pathlib import Path

import pandas as pd

import q1_largest_sigun as Q

HERE = Path(__file__).resolve().parent
RAW = Q._team_root() / "2_Data" / "raw" / "intl_subnational" / "OECD"
AGES = Q.AGES
Y0, Y1 = 2012, 2022

# ISO3, 나라, 도시, TL3 단위, 단위 설명
ADD = [
    ("AUT", "오스트리아", "빈", ["AT130"], "시(주)"),
    ("BEL", "벨기에", "브뤼셀", ["BE100"], "수도 지역"),
    ("CHL", "칠레", "산티아고", ["CL131"], "도(프로빈시아)"),
    ("COL", "콜롬비아", "보고타", ["CO1101"], "수도 특별구"),
    ("CZE", "체코", "프라하", ["CZ010"], "시"),
    ("DNK", "덴마크", "코펜하겐", ["DK011"], "시 권역(Byen København)"),
    ("EST", "에스토니아", "탈린", ["EE001"], "북부 권역(하르유)"),
    ("FIN", "핀란드", "헬싱키", ["FI1B1"], "헬싱키-우시마 지역"),
    ("HUN", "헝가리", "부다페스트", ["HU110"], "시"),
    ("ISL", "아이슬란드", "레이캬비크", ["IS011"], "수도권"),
    ("IRL", "아일랜드", "더블린", ["IE061"], "더블린 지역"),
    ("ISR", "이스라엘", "예루살렘", ["IL010"], "구(district)"),
    ("LVA", "라트비아", "리가", ["LV00A"], "리가 권역"),
    ("LTU", "리투아니아", "빌뉴스", ["LT011"], "주(apskritis)"),
    ("NZL", "뉴질랜드", "오클랜드", ["NZ012"], "지역(region)"),
    ("SVK", "슬로바키아", "브라티슬라바", ["SK010"], "주(kraj)"),
    ("SVN", "슬로베니아", "류블랴나", ["SI041"], "중부 권역"),
    ("SWE", "스웨덴", "스톡홀름", ["SE110"], "주(län)"),
    ("CHE", "스위스", "취리히", ["CH040"], "주(칸톤)"),
]
ALT = [("ISR", "이스라엘", "텔아비브", ["IL050"], "구(district)")]


def raw(year):
    df = pd.read_csv(RAW / f"oecd_regional_age_{year}.csv", low_memory=False)
    return df[df.AGE.isin(AGES)]


def pivot(df, iso, level):
    x = df[(df.COUNTRY == iso) & (df.TERRITORIAL_LEVEL == level)]
    return x.pivot_table(index="REF_AREA", columns="AGE", values="OBS_VALUE", aggfunc="first").reindex(columns=AGES)


def nation(r0, r1, iso):
    """나라 값: 두 해에 구성이 같고 빈 값이 없는 수준(TL2 먼저)의 합."""
    for level in ("TL2", "TL3"):
        a, b = pivot(r0, iso, level), pivot(r1, iso, level)
        a, b = a.dropna(how="all"), b.dropna(how="all")
        if len(a) and set(a.index) == set(b.index) and a.notna().all().all() and b.notna().all().all():
            return Q.kwe(a), Q.kwe(b), level, len(a)
    raise ValueError(iso)


def row(iso, country, name, ids, kind, c0, c1, n0, n1, period, src):
    m = Q.measure(c0, c1, n0, n1)
    return {"iso": iso, "country": country, "name": name, "unit_id": "+".join(ids), "unit_kind": kind, "period": period, "src": src,
            "o0": m["o0"], "o1": m["o1"], "od": m["od"], "judge": m["judge"], "w": m["w"], "e": m["e"], "share": m["share"], "pop_y1": m["pop_y1"]}


def counts(rs):
    j = [sum(r["judge"] == k for r in rs) for k in ("젊어짐", "유지", "늙어짐")]
    return {"n": len(rs), "younger_end": sum(r["o1"] < 0 for r in rs), "judge_1": j,
            "w_pos_among_younger": sum(r["judge"] == "젊어짐" and r["w"] > 0 for r in rs)}


def main():
    r0, r1 = raw(Y0), raw(Y1)
    new, alt = [], []
    for lst, out in ((ADD, new), (ALT, alt)):
        for iso, country, name, ids, kind in lst:
            a, b = pivot(r0, iso, "TL3"), pivot(r1, iso, "TL3")
            assert set(ids) <= set(a.index) and set(ids) <= set(b.index), (iso, ids)
            assert a.loc[ids].notna().all().all() and b.loc[ids].notna().all().all(), iso
            n0, n1, level, n = nation(r0, r1, iso)
            out.append(dict(row(iso, country, name, ids, kind, Q.kwe(a.loc[ids]), Q.kwe(b.loc[ids]), n0, n1, f"{Y0}→{Y1}", "OECD TL3"),
                            nat_level=level, nat_units=n, nat_pop_y1=sum(n1.values())))

    # 그리스: 2012년 값이 없어 2014→2024. 아테네 = 중앙 아테네 구역(EL303)
    G = pd.read_csv(Q.T / "age17_GRC_OECDTL3.csv.gz", dtype={"unit_id": str})
    g0, g1 = G[G.year == 2014].set_index("unit_id"), G[G.year == 2024].set_index("unit_id")
    assert set(g0.index) == set(g1.index)
    new.append(dict(row("GRC", "그리스", "아테네", ["EL303"], "중앙 아테네 구역", Q.kwe(g0.loc[["EL303"]]), Q.kwe(g1.loc[["EL303"]]),
                        Q.kwe(g0), Q.kwe(g1), "2014→2024", "OECD TL3"), nat_level="TL3", nat_units=len(g1), nat_pop_y1=float(g1[AGES].to_numpy().sum())))
    # 노르웨이: 2022년 원자료의 단위 구성이 달라 팀 결과표의 2014→2024
    N = pd.read_csv(Q.T / "age17_NOR_OECDTL3.csv.gz", dtype={"unit_id": str})
    m0, m1 = N[N.year == 2014].set_index("unit_id"), N[N.year == 2024].set_index("unit_id")
    assert set(m0.index) == set(m1.index) and m0[AGES].notna().all().all() and m1[AGES].notna().all().all()
    new.append(dict(row("NOR", "노르웨이", "오슬로", ["NO081"], "시(주)", Q.kwe(m0.loc[["NO081"]]), Q.kwe(m1.loc[["NO081"]]),
                        Q.kwe(m0), Q.kwe(m1), "2014→2024", "OECD TL3"), nat_level="TL3", nat_units=len(m1), nat_pop_y1=float(m1[AGES].to_numpy().sum())))
    ath = ["EL301", "EL302", "EL303", "EL304"]
    alt.append(dict(row("GRC", "그리스", "아테네(네 구역)", ath, "옛 아테네 현", Q.kwe(g0.loc[ath]), Q.kwe(g1.loc[ath]),
                        Q.kwe(g0), Q.kwe(g1), "2014→2024", "OECD TL3"), nat_level="TL3", nat_units=len(g1), nat_pop_y1=float(g1[AGES].to_numpy().sum())))

    # 덴마크 · 스웨덴: 시(코뮌) 자료로 따로
    for key, iso, country, name, uid in (("DNK_KOM", "DNK", "덴마크", "코펜하겐(시)", "101"), ("SWE_KOM", "SWE", "스웨덴", "스톡홀름(시)", "0180")):
        K = pd.read_csv(Q.T / f"age17_{key}.csv.gz", dtype={"unit_id": str})
        k0, k1 = K[K.year == 2012].set_index("unit_id"), K[K.year == 2022].set_index("unit_id")
        assert set(k0.index) == set(k1.index), key
        alt.append(dict(row(iso, country, name, [uid], "코뮌", Q.kwe(k0.loc[[uid]]), Q.kwe(k1.loc[[uid]]), Q.kwe(k0), Q.kwe(k1), "2012→2022", "각국 코뮌 자료"),
                        nat_level="코뮌", nat_units=len(k1), nat_pop_y1=float(k1[AGES].to_numpy().sum())))

    # 발표의 17곳(인도를 뺀 10분판, 2026-12-13 오후 기준).
    # 같은 날 저녁에 10분판에 6개국을 더해 23곳이 됐으므로, 여기서는 그 6개국을 빼고 17곳으로 되돌려 견준다.
    from q1_largest_sigun import EXTRA
    base = []
    with (HERE / "q1_largest_sigun_talk10_cities.csv").open(encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp):
            if r["key"] in EXTRA:
                continue
            base.append({"iso": r["key"][:3], "country": r["country"], "name": r["name"], "period": r["period"], "src": "발표 17곳",
                         "o0": float(r["o0"]), "o1": float(r["o1"]), "od": float(r["od"]), "judge": r["judge"], "w": float(r["w"]), "e": float(r["e"])})
    assert len(base) == 17
    OECD17 = {"KOR", "JPN", "GBR", "FRA", "DEU", "ITA", "ESP", "POL", "TUR", "MEX", "USA", "CAN", "AUS"}
    base_oecd = [r for r in base if r["iso"] in OECD17]
    assert len(base_oecd) == 13

    new.sort(key=lambda r: r["od"])
    out = {"base17": counts(base), "new": counts(new), "all": counts(base + new),
           "oecd_only": counts(base_oecd + new), "base_oecd13": counts(base_oecd),
           "judge_05": [sum(r["od"] <= -0.5 for r in base + new), sum(abs(r["od"]) < 0.5 for r in base + new), sum(r["od"] >= 0.5 for r in base + new)],
           "judge_2": [sum(r["od"] <= -2 for r in base + new), sum(abs(r["od"]) < 2 for r in base + new), sum(r["od"] >= 2 for r in base + new)],
           "rows_new": new, "rows_alt": alt}
    (HERE / "q1_oecd_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    keys = ["iso", "country", "name", "unit_id", "unit_kind", "period", "src", "o0", "o1", "od", "judge", "w", "e", "share", "pop_y1", "nat_level", "nat_units", "nat_pop_y1"]
    with (HERE / "q1_oecd_check.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=["set"] + keys)
        w.writeheader()
        for tag, rs in (("추가", new), ("다른 단위로", alt)):
            for r in rs:
                w.writerow(dict({k: r.get(k) for k in keys}, set=tag))

    for tag, rs in (("추가", new), ("다른 단위", alt)):
        print("--", tag)
        for r in rs:
            print(f"{r['country']:8s} {r['name']:12s} {r['period']} o0={r['o0']:+6.2f} o1={r['o1']:+6.2f} od={r['od']:+6.2f} {r['judge']} "
                  f"w={r['w']:+6.1f} e={r['e']:+6.1f} 도시 {r['pop_y1']/1e6:.2f}M 나라 {r['nat_pop_y1']/1e6:.2f}M({r['nat_level']} {r['nat_units']}) 몫 {r['share']:.0f}%")
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("rows")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
