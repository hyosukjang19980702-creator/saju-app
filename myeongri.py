"""전통 명리학 분석 모듈.

현업 명리가들이 공통으로 쓰는 기법을 규칙으로 구현합니다.
(자평진전·적천수·궁통보감 등 고전 명리서의 표준 이론 기준)

- 지장간(支藏干) 비율을 반영한 오행 세력 계산, 월지(득령) 가중
- 신강·신약 판단 → 억부용신(抑扶用神)
- 조후용신(調候用神): 한겨울생은 화(火), 한여름생은 수(水)
- 합·충·형·해(合沖刑害): 원국 지지와 오늘 일진의 관계
- 12운성(十二運星): 오늘 지지에서 일간의 기운
- 신살(神煞): 천을귀인, 문창귀인, 역마, 도화, 화개, 공망
- 대운(大運)·세운(歲運)·월운(月運)·일진(日辰)을 겹쳐 보는 운의 층위
"""
from __future__ import annotations

from datetime import date

from lunar_python import Solar

import saju_engine as se

STEM_ZH, BR_ZH, EL = se.STEM_ZH, se.BR_ZH, se.ELEMENTS

# 지장간: 지지 속에 숨은 천간과 비율(여기·중기·정기, 30일 기준 일수)
HIDDEN = {
    0: [(8, 10), (9, 20)],             # 子: 壬 癸
    1: [(9, 9), (7, 3), (5, 18)],      # 丑: 癸 辛 己
    2: [(4, 7), (2, 7), (0, 16)],      # 寅: 戊 丙 甲
    3: [(0, 10), (1, 20)],             # 卯: 甲 乙
    4: [(1, 9), (9, 3), (4, 18)],      # 辰: 乙 癸 戊
    5: [(4, 7), (6, 7), (2, 16)],      # 巳: 戊 庚 丙
    6: [(2, 10), (5, 9), (3, 11)],     # 午: 丙 己 丁
    7: [(3, 9), (1, 3), (5, 18)],      # 未: 丁 乙 己
    8: [(4, 7), (8, 7), (6, 16)],      # 申: 戊 壬 庚
    9: [(6, 10), (7, 20)],             # 酉: 庚 辛
    10: [(7, 9), (3, 3), (4, 18)],     # 戌: 辛 丁 戊
    11: [(4, 7), (0, 7), (8, 16)],     # 亥: 戊 甲 壬
}

LIUHE = {frozenset(p) for p in [(0, 1), (2, 11), (3, 10), (4, 9), (5, 8), (6, 7)]}       # 육합
CHONG = {frozenset((b, (b + 6) % 12)) for b in range(12)}                                 # 충
HAI = {frozenset(p) for p in [(0, 7), (1, 6), (2, 5), (3, 4), (8, 11), (9, 10)]}          # 해
XING = {frozenset(p) for p in [(2, 5), (5, 8), (2, 8), (1, 10), (10, 7), (1, 7), (0, 3)]}  # 형
SANHE = [((8, 0, 4), "수"), ((2, 6, 10), "화"), ((5, 9, 1), "금"), ((11, 3, 7), "목")]    # 삼합
STEM_HE = {frozenset(p) for p in [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]}                # 천간합
STEM_CHONG = {frozenset(p) for p in [(0, 6), (1, 7), (2, 8), (3, 9)]}                     # 천간충

STAGES = ["장생", "목욕", "관대", "건록", "제왕", "쇠", "병", "사", "묘", "절", "태", "양"]
CHANGSHENG = {0: 11, 2: 2, 4: 2, 6: 5, 8: 8, 1: 6, 3: 9, 5: 9, 7: 0, 9: 3}  # 일간별 장생 지지

TIANYI = {0: (1, 7), 4: (1, 7), 6: (1, 7), 1: (0, 8), 5: (0, 8), 2: (11, 9), 3: (11, 9), 7: (2, 6), 8: (5, 3), 9: (5, 3)}
WENCHANG = {0: 5, 1: 6, 2: 8, 3: 9, 4: 8, 5: 9, 6: 11, 7: 0, 8: 2, 9: 3}
_GROUP3 = {8: 0, 0: 0, 4: 0, 2: 1, 6: 1, 10: 1, 5: 2, 9: 2, 1: 2, 11: 3, 3: 3, 7: 3}
YIMA = [2, 8, 11, 5]      # 申子辰→寅, 寅午戌→申, 巳酉丑→亥, 亥卯未→巳
TAOHUA = [9, 3, 6, 0]     # →酉, 卯, 午, 子
HUAGAI = [4, 10, 1, 7]    # →辰, 戌, 丑, 未

EL_COLOR = {"목": "초록·청록", "화": "붉은·주황", "토": "노랑·베이지", "금": "흰색·은색", "수": "남색·검정"}
EL_DIR = {"목": "동쪽", "화": "남쪽", "토": "가운데", "금": "서쪽", "수": "북쪽"}
EL_HOURS = {"목": "출근 직후 이른 오전(묘·진시 무렵)", "화": "오전 9시~오후 1시(사·오시)", "토": "오전 7~9시나 오후 1~3시(진·미시)",
            "금": "오후 3시~7시(신·유시)", "수": "퇴근 무렵 이후 저녁(술·해시)"}
