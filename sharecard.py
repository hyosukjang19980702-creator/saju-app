"""인스타그램 스토리용 운세 카드 이미지(1080×1920 PNG) 생성."""
from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GOLD, CREAM, WHITE, RED = (243, 213, 139), (240, 228, 200), (255, 255, 255), (178, 58, 44)
HERE = Path(__file__).parent

CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-{w}.ttc",
    "/usr/share/fonts/truetype/noto/NotoSerifCJK-{w}.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc",
    "/usr/share/fonts/truetype/nanum/NanumMyeongjo{n}.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothic{n}.ttf",
]


@lru_cache(maxsize=16)
def _font(size: int, bold: bool = True):
    w, n = ("Bold", "Bold") if bold else ("Regular", "")
    for c in CANDIDATES:
        p = Path(c.format(w=w, n=n))
        if not p.exists():
            continue
        if p.suffix == ".ttc":  # 한국어(KR) 글꼴 찾기
            for i in range(12):
                try:
                    f = ImageFont.truetype(str(p), size, index=i)
                except Exception:
                    break
                if "KR" in " ".join(f.getname()):
                    return f
            continue
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def _bg() -> Image.Image:
    for p in (HERE / "static" / "hero.jpg", HERE / "hero.jpg"):
        if p.exists():
            im = Image.open(p).convert("RGB")
            s = max(W / im.width, H / im.height)
            im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
            left = int((im.width - W) * 0.62)
            im = im.crop((left, 0, left + W, H)).filter(ImageFilter.GaussianBlur(2))
            break
    else:
        im = Image.new("RGB", (W, H), (20, 24, 58))
    shade = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(shade)
    for y in range(H):  # 위아래로 어둡게
        a = int(150 + 70 * abs(y / H - 0.45))
        d.line([(0, y), (W, y)], fill=(8, 10, 26, min(a, 225)))
    return Image.alpha_composite(im.convert("RGBA"), shade)


def _center(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def _wrap(d, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def make_card(*, name: str, date_text: str, gz: str, grade: str, stars: str, score: int,
              theme: str, lucky_color: str, lucky_dir: str, lucky_time: str, site: str, service: str) -> bytes:
    im = _bg()
    d = ImageDraw.Draw(im)
    _center(d, 150, service, _font(64), GOLD)
    _center(d, 240, "출근길 운세", _font(40, False), CREAM)
    d.line([(390, 320), (690, 320)], fill=GOLD, width=2)

    _center(d, 380, date_text, _font(38, False), CREAM)
    _center(d, 440, f"{gz}일 · {name}님의 하루", _font(42), WHITE)

    # 점수 원
    cx, cy, r = W // 2, 760, 210
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=6)
    d.ellipse([cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18], outline=(243, 213, 139, 120), width=2)
    _center(d, cy - 150, "오늘의 점수", _font(34, False), CREAM)
    _center(d, cy - 100, str(score), _font(170), WHITE)
    _center(d, cy + 70, stars, _font(46), GOLD)

    # 등급 낙관
    f = _font(52)
    tw = d.textlength(grade, font=f)
    bx0, by0 = (W - tw) / 2 - 36, 1010
    d.rounded_rectangle([bx0, by0, bx0 + tw + 72, by0 + 92], radius=18, fill=RED)
    d.text((bx0 + 36, by0 + 14), grade, font=f, fill=(255, 238, 210))

    y = 1160
    for ln in _wrap(d, f"“{theme}”", _font(50), 900):
        _center(d, y, ln, _font(50), WHITE)
        y += 70

    y += 50
    box = [120, y, W - 120, y + 300]
    d.rounded_rectangle(box, radius=28, fill=(10, 12, 30, 170), outline=GOLD, width=2)
    rows = [("행운의 색", lucky_color), ("좋은 방향", lucky_dir), ("힘이 실리는 때", lucky_time)]
    fy = y + 40
    for k, v in rows:
        d.text((170, fy), k, font=_font(34, False), fill=GOLD)
        vv = _wrap(d, v, _font(34), 520)[0]
        d.text((430, fy), vv, font=_font(34), fill=WHITE)
        fy += 80

    _center(d, H - 170, "조선 명리학으로 읽는 오늘", _font(34, False), CREAM)
    if site:
        _center(d, H - 115, site, _font(34), GOLD)

    buf = io.BytesIO()
    im.convert("RGB").save(buf, "PNG")
    return buf.getvalue()
