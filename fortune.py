"""운세별 인물의 대화 형식 풀이 생성.

기본 풀이 문구(interpret.py)를 인물의 사극 말투로 바꾸고, 여러 개의 말풍선(대화)으로 나눕니다.
"""
from __future__ import annotations

import html
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

import characters as ch
import interpret as itp
import myeongri as mr
import saju_engine as se

SEP = "\n\n<!--msg-->\n\n"  # 저장된 풀이에서 말풍선을 나누는 구분자

DEFAULT_PRICES = {"love": 2900, "wealth": 2900, "career": 2900, "commute": 990}
DAILY = {"commute"}  # 날짜에 따라 달라지는 운세(같은 날 재열람은 무료, 다음 날은 새로 결제)

LOCKED = {
    "love": ["타고난 성향", "마음의 흐름", "올해의 인연운", "주의할 점", "실천 조언", "오행 보완 팁"],
    "wealth": ["타고난 재물 그릇", "돈이 모이는 길", "올해의 재물운", "주의할 점", "실천 조언", "오행 보완 팁"],
    "career": ["타고난 재목", "맞는 길", "올해의 관운", "주의할 점", "실천 조언", "오행 보완 팁"],
    "commute": ["타고난 기운과 용신", "대운·일진 흐름", "출근길 조언", "업무 흐름", "주의할 점", "행운의 색·방향·시간"],
}

# (…ㅂ니다 어미, …습니다 어미, …세요 어미)
STYLES = {"hao": ("오", "소", "시오"), "okay": ("옵니다", "사옵니다", "소서"), "oeda": ("외다", "소이다", "시구려")}


def today_kst() -> date:
    return datetime.now(ZoneInfo("Asia/Seoul")).date()


def order_key(chart_key: str, cat: str, today: date | None = None) -> str:
    """주문 중복 확인용 키. 일일 운세는 날짜가 바뀌면 새 상품."""
    return f"{chart_key}:{(today or today_kst()).isoformat()}" if cat in DAILY else chart_key


def sageuk(text: str, style: str) -> str:
    """합니다체 문장을 사극 말투로 바꿉니다."""
    bsuf, seub, seyo = STYLES[style]
    t = text.replace("습니다", "")

    def f(m):
        c = m.group(1)
        code = ord(c) - 0xAC00
        if 0 <= code < 11172 and code % 28 == 17:  # 받침 ㅂ 제거 + 어미
            return chr(ord(c) - 17) + bsuf
        return m.group(0)

    t = re.sub(r"([가-힣])니다", f, t)
    return t.replace("", seub).replace("세요", seyo)


def md_lite(text: str) -> str:
    """**굵게**, 줄바꿈, '- ' 목록만 지원하는 가벼운 변환(HTML)."""
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    lines = [("• " + ln[2:]) if ln.startswith("- ") else ln for ln in t.split("\n")]
    return "<br>".join(lines)


EL_COLOR = {"목": "초록·청록 계열", "화": "붉은·주황 계열", "토": "노랑·베이지 계열", "금": "흰색·은색 계열", "수": "남색·검정 계열"}
EL_DIR = {"목": "동쪽", "화": "남쪽", "토": "가까운 중앙", "금": "서쪽", "수": "북쪽"}

COMMUTE = {
    "비겁": ("주변과 힘을 겨루기 쉬운 날",
           "오늘은 나와 같은 기운이 밀려와 자신감이 오르지만 고집도 함께 세지는 날입니다.",
           "대중교통에서 서두르다 부딪히거나 작은 말다툼이 생기기 쉬우니 여유 있게 나서세요.",
           "동료와 의견이 갈릴 수 있으니 주장하기 전에 한 번 더 들어 주면 일이 매끄럽습니다.",
           "지출 충동과 경쟁심을 조심하세요."),
    "식상": ("말과 아이디어가 빛나는 날",
           "표현력과 센스가 올라가는 날입니다.",
           "이동 중에 떠오르는 생각을 메모해 두세요. 좋은 아이디어가 나올 수 있습니다.",
           "회의·발표·기획처럼 말하고 보여 주는 일에 유리합니다.",
           "말이 앞서 실수하기 쉬우니 메신저와 메일은 보내기 전에 한 번 더 읽으세요."),
    "재성": ("성과와 실속이 따르는 날",
           "눈에 보이는 결과와 실리를 챙기기 좋은 날입니다.",
           "평소보다 조금 일찍 나서면 좋은 기회와 연락이 먼저 닿습니다.",
           "계약·정산·영업처럼 숫자와 결과가 걸린 일에 힘이 실립니다.",
           "충동구매와 욕심을 부리면 새기 쉽습니다."),
    "관성": ("책임과 평가가 따르는 날",
           "규칙과 책임이 무겁게 느껴질 수 있는 날입니다.",
           "시간 여유를 두고 익숙한 길로 가세요. 지각이나 돌발 상황을 피하는 편이 이롭습니다.",
           "상사의 시선이나 마감 압박이 있을 수 있으니 우선순위를 먼저 정리해 두면 편합니다.",
           "무리하게 떠안지 말고 점심 후 잠깐이라도 쉬어 가세요."),
    "인성": ("배움과 도움이 찾아오는 날",
           "조언과 귀인의 기운이 드는 날입니다.",
           "출근길에 책이나 강의를 들으면 평소보다 머릿속에 잘 남습니다.",
           "문서·자격·학습처럼 차분히 쌓는 일에 유리하고, 선배의 조언을 구하면 길이 열립니다.",
           "생각만 길어지고 실행이 늦어질 수 있으니 작은 것부터 먼저 끝내세요."),
}