EL_ITEM = {"목": "나무 소품이나 화분", "화": "붉은 계열 손수건이나 넥타이", "토": "도자기 컵이나 황토색 소지품",
           "금": "은색 시계나 금속 액세서리", "수": "검은 펜이나 물 한 병"}


def stage(dm: int, br: int) -> str:
    """12운성: 일간(dm)이 지지(br)에서 갖는 기운의 단계."""
    start = CHANGSHENG[dm]
    off = (br - start) % 12 if dm % 2 == 0 else (start - br) % 12
    return STAGES[off]


def _el_of_stem(s: int) -> int:
    return se.STEM_EL[s]


def analyze(chart: dict) -> dict:
    """원국 분석: 오행 세력, 신강약 점수, 용신·희신·기신."""
    ps = [p for p in chart["pillars"] if p]
    day = chart["pillars"][1]
    dm = day["stem"]
    dm_el = _el_of_stem(dm)
    power = [0.0] * 5
    for p in ps:
        if p["label"] != "일주":
            power[_el_of_stem(p["stem"])] += 1.0
        w = 2.0 if p["label"] == "월주" else 1.2 if p["label"] == "일주" else 1.0  # 월지 득령·일지 득지 가중
        for s, days in HIDDEN[p["br"]]:
            power[_el_of_stem(s)] += w * days / 30
    power[dm_el] += 1.0  # 일간 자신

    res_el = (dm_el - 1) % 5     # 인성(나를 생함)
    out_el = (dm_el + 1) % 5     # 식상
    wealth_el = (dm_el + 2) % 5  # 재성
    off_el = (dm_el + 3) % 5     # 관성
    support = power[dm_el] + power[res_el]
    total = sum(power)
    ratio = support / total
    level = ("극신강" if ratio >= .68 else "신강" if ratio >= .54 else "중화" if ratio > .44
             else "신약" if ratio > .3 else "극신약")

    if ratio > .5:  # 기운이 넘치면 덜어 줌(억)
        if power[dm_el] >= power[res_el]:
            yong = off_el if power[off_el] < power[out_el] + 1 else out_el
        else:
            yong = wealth_el  # 인성 과다는 재성으로 제어
        hee = out_el if yong != out_el else wealth_el
        gi = [dm_el, res_el]
    else:           # 기운이 약하면 도와줌(부)
        drain = max((out_el, wealth_el, off_el), key=lambda e: power[e])
        yong = dm_el if drain == wealth_el else res_el
        hee = dm_el if yong == res_el else res_el
        gi = [drain]

    month_br = chart["pillars"][2]["br"]
    johu = None
    if month_br in (11, 0, 1) and power[1] < 1.5:   # 해·자·축월(겨울) 출생, 화 부족 → 조후 화
        johu = 1
    elif month_br in (5, 6, 7) and power[4] < 1.5:  # 사·오·미월(여름) 출생, 수 부족 → 조후 수
        johu = 4
    good = {yong, hee} | ({johu} if johu is not None else set())
    gi = [e for e in gi if e not in good]

    return {
        "dm": dm, "dm_el": dm_el, "power": [round(x, 2) for x in power], "ratio": round(ratio, 2), "level": level,
        "yong": EL[yong], "hee": EL[hee], "johu": EL[johu] if johu is not None else None,
        "good": [EL[e] for e in good], "gi": [EL[e] for e in gi],
        "natal_br": [p["br"] for p in ps], "day_br": day["br"], "year_br": chart["pillars"][3]["br"],
        "kong": _kongwang(day["stem"], day["br"]),
    }


def _kongwang(s: int, b: int) -> tuple:
    k = next(i for i in range(60) if i % 10 == s and i % 12 == b)
    start = k - s
    return ((start + 10) % 12, (start + 11) % 12)


def _gz(gz: str) -> tuple[int, int]:
    return STEM_ZH.index(gz[0]), BR_ZH.index(gz[1])


def relations(br: int, natal: dict) -> list[tuple[str, str]]:
    """오늘 지지(br)와 원국 지지들의 합·충·형·해."""
    out = []
    names = {0: "시지", 1: "일지", 2: "월지", 3: "연지"}
    for i, p in enumerate(natal["pillars"]):
        if not p:
            continue
        pair = frozenset((br, p["br"]))
        where = names[i]
        if br == p["br"]:
            continue
        if pair in CHONG:
            out.append(("충", where))
        elif pair in LIUHE:
            out.append(("합", where))
        elif pair in XING:
            out.append(("형", where))
        elif pair in HAI:
            out.append(("해", where))
    for trio, el in SANHE:
        if br in trio and sum(1 for p in natal["pillars"] if p and p["br"] in trio and p["br"] != br) >= 1:
            out.append(("삼합", el))
            break
    return out


