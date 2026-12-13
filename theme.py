from __future__ import annotations
"""조선시대 컨셉 테마(CSS)와 히어로 영역 HTML."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;700&display=swap');
:root{--gold:#e2b866;--gold2:#f3d58b;--paper:#f6ecd5;--text:#efe6d2;--muted:#b9b0c8;--line:rgba(226,184,102,.32);--panel:rgba(24,28,66,.78)}
html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, label{font-family:'Noto Serif KR','Nanum Myeongjo',serif !important}
:root{color-scheme:dark}
.stApp{background:radial-gradient(900px 420px at 85% -5%,rgba(226,150,110,.22) 0%,transparent 60%),linear-gradient(180deg,#0e1331 0%,#1a1c40 38%,#2a2233 72%,#35261d 100%);background-attachment:fixed;color:var(--text)}
.stApp [data-testid="stMarkdownContainer"] p,.stApp [data-testid="stMarkdownContainer"] li,.stApp label p{color:var(--text)}
.stApp [data-testid="stCaptionContainer"]{color:var(--muted)}
[data-testid="stAppViewContainer"]::before{content:"";display:block;height:8px;background:linear-gradient(90deg,#8c2f23 0 20%,#2f6b5a 20% 40%,#c9a24a 40% 60%,#2f5d8c 60% 80%,#8c2f23 80%)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbarActions"],[data-testid="stToolbarActionButton"],[data-testid="stMainMenu"],[data-testid="stAppDeployButton"],.stAppDeployButton,[data-testid="stStatusWidget"]{display:none !important}
[data-testid="stToolbar"]{background:transparent !important}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{display:flex !important;visibility:visible !important;opacity:1 !important}
[data-testid="stSidebar"]{background:#12163a;border-right:1px solid var(--line)}
h1,h2,h3,h4{color:var(--gold2) !important}
a{color:var(--gold) !important}
hr{border-color:var(--line) !important}
.stButton>button,[data-testid="stLinkButton"] a,[data-testid="stFormSubmitButton"]>button{border-radius:999px;border:1px solid var(--gold);background:rgba(20,24,58,.6);color:var(--gold2) !important;font-weight:600}
.stButton>button[kind="primary"],[data-testid="stFormSubmitButton"]>button[kind="primaryFormSubmit"],[data-testid="stLinkButton"] a[kind="primary"]{background:linear-gradient(180deg,#f3d58b,#c99a42);color:#2a1d08 !important;border:0}
.stButton>button p,[data-testid="stFormSubmitButton"]>button p,[data-testid="stLinkButton"] a p{color:inherit !important}
.stButton>button[kind="primary"] p,[data-testid="stFormSubmitButton"]>button[kind="primaryFormSubmit"] p,[data-testid="stLinkButton"] a[kind="primary"] p{color:#2a1d08 !important;font-weight:800;font-size:17px}
.stButton>button[kind="primary"],[data-testid="stFormSubmitButton"]>button[kind="primaryFormSubmit"]{min-height:50px;box-shadow:0 3px 14px rgba(0,0,0,.4)}
.stButton>button:hover{border-color:var(--gold2);color:#fff !important}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{background:rgba(0,0,0,.4) !important;border:1px solid var(--gold) !important;border-radius:10px !important}
[data-testid="stExpandSidebarButton"] *,[data-testid="stSidebarCollapsedControl"] *,[data-testid="collapsedControl"] *,[data-testid="stSidebarCollapseButton"] *{color:#fff !important;fill:#fff !important;stroke:#fff !important}
.stButton>button[kind="primary"]:hover{filter:brightness(1.07);color:#2a1d08 !important}
div[data-testid="stVerticalBlockBorderWrapper"]{border-color:var(--line) !important;background:var(--panel);border-radius:16px}
[data-baseweb="input"],[data-baseweb="select"]>div,textarea{background:var(--paper) !important;border-color:var(--line) !important;color:#2b2118 !important}
input,textarea,[data-baseweb="input"] input,[data-baseweb="base-input"] input{color:#2b2118 !important;-webkit-text-fill-color:#2b2118 !important;caret-color:#2b2118}
[data-baseweb="base-input"]{background:var(--paper) !important}
input::placeholder,textarea::placeholder{color:#8a7a5a !important;-webkit-text-fill-color:#8a7a5a !important;opacity:1}
input:-webkit-autofill{-webkit-text-fill-color:#2b2118 !important;box-shadow:0 0 0 1000px var(--paper) inset !important}
[data-baseweb="select"] *,[data-baseweb="input"] svg{color:#2b2118 !important;fill:#2b2118}
[data-testid="stExpander"],[data-testid="stExpander"] details,[data-testid="stExpander"] summary{background:var(--panel) !important;border-color:var(--line) !important;border-radius:12px}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:var(--gold2) !important;fill:var(--gold2) !important}
[data-testid="stAlert"],[data-testid="stAlertContainer"]{background:rgba(226,184,102,.16) !important;border:1px solid var(--line) !important;border-radius:14px}
[data-testid="stAlert"] *,[data-testid="stAlertContainer"] *{color:#f6efdc !important}
[data-testid="stDialog"] [role="dialog"],[data-testid="stModal"] [role="dialog"]{background:#1c2145 !important}
[data-testid="stDialog"] *:not(button):not(input):not(textarea):not(svg):not(path){color:var(--text)}
[data-baseweb="popover"] [role="listbox"],[data-baseweb="calendar"]{background:var(--paper) !important}
[data-baseweb="popover"] *{color:#2b2118 !important}
[data-testid="stTabs"] [role="tab"] p{color:var(--text) !important}
[data-testid="stTabs"] [aria-selected="true"] p{color:var(--gold2) !important}
[data-testid="stForm"]{border-color:var(--line) !important}
.hero{position:relative;overflow:hidden;border-radius:20px;border:1px solid var(--line);padding:22px 26px 38px;min-height:430px;background-color:#101428}
.hero .herobg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:72% 62%}
.hero::before{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(90deg,rgba(7,9,24,.82) 0%,rgba(7,9,24,.55) 48%,rgba(7,9,24,.12) 100%)}
.brand{display:flex;align-items:center;gap:12px;position:relative;z-index:2}
.brand .t{font-size:28px;font-weight:700;color:#fff2d0}
.brand .s{font-size:13px;color:#e8cf98}
.hero .copy{position:relative;z-index:2;margin-top:42px;max-width:540px}
.hero .kick{font-size:15px;color:#f0e4c8;margin-bottom:8px;line-height:1.6}
.hero .big{font-size:38px;line-height:1.28;font-weight:700;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.45)}
.hero .big em{font-style:normal;color:#f3d58b}
.hero .sub{margin-top:16px;font-size:14px;line-height:1.85;color:#eadfc8}
.portrait{width:100%;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#111}
.portrait svg,.portrait img{display:block;width:100%;height:100%}
.pname{font-size:19px;font-weight:700;color:var(--gold2);margin:10px 0 0}
.ptitle{font-size:12px;color:var(--gold);letter-spacing:.04em}
.ptag{font-size:13px;color:#d8cfe0;margin:6px 0 8px;line-height:1.6}
.price{display:inline-block;padding:3px 10px;border:1px solid #c9503f;border-radius:999px;font-size:12px;color:#ffe9c2;background:#7a2a22}
.chat-row{display:flex;gap:10px;margin:12px 0;align-items:flex-start}
.ava{flex:0 0 auto;border-radius:50%;overflow:hidden;border:1px solid var(--gold);background:#111}
.ava svg,.ava img{display:block;width:100%;height:100%}
.chat-col{flex:1;min-width:0}
.chat-name{font-size:12px;color:var(--gold);margin-bottom:3px}
.chat-bubble{display:inline-block;max-width:100%;background:var(--paper);border:1px solid var(--line);color:#33250f;border-radius:4px 16px 16px 16px;padding:12px 15px;line-height:1.75;font-size:15px;box-shadow:0 2px 10px rgba(0,0,0,.35)}
.chat-bubble b{color:#8a2a1a}
.lock{border:1px dashed var(--line);border-radius:12px;padding:12px 14px;color:var(--muted);font-size:14px}
@media (max-width:640px){.hero{min-height:400px}.hero .herobg{object-position:78% 60%}.hero::before{background:linear-gradient(180deg,rgba(7,9,24,.78) 0%,rgba(7,9,24,.6) 60%,rgba(7,9,24,.35) 100%)}.hero .big{font-size:29px}}
</style>
"""