def _who(name: str) -> str:
    return f"{name.strip()}님" if name and name.strip() else "그대"


def _fmt_head(p: dict, **kw) -> str:
    return p["head"].format(**kw)


def build_messages(chart: dict, cat: str, name: str = "", today: date | None = None) -> list[str]:
    p = ch.PERSONAS[cat]
    st_ = p["style"]
    S = lambda s: sageuk(s, st_)  # noqa: E731
    who = _who(name)
    L = p["leads"]
    dm = chart["day_master"]

    if cat == "commute":
        return _commute_messages(chart, p, S, who, today or today_kst())

    head, body, caution, advice = itp.T[cat][chart["dom_group"]]
    yl = chart["year_luck"]
    extra = ("\n\n" + S(itp._spouse_line(chart))) if cat == "love" else ""
    lack = chart["lacking"]
    tip = ("\n".join(f"- **{e}**: {itp.EL_TIP[e]}" for e in lack) if lack
           else S("오행이 고르게 분포해 특별히 부족한 기운이 없습니다."))
    nature = (f"{L['nature']}\n\n" +
              S(f"일간은 **{dm['ko']}({dm['zh']}, {dm['el']})**입니다. {itp.DAY_MASTER[dm['el']]}") + "\n" +
              S(f"사주의 힘은 **{chart['strength']}** 쪽입니다. {itp.STRENGTH[chart['strength']]}"))
    return [
        p["greet"].format(who=who) + "\n\n" + _fmt_head(p, head=head),
        nature,
        f"{L['detail']}\n\n{S(body)}{extra}",
        f"{L['year']}\n\n" + S(f"올해는 **{yl['gz_ko']}년({yl['stem_tg']} 기운)**입니다. {itp.YEAR[cat][yl['group']]}"),
        f"{L['caution']}\n\n{S(caution)}",
        f"{L['advice']}\n\n{S(advice)}",
        f"{L['tip']}\n\n{tip}",
        p["outro"],
    ]


REL_TEXT = {
    ("충", "일지"): "오늘의 기운이 그대의 일지(日支)와 부딪히니(일지충) 몸과 마음, 가까운 사람과의 관계에 작은 흔들림이 생기기 쉽습니다.",
    ("충", "월지"): "오늘의 기운이 월지(月支)와 부딪히니 일터의 일정이나 업무 환경에 변동이 생기기 쉽습니다.",
    ("충", "연지"): "오늘의 기운이 연지(年支)와 부딪히니 바깥 일·윗사람과 관련한 변수가 있을 수 있습니다.",
    ("충", "시지"): "오늘의 기운이 시지(時支)와 부딪히니 계획했던 일의 순서가 바뀌기 쉽습니다.",
    ("합", "일지"): "오늘의 기운이 일지와 합(合)을 이루니 주변과 손발이 잘 맞고 사람 사이가 부드럽습니다.",
    ("합", "월지"): "오늘의 기운이 월지와 합을 이루니 동료와 협업이 순조롭습니다.",
    ("합", "연지"): "오늘의 기운이 연지와 합을 이루니 윗사람이나 바깥 사람의 호응을 얻기 좋습니다.",
    ("합", "시지"): "오늘의 기운이 시지와 합을 이루니 오후로 갈수록 일이 풀립니다.",
}
STAGE_TEXT = {
    "장생": "새 기운이 돋는 장생(長生)의 날이라 새로 시작하는 일에 힘이 붙습니다.",
    "목욕": "목욕(沐浴)의 날이라 마음이 들뜨기 쉬우니 차분함을 지키면 좋습니다.",
    "관대": "관대(冠帶)의 날이라 자신감이 오르고 나서서 일하기 좋습니다.",
    "건록": "건록(建祿)의 날이라 제 실력이 고스란히 드러나는 날입니다.",
    "제왕": "제왕(帝旺)의 날이라 기세가 가장 높으니 큰일을 밀어붙이기 좋되 독단은 피하세요.",
    "쇠": "쇠(衰)의 날이라 무리하기보다 하던 일을 마무리하는 편이 이롭습니다.",
    "병": "병(病)의 날이라 체력이 떨어지기 쉬우니 쉬는 틈을 꼭 챙기세요.",
    "사": "사(死)의 날이라 의욕이 가라앉기 쉬우니 큰 결정은 미루는 편이 좋습니다.",
    "묘": "묘(墓)의 날이라 겉으로 드러내기보다 정리·보관·점검하는 일에 맞습니다.",
    "절": "절(絶)의 날이라 흐름이 끊기기 쉬우니 일정을 두 번 확인하세요.",
    "태": "태(胎)의 날이라 구상과 계획을 세우기 좋습니다.",
    "양": "양(養)의 날이라 배우고 준비하며 힘을 기르기 좋습니다.",
}