def daily(chart: dict, d: date, birth: dict | None = None) -> dict:
    """특정 날짜의 일진을 원국·용신·대운·세운·월운과 겹쳐 본 결과와 점수(0~100)."""
    a = analyze(chart)
    dm = a["dm"]
    lunar = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    ds, db_ = _gz(lunar.getDayInGanZhi())
    ms, mb = _gz(lunar.getMonthInGanZhiExact())
    ys, yb = _gz(lunar.getYearInGanZhiExact())

    def el_score(e_idx: int, w: float) -> float:
        e = EL[e_idx]
        return w if e in a["good"] else -w if e in a["gi"] else 0.0

    score = 55.0
    factors = []
    score += el_score(_el_of_stem(ds), 12)
    score += el_score(se.BR_EL[db_], 9)
    score += el_score(_el_of_stem(ms), 4) + el_score(se.BR_EL[mb], 3)  # 월운
    score += el_score(_el_of_stem(ys), 2)                               # 세운

    dw = None
    if birth:  # 대운
        try:
            dw = current_daewoon(birth, d)
            if dw:
                s, b = _gz(dw["gz"])
                score += el_score(_el_of_stem(s), 3) + el_score(se.BR_EL[b], 3)
        except Exception:
            dw = None

    rels = relations(db_, chart)
    for kind, where in rels:
        if kind == "충":
            score -= 9 if where == "일지" else 5
        elif kind == "형":
            score -= 5
        elif kind == "해":
            score -= 3
        elif kind == "합":
            score += 6 if where == "일지" else 3
        elif kind == "삼합":
            score += 4 if where in a["good"] else -2
    if frozenset((ds, dm)) in STEM_HE:
        factors.append("천간합")
        score += 3
    if frozenset((ds, dm)) in STEM_CHONG:
        factors.append("천간충")
        score -= 5

    st12 = stage(dm, db_)
    score += {"건록": 6, "제왕": 5, "관대": 5, "장생": 4, "양": 2, "목욕": -1, "쇠": -1,
              "병": -3, "사": -4, "묘": -3, "절": -5, "태": 0}[st12]

    sal = []
    if db_ in TIANYI[dm]:
        sal.append("천을귀인"); score += 9
    if db_ == WENCHANG[dm]:
        sal.append("문창귀인"); score += 4
    for base in {a["year_br"], a["day_br"]}:
        g = _GROUP3[base]
        if db_ == YIMA[g] and "역마" not in sal:
            sal.append("역마")
        if db_ == TAOHUA[g] and "도화" not in sal:
            sal.append("도화")
        if db_ == HUAGAI[g] and "화개" not in sal:
            sal.append("화개")
    if db_ in a["kong"]:
        sal.append("공망"); score -= 6

    score = max(8, min(96, round(score)))
    tg = se.ten_god(dm, ds)
    return {
        "date": d.isoformat(), "gz_ko": se.STEM_KO[ds] + se.BR_KO[db_], "gz_zh": STEM_ZH[ds] + BR_ZH[db_],
        "stem_tg": tg, "group": se.GROUP_OF[tg], "br_tg": se.ten_god(dm, se.BR_MAIN[db_]),
        "stem_el": EL[_el_of_stem(ds)], "br_el": EL[se.BR_EL[db_]],
        "month_gz": se.STEM_KO[ms] + se.BR_KO[mb], "year_gz": se.STEM_KO[ys] + se.BR_KO[yb],
        "stage": st12, "relations": rels, "stem_rel": factors, "sal": sal, "score": score,
        "analysis": a, "daewoon": dw,
    }


def current_daewoon(birth: dict, d: date):
    """birth: {y,m,d,hh,mm,gender} (양력, 시간 미상이면 hh=12) → 현재 대운."""
    sol = Solar.fromYmdHms(birth["y"], birth["m"], birth["d"], birth.get("hh", 12), birth.get("mm", 0), 0)
    yun = sol.getLunar().getEightChar().getYun(1 if birth.get("gender") == "남성" else 0)
    cur = None
    for dy in yun.getDaYun():
        if dy.getGanZhi() and dy.getStartYear() <= d.year:
            cur = {"gz": dy.getGanZhi(), "start": dy.getStartYear(),
                   "gz_ko": se.STEM_KO[STEM_ZH.index(dy.getGanZhi()[0])] + se.BR_KO[BR_ZH.index(dy.getGanZhi()[1])]}
    return cur


def grade(score: int) -> tuple[str, str]:
    if score >= 80:
        return "대길(大吉)", "★★★★★"
    if score >= 66:
        return "길(吉)", "★★★★☆"
    if score >= 50:
        return "평(平)", "★★★☆☆"
    if score >= 36:
        return "소흉(小凶)", "★★☆☆☆"
    return "근신(謹愼)", "★☆☆☆☆"