ROOF = ('<svg class="roof" viewBox="0 0 400 140" xmlns="http://www.w3.org/2000/svg"><g fill="#6b4a22">'
        '<path d="M20 120 Q120 100 200 70 Q280 100 380 120 L380 140 L20 140Z"/><path d="M60 100 Q200 60 340 100 L330 112 Q200 78 70 112Z"/>'
        '<rect x="90" y="112" width="220" height="28"/></g><g fill="#f6dfb0" opacity=".8"><rect x="120" y="118" width="14" height="18"/><rect x="190" y="118" width="14" height="18"/><rect x="260" y="118" width="14" height="18"/></g></svg>')

EMBLEM = ('<svg width="52" height="52" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#e8cf98" stroke-width="1.6">'
          '<circle cx="32" cy="32" r="29"/><path d="M32 8 L40 28 L58 28 L44 40 L50 58 L32 46 L14 58 L20 40 L6 28 L24 28Z"/><circle cx="32" cy="32" r="5" fill="#e8cf98"/></svg>')


def hero_html(service: str, bg: str | None = None) -> str:
    img = f'<img class="herobg" src="{bg}"/>' if bg else ""
    return (f'<div class="hero">{img}'
            f'<div class="brand">{EMBLEM}<div><div class="t">{service}</div><div class="s">조선 명리학으로 풀어내는 당신의 운명</div></div></div>'
            '<div class="copy"><div class="kick">오늘이 막막하고, 마음이 지칠 때</div>'
            '<div class="big">조선의 명리학이<br><em>당신의 하루</em>를<br>읽어 드립니다</div>'
            '<div class="sub">천문과 고서에 담긴 지혜로,<br>나의 사주에 꼭 맞는 오늘의 이야기를<br>출근길 운세로 확인해 보세요.</div></div></div>')


FEATURES = ""