def _commute_messages(chart, p, S, who, d):
    L = p["leads"]
    t = mr.daily(chart, d, chart.get("birth"))
    a = t["analysis"]
    g, stars = mr.grade(t["score"])
    head, body, commute, work, caution = COMMUTE[t["group"]]
    greet = (p["greet"].format(who=who) + "\n\n" +
             f"오늘은 **{t['gz_ko']}일**, 그대의 하루는 **{g}** {stars} (**{t['score']}점**)이오. 오늘의 주제는 **{head}**이오.")

    good_txt = "·".join(a["good"])
    today_good = [e for e in (t["stem_el"], t["br_el"]) if e in a["good"]]
    today_bad = [e for e in (t["stem_el"], t["br_el"]) if e in a["gi"]]
    if today_good:
        flow = f"오늘 하늘과 땅에 드는 **{'·'.join(dict.fromkeys(today_good))}** 기운이 그대에게 필요한 기운이라 도움이 됩니다."
    elif today_bad:
        flow = f"오늘 드는 **{'·'.join(dict.fromkeys(today_bad))}** 기운이 그대에게는 부담이 되는 기운이라 평소보다 힘이 듭니다."
    else:
        flow = "오늘 드는 기운은 그대에게 크게 돕지도 해치지도 않는 무난한 기운입니다."
    nature = [
        S(f"그대의 일간은 **{chart['day_master']['ko']}({chart['day_master']['zh']}, {chart['day_master']['el']})**이고 "
          f"사주의 힘은 **{a['level']}**이니, 그대에게 필요한 기운(용신)은 **{a['yong']}**입니다."
          + (f" 계절의 기운을 맞추는 조후로는 **{a['johu']}**도 필요합니다." if a["johu"] else "")),
        S(flow), S(body),
    ]
    if t["daewoon"]:
        dw_good = any(mr.EL[se.STEM_EL[se.STEM_KO.index(t['daewoon']['gz_ko'][0])]] == e for e in a["good"])
        nature.append(S(f"지금 그대는 **{t['daewoon']['gz_ko']} 대운**({t['daewoon']['start']}년부터)을 지나고 있으며, "
                        + ("큰 흐름이 그대를 받쳐 주는 시기입니다." if dw_good else "큰 흐름에서는 내실을 다질 시기입니다.")))

    road = [S(commute)]
    road.append(S(f"길을 나설 때는 **{mr.EL_DIR[a['yong']]}** 쪽 출입구나 방향으로 첫걸음을 떼면 기운이 따릅니다." if t["score"] >= 50
                  else "오늘은 기운이 무거운 날이니 출발 시간을 넉넉히 잡고, 이어폰 소리를 줄여 주변을 살피며 걸으세요."))
    if "역마" in t["sal"]:
        road.append(S("오늘은 **역마(驛馬)**가 드는 날이라 이동이 잦고 길 위에서 변수가 생기기 쉽습니다. 평소보다 10분 일찍 나서세요."))
    for kind, where in t["relations"]:
        if (kind, where) in REL_TEXT and kind == "충":
            road.append(S(REL_TEXT[(kind, where)] + " 출근길에는 서두르지 말고 익숙한 길로 가세요."))
            break
    if "천을귀인" in t["sal"]:
        road.append(S("오늘은 **천을귀인(天乙貴人)**이 드는 날이라 막히는 일이 있어도 누군가 도와줍니다. 먼저 인사를 건네 보세요."))
    if "도화" in t["sal"]:
        road.append(S("**도화(桃花)**가 드는 날이라 사람들의 눈길을 받기 쉽습니다. 옷차림에 조금 신경 쓰면 좋은 인상을 남깁니다."))

    job = [S(work), S(STAGE_TEXT[t["stage"]])]
    if "문창귀인" in t["sal"]:
        job.append(S("**문창귀인(文昌貴人)**이 드는 날이라 문서·보고서·공부에 머리가 잘 돌아갑니다."))
    if "화개" in t["sal"]:
        job.append(S("**화개(華蓋)**가 드는 날이라 혼자 집중하는 일, 기획과 연구에서 성과를 거두기 좋습니다."))
    for kind, where in t["relations"]:
        if kind == "합" and (kind, where) in REL_TEXT:
            job.append(S(REL_TEXT[(kind, where)]))
            break
        if kind == "삼합":
            job.append(S(f"오늘 지지가 원국과 어울려 **{where}** 기운의 삼합(三合)을 이루니 뜻이 맞는 사람과 힘을 모으기 좋습니다."))
            break

    warn = [S(caution)]
    for kind, where in t["relations"]:
        if kind == "충" and where != "일지" and (kind, where) in REL_TEXT and not any("충" in r for r in road[1:]):
            warn.append(S(REL_TEXT[(kind, where)]))
        if kind == "형":
            warn.append(S(f"오늘 기운이 {where}와 형(刑)을 이루니 말 한마디가 다툼으로 번지기 쉽습니다. 규정과 절차를 지키세요."))
        if kind == "해":
            warn.append(S(f"오늘 기운이 {where}와 해(害)를 이루니 가까운 사이의 오해를 조심하세요."))
    if "천간충" in t["stem_rel"]:
        warn.append(S("오늘 천간이 그대의 일간과 부딪히니 고집을 부리면 손해를 봅니다."))
    if "공망" in t["sal"]:
        warn.append(S("오늘은 **공망(空亡)**이 드는 날이라 애쓴 만큼 결과가 바로 나오지 않을 수 있습니다. 중요한 약속은 한 번 더 확인하세요."))

    e = a["yong"]
    lucky = S(f"그대에게 이로운 기운은 **{good_txt}**입니다. 오늘은 **{mr.EL_COLOR[e]}** 계열의 옷이나 소품, "
              f"**{mr.EL_ITEM[e]}** 같은 것을 곁에 두세요. 자리는 **{mr.EL_DIR[e]}** 방향이 좋고, "
              f"중요한 일은 **{mr.EL_HOURS[e]}**에 처리하면 힘이 실립니다.")

    return [
        greet,
        f"{L['nature']}\n\n" + "\n".join(nature),
        f"{L['commute']}\n\n" + "\n".join(road),
        f"{L['work']}\n\n" + "\n".join(job),
        f"{L['caution']}\n\n" + "\n".join(warn),
        f"{L['lucky']}\n\n{lucky}",
        p["outro"],
    ]


def itp_helpful(dm_el: str) -> str:
    els = se.ELEMENTS
    return els[(els.index(dm_el) - 1) % 5]  # 일간을 생(生)해 주는 오행


def preview_messages(chart: dict, cat: str, name: str = "", today: date | None = None) -> list[str]:
    """무료로 보여 주는 대화(첫 인사 + 한 줄 풀이)."""
    msgs = build_messages(chart, cat, name, today)
    if cat == "commute":
        first = msgs[1].split("\n\n", 1)[1].split("\n")[0]  # 타고난 기운 첫 줄만 맛보기
        return [msgs[0], first + " …"]
    teaser = itp.preview(chart, cat)["teaser"]
    return [msgs[0], sageuk(teaser, ch.PERSONAS[cat]["style"]) + " …"]


def full_content(chart: dict, cat: str, name: str = "", today: date | None = None) -> str:
    return SEP.join(build_messages(chart, cat, name, today))


def bubbles_html(cat: str, msgs: list[str]) -> str:
    p = ch.PERSONAS[cat]
    ava = ch.avatar_html(cat, 48)
    rows = []
    for i, m in enumerate(msgs):
        who = (f'<div class="chat-name">{html.escape(p["name"])}</div>') if i == 0 else ""
        rows.append(f'<div class="chat-row">{ava}<div class="chat-col">{who}<div class="chat-bubble">{md_lite(m)}</div></div></div>')
    return "".join(rows)


def content_to_msgs(content: str) -> list[str] | None:
    """저장된 풀이가 대화 형식이면 말풍선 목록, 예전 형식이면 None."""
    return content.split(SEP) if content and "<!--msg-->" in content else None
