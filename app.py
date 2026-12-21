"""
app.py - Claimwise: shows a distributor how much money is stuck with brands.

Pages (one app, 4 screens):
  home    -> what we do + "Check my files free"
  upload  -> ONE box for all files (one file with many sheets is fine)
  check   -> we read every sheet and every column, the user can fix anything wrong
  result  -> short report: total stuck, 3 things to do first (with WhatsApp reminders), brand report card

The maths and cleaning live in engine.py. Every word lives in texts.py.
Run:  streamlit run app.py
"""

import html
import io
import time
import urllib.parse
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

import engine as E
from texts import APP_NAME, CONTACT_WHATSAPP, LANGS, money, t

HERE = Path(__file__).parent
SAMPLE = HERE / "samples" / "demo_all_in_one.xlsx"

st.set_page_config(page_title=f"{APP_NAME} · Find money stuck with brands", page_icon="₹",
                   layout="wide", initial_sidebar_state="collapsed")

# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
ss = st.session_state
ss.setdefault("page", "home")
ss.setdefault("files", [])          # [(name, bytes)]
ss.setdefault("up_ver", 0)          # bump to empty the upload box
ss.setdefault("lang_pick", "Hinglish")
ss.setdefault("lang_last", "Hinglish")


def go(page):
    ss.page = page


# ---------------------------------------------------------------------------
# Look & feel
# ---------------------------------------------------------------------------
LOGO = """<svg width="34" height="34" viewBox="0 0 36 36" aria-hidden="true">
<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34D399"/>
<stop offset="1" stop-color="#0E7C66"/></linearGradient></defs>
<rect width="36" height="36" rx="10" fill="url(#lg)"/>
<path d="M25.6 12.2A9 9 0 1 0 27 20.6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>
<path d="M26.4 7.4l-.6 5.1-5-.9" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
<text x="17.6" y="22.6" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff"
 font-family="Arial, sans-serif">₹</text></svg>"""


def css(L):
    drop_t = t("drop_title", L).replace('"', "'")
    drop_s = t("drop_sub", L).replace('"', "'")
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700;800&display=swap');
:root {{
  --ink:#0B1B2B; --ink2:#425466; --muted:#6B7A8C; --line:#E4E8EE; --bg:#F5F7F6;
  --green:#0E7C66; --green2:#10B981; --mint:#E7F6F0; --red:#E5484D; --redbg:#FDEEEE;
  --amber:#E89B0C; --amberbg:#FFF6E5; --navy:#0B1B2B;
}}
html, body, .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp li, .stApp label,
.stApp button, .stApp input, .stApp div[data-baseweb="select"] *, .stApp a, .stMarkdown, [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
.stApp span:not([data-testid="stIconMaterial"]) {{
  font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', system-ui, sans-serif !important;
}}
.stApp {{ background:
  radial-gradient(900px 420px at 85% -80px, rgba(16,185,129,.10), transparent 60%),
  radial-gradient(700px 380px at -10% 10%, rgba(14,124,102,.06), transparent 60%), var(--bg); color: var(--ink); }}
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebarCollapsedControl"] {{ display:none !important; }}
[data-testid="stMainBlockContainer"] {{ max-width: 1120px; padding: 1.1rem 1.5rem 3rem; }}
.stApp a {{ text-decoration:none; }}

/* ---------- top bar ---------- */
.st-key-nav {{ background: rgba(255,255,255,.75); backdrop-filter: blur(8px); border:1px solid var(--line);
  border-radius: 16px; padding: 8px 10px 8px 16px; margin-bottom: 18px; }}
.brand {{ display:flex; align-items:center; gap:10px; }}
.brand b {{ font-size: 1.28rem; font-weight: 800; letter-spacing:-.02em; color: var(--ink); }}
.brand small {{ display:block; color: var(--muted); font-size: .74rem; font-weight:500; margin-top:-2px; }}
[data-testid="stButtonGroup"] {{ display:flex; flex-direction:column; align-items:flex-end; }}
[data-testid="stButtonGroup"] > div {{ background:#EEF2F1; border-radius: 999px; padding:3px; gap:2px; flex-wrap:nowrap; }}
[data-testid="stButtonGroup"] button {{ border:none !important; border-radius:999px !important; background:transparent !important;
  min-height: 32px; padding: 2px 14px; color: var(--ink2) !important; font-weight:600; box-shadow:none !important; }}
[data-testid="stButtonGroup"] button[aria-checked="true"] {{
  background:#fff !important; color: var(--green) !important; box-shadow: 0 1px 3px rgba(11,27,43,.15) !important; }}
[data-testid="stButtonGroup"] button p {{ font-size:.86rem; font-weight:700; color:inherit; }}

/* ---------- buttons ---------- */
.stButton button, .stDownloadButton button {{ border-radius: 12px; font-weight: 700; min-height: 48px; padding: 0 22px;
  transition: transform .12s ease, box-shadow .12s ease; }}
.stButton button p, .stDownloadButton button p {{ font-size: 1rem; font-weight: 700; }}
button[data-testid="stBaseButton-primary"] {{ background: linear-gradient(135deg, #12B886, #0E7C66) !important;
  border: none !important; color:#fff !important; box-shadow: 0 8px 22px -8px rgba(14,124,102,.65); }}
button[data-testid="stBaseButton-primary"]:hover {{ transform: translateY(-1px); box-shadow: 0 12px 26px -8px rgba(14,124,102,.75); }}
button[data-testid="stBaseButton-primary"]:disabled {{ background:#C9D3D0 !important; box-shadow:none; }}
button[data-testid="stBaseButton-secondary"] {{ background:#fff; border:1px solid var(--line); color: var(--ink); }}
button[data-testid="stBaseButton-secondary"]:hover {{ border-color: var(--green); color: var(--green); }}
button[data-testid="stBaseButton-tertiary"] {{ color: var(--ink2); min-height: 36px; padding: 0 6px; }}
button[data-testid="stBaseButton-tertiary"]:hover {{ color: var(--green); }}

/* ---------- home ---------- */
.st-key-hero {{ background: radial-gradient(600px 300px at 90% 0%, rgba(52,211,153,.28), transparent 60%),
  radial-gradient(500px 300px at 0% 100%, rgba(16,185,129,.16), transparent 60%), var(--navy);
  border-radius: 28px; padding: 54px 48px 48px; color:#fff; overflow:hidden; }}
.badge {{ display:inline-flex; align-items:center; gap:8px; background: rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.16);
  color:#C6F6E2 !important; font-size:.82rem; font-weight:600; padding:6px 12px; border-radius:999px; }}
.badge i {{ width:7px; height:7px; border-radius:99px; background:#34D399; box-shadow:0 0 0 4px rgba(52,211,153,.2); }}
.hero-h {{ font-size: 3.15rem; line-height:1.08; font-weight: 800; letter-spacing:-.035em; margin: 18px 0 16px; color:#fff; }}
.hero-h em {{ font-style:normal; background: linear-gradient(90deg,#6EE7B7,#34D399); -webkit-background-clip:text;
  background-clip:text; color:transparent; }}
.hero-p {{ font-size: 1.12rem; line-height:1.6; color: #B9C6D3 !important; max-width: 520px; margin-bottom: 26px; }}
.st-key-hero button[data-testid="stBaseButton-secondary"] {{ background: rgba(255,255,255,.06); color:#fff; border:1px solid rgba(255,255,255,.25); }}
.st-key-hero button[data-testid="stBaseButton-secondary"]:hover {{ background: rgba(255,255,255,.12); color:#fff; border-color:#fff; }}
.trust {{ display:flex; gap:18px; flex-wrap:wrap; margin-top: 18px; color:#9FB0C2 !important; font-size:.88rem; font-weight:500; }}
.trust span::before {{ content:"✓"; color:#34D399; font-weight:800; margin-right:6px; }}

.mock {{ background:#fff; color: var(--ink); border-radius: 20px; padding: 22px 22px 18px; box-shadow: 0 30px 60px -20px rgba(0,0,0,.55);
  transform: rotate(1.2deg); }}
.mock .k {{ font-size:.8rem; font-weight:700; color: var(--muted); text-transform:uppercase; letter-spacing:.06em; }}
.mock .n {{ font-size: 2.2rem; font-weight: 800; letter-spacing:-.03em; margin: 2px 0 12px; color: var(--ink); }}
.bar {{ display:flex; height: 12px; border-radius: 99px; overflow:hidden; background:#EEF1F4; margin-bottom: 14px; }}
.bar i {{ display:block; height:100%; }}
.leg {{ display:flex; justify-content:space-between; font-size:.88rem; padding: 5px 0; color: var(--ink2); }}
.leg b {{ color: var(--ink); font-weight:700; }}
.dot {{ display:inline-block; width:9px; height:9px; border-radius:3px; margin-right:8px; }}
.mock hr {{ border:none; border-top:1px dashed var(--line); margin: 10px 0; }}
.mrow {{ display:flex; justify-content:space-between; align-items:center; padding: 6px 0; font-size:.92rem; font-weight:600; }}
.pill {{ font-size:.72rem; font-weight:700; padding: 3px 9px; border-radius:99px; margin-left:8px; }}
.p-red {{ background: var(--redbg); color: var(--red); }} .p-yellow {{ background: var(--amberbg); color: #B7791F; }}
.p-green {{ background: var(--mint); color: var(--green); }}

.sec {{ margin: 64px 0 8px; text-align:center; }}
.kicker {{ color: var(--green); font-weight:800; font-size:.8rem; letter-spacing:.12em; text-transform:uppercase; }}
.sec h2 {{ font-size: 2.1rem; font-weight:800; letter-spacing:-.03em; margin: 6px 0 26px; color: var(--ink); }}
.grid {{ display:grid; gap: 16px; }}
.g3 {{ grid-template-columns: repeat(3, 1fr); }} .g4 {{ grid-template-columns: repeat(4, 1fr); }}
.card {{ background:#fff; border:1px solid var(--line); border-radius: 18px; padding: 22px; text-align:left;
  box-shadow: 0 1px 2px rgba(11,27,43,.04); }}
.card h4 {{ font-size: 1.08rem; font-weight:800; margin: 12px 0 6px; color: var(--ink); }}
.card p {{ color: var(--ink2); font-size: .95rem; line-height:1.55; margin:0; }}
.num {{ width: 34px; height: 34px; border-radius: 10px; background: var(--mint); color: var(--green); font-weight:800;
  display:flex; align-items:center; justify-content:center; }}
.ico {{ width: 42px; height: 42px; border-radius: 12px; display:flex; align-items:center; justify-content:center; font-size: 1.3rem; }}
.st-key-band {{ background: linear-gradient(135deg, #0E7C66, #0B5F4F); border-radius: 24px; padding: 36px 40px; margin-top: 56px; }}
.st-key-band .band-h {{ color:#fff; font-size: 1.55rem !important; line-height:1.3; font-weight:800; letter-spacing:-.02em; margin:0; }}
.st-key-band button[data-testid="stBaseButton-primary"] {{ background:#fff !important; color: var(--green) !important; }}
.st-key-band button[data-testid="stBaseButton-primary"] p {{ color: var(--green) !important; }}
.foot {{ text-align:center; color: var(--muted); font-size:.85rem; margin-top: 36px; }}
.foot b {{ color: var(--ink); }}

/* ---------- inner pages ---------- */
.step {{ display:inline-block; background: var(--mint); color: var(--green); font-weight:700; font-size:.8rem;
  padding: 5px 12px; border-radius:99px; }}
.ph {{ font-size: 2.2rem; font-weight:800; letter-spacing:-.03em; margin: 10px 0 6px; color: var(--ink); }}
.pp {{ color: var(--ink2); font-size: 1.05rem; margin-bottom: 18px; }}
[data-testid="stFileUploaderDropzone"] {{ background: #fff; border: 2px dashed #B8D9CE; border-radius: 20px;
  padding: 44px 20px; display:flex; flex-direction:column; align-items:center; text-align:center; gap: 10px; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: var(--green); background: #FBFEFD; }}
[data-testid="stFileUploaderDropzoneInstructions"] > div > span, [data-testid="stFileUploaderDropzoneInstructions"] > div > small {{ display:none; }}
[data-testid="stFileUploaderDropzoneInstructions"] > div::before {{ content: "{drop_t}"; display:block; font-weight:800; font-size:1.15rem; color: var(--ink); }}
[data-testid="stFileUploaderDropzoneInstructions"] > div::after {{ content: "{drop_s}"; display:block; color: var(--muted); font-size:.92rem; margin-top:4px; }}
[data-testid="stFileUploaderDropzoneInstructions"] {{ display:flex; flex-direction:column; align-items:center; }}
[data-testid="stFileUploaderDropzoneInstructions"] [data-testid="stIconMaterial"] {{ font-size: 2.6rem; color: var(--green); }}
[data-testid="stFileUploaderDropzone"] button {{ border-radius: 10px; order: 2; margin-top: 6px; }}
[data-testid="stFileUploaderDropzoneInstructions"] {{ order: 1; margin:0 !important; }}
[data-testid="stFileUploaderDropzoneInstructions"] > div {{ text-align:center; }}
.st-key-side, .st-key-filebox {{ background:#fff; border:1px solid var(--line); border-radius: 20px; padding: 20px 22px; }}
.wh {{ display:flex; gap:12px; padding: 10px 0; border-bottom: 1px solid #F0F2F5; }}
.wh:last-child {{ border-bottom:none; }}
.wh b {{ display:block; color: var(--ink); font-size:.98rem; }}
.wh span {{ color: var(--muted); font-size:.88rem; }}
.tag {{ font-size:.7rem; font-weight:700; padding: 2px 8px; border-radius: 99px; margin-left:6px; vertical-align: 2px; }}
.t-must {{ background: var(--mint); color: var(--green); }} .t-opt {{ background:#EEF1F4; color: var(--muted); }}
.fname {{ font-weight:700; color: var(--ink); }} .fsize {{ color: var(--muted); font-size:.85rem; margin-left:6px; }}
.lock {{ color: var(--muted); font-size: .88rem; margin-top: 10px; }}

/* check page */
.tcard-h {{ display:flex; align-items:center; gap:12px; }}
.tcard-h .ic {{ width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.2rem; }}
.tcard-h b {{ display:block; font-size:1.02rem; color: var(--ink); word-break: break-all; }}
.tcard-h span {{ color: var(--muted); font-size:.86rem; }}
.chips {{ display:flex; flex-wrap:wrap; gap:8px; margin: 12px 0 2px; }}
.chip {{ font-size:.84rem; padding: 5px 11px; border-radius: 99px; font-weight:600; }}
.c-ok {{ background: var(--mint); color: var(--green); }} .c-bad {{ background: var(--redbg); color: var(--red); }}
.c-off {{ background:#F1F3F6; color:#97A3B1; }}
.chip i {{ font-style:normal; color: var(--ink2); font-weight:500; }}
.c-bad i {{ color: var(--red); }}
.notes {{ background:#fff; border:1px solid var(--line); border-radius: 16px; padding: 14px 18px; color: var(--ink2); font-size:.92rem; }}
.notes div {{ padding: 3px 0; }}
.notes div::before {{ content:"✓"; color: var(--green); font-weight:800; margin-right: 8px; }}
.loader {{ background:#fff; border:1px solid var(--line); border-radius: 20px; padding: 34px; text-align:center; }}
.loader h3 {{ font-weight:800; color: var(--ink); margin: 14px 0 4px; }}
.spin {{ width: 44px; height:44px; border-radius:99px; border: 4px solid var(--mint); border-top-color: var(--green);
  margin: 0 auto; animation: spin .8s linear infinite; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
div[data-testid="stExpander"] details {{ border-radius: 12px; border-color: var(--line); background:#FBFCFD; }}
[class*="st-key-tc_"] {{ background:#fff; border-radius: 18px !important; border: 1px solid var(--line) !important; padding: 18px 20px; }}
[class*="st-key-tc_"][class*="_ok"] {{ border-left: 5px solid var(--green2) !important; }}
[class*="st-key-tc_"][class*="_bad"] {{ border-left: 5px solid var(--red) !important; }}

/* result page */
.rhead {{ background: var(--navy); border-radius: 26px; padding: 36px 40px; color:#fff; position:relative; overflow:hidden; }}
.rhead::after {{ content:""; position:absolute; right:-120px; top:-120px; width:380px; height:380px; border-radius:50%;
  background: radial-gradient(circle, rgba(229,72,77,.35), transparent 65%); }}
.rhead .kicker {{ color:#6EE7B7; }}
.rbig {{ font-size: 2.9rem; font-weight:800; letter-spacing:-.035em; line-height:1.1; margin: 8px 0 6px; color:#fff; position:relative; z-index:1; }}
.rbig em {{ font-style:normal; color:#FF8A8E; }}
.rsub {{ color:#B9C6D3; font-size:1.06rem; position:relative; z-index:1; }}
.rhead .bar {{ margin: 22px 0 0; height: 14px; background: rgba(255,255,255,.1); position:relative; z-index:1; }}
.tiles {{ display:grid; grid-template-columns: repeat(3,1fr); gap: 14px; margin-top: 14px; }}
.tile {{ background:#fff; border:1px solid var(--line); border-radius: 18px; padding: 18px 20px; }}
.tile .l {{ color: var(--ink2); font-weight:600; font-size:.92rem; display:flex; align-items:center; }}
.tile .v {{ font-size: 1.7rem; font-weight:800; letter-spacing:-.02em; margin: 4px 0 0; color: var(--ink); }}
.tile .s {{ color: var(--muted); font-size:.86rem; }}
.warn {{ background: var(--amberbg); border:1px solid #F7D9A0; color:#8A5A00; border-radius: 14px; padding: 13px 16px;
  margin-top: 14px; font-weight:600; font-size:.97rem; }}
.h3 {{ font-size: 1.45rem; font-weight:800; letter-spacing:-.02em; margin: 34px 0 2px; color: var(--ink); }}
.h3s {{ color: var(--muted); margin-bottom: 14px; }}
.act {{ background:#fff; border:1px solid var(--line); border-radius: 18px; padding: 18px 18px 16px; height:100%;
  display:flex; flex-direction:column; }}
.act .top {{ display:flex; justify-content:space-between; align-items:center; }}
.act .rank {{ width:28px; height:28px; border-radius:9px; background: var(--navy); color:#fff; font-weight:800;
  display:flex; align-items:center; justify-content:center; font-size:.9rem; }}
.act .b {{ font-size: 1.12rem; font-weight:800; margin: 12px 0 0; color: var(--ink); }}
.act .amt {{ font-size: 1.6rem; font-weight:800; color: var(--red); letter-spacing:-.02em; }}
.act .d {{ color: var(--muted); font-size: .88rem; }}
.act .do {{ color: var(--ink2); font-size:.93rem; margin: 10px 0 14px; flex-grow:1; }}
.wa {{ display:flex; align-items:center; justify-content:center; gap:8px; background:#25D366; color:#fff !important;
  font-weight:700; font-size:.92rem; padding: 11px 12px; border-radius: 12px; }}
.wa:hover {{ background:#1EBE5A; }}
.wa svg {{ flex-shrink:0; }}
.blist {{ background:#fff; border:1px solid var(--line); border-radius: 18px; padding: 4px 20px; }}
.brow {{ display:flex; align-items:center; gap: 14px; padding: 14px 0; border-bottom:1px solid #F0F2F5; }}
.brow:last-child {{ border-bottom:none; }}
.brow .nm {{ font-weight:800; color: var(--ink); min-width: 150px; }}
.brow .why {{ color: var(--muted); font-size:.9rem; flex-grow:1; }}
.brow .money {{ font-weight:800; color: var(--ink); white-space:nowrap; }}
.more {{ color: var(--muted); font-size:.88rem; padding: 10px 0 12px; }}
.cta {{ background: var(--navy); border-radius: 24px; padding: 32px 36px; margin-top: 34px; color:#fff; display:flex;
  gap: 24px; align-items:center; justify-content:space-between; flex-wrap:wrap; }}
.cta h3 {{ color:#fff; font-size: 1.5rem; font-weight:800; margin:0 0 6px; letter-spacing:-.02em; }}
.cta p {{ color:#B9C6D3; margin:0; max-width: 560px; }}
.cta .wa {{ padding: 14px 22px; font-size: 1rem; }}
.mnote {{ color: var(--muted); font-size: .84rem; margin-top: 12px; }}

@media (max-width: 760px) {{
  .st-key-hero {{ padding: 32px 22px; border-radius: 22px; }}
  .hero-h {{ font-size: 2.2rem; }} .g3, .g4, .tiles {{ grid-template-columns: 1fr; }}
  .mock {{ transform:none; }} .rbig {{ font-size: 2rem; }} .rhead {{ padding: 26px 22px; }}
  .brow {{ flex-wrap: wrap; }} .brow .nm {{ min-width: auto; }}
}}
</style>""", unsafe_allow_html=True)


WA_ICON = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 '
           '10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 '
           '0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l2 '
           '1c.3.1.5.2.5.3.1.2.1.7-.1 1.2z"/></svg>')


def wa_link(text, number=""):
    return f"https://wa.me/{number}?text={urllib.parse.quote(text)}"


def esc(x):
    return html.escape(str(x))


# ---------------------------------------------------------------------------
# Top bar (every page)
# ---------------------------------------------------------------------------
def keep_lang():
    if ss.lang_pick is None:              # clicking the active language un-selects it: put it back
        ss.lang_pick = ss.lang_last


def top_bar():
    with st.container(key="nav"):
        left, right = st.columns([3, 2], vertical_alignment="center")
        with left:
            st.markdown(f'<div class="brand">{LOGO}<div><b>{APP_NAME}</b>'
                        f'<small>{esc(t("tagline", L))}</small></div></div>', unsafe_allow_html=True)
        with right:
            pick = st.segmented_control("Language", list(LANGS), key="lang_pick", label_visibility="collapsed",
                                        on_change=keep_lang)
    if pick is None:                      # clicking the active one un-selects it; keep the old choice
        pick = ss.lang_last
    ss.lang_last = pick
    return LANGS[pick]


# ---------------------------------------------------------------------------
# Sample numbers for the preview card on the home page
# ---------------------------------------------------------------------------
@st.cache_data
def sample_result():
    tabs = E.inspect([(SAMPLE.name, SAMPLE.read_bytes())])
    return E.build_all(tabs, pd.Timestamp(date.today()))


def split_bar(p, s, u):
    tot = max(p + s + u, 1)
    return (f'<div class="bar"><i style="width:{100 * p / tot:.1f}%;background:#E5484D"></i>'
            f'<i style="width:{100 * s / tot:.1f}%;background:#F59E0B"></i>'
            f'<i style="width:{100 * u / tot:.1f}%;background:#6366F1"></i></div>')


# ---------------------------------------------------------------------------
# PAGE 1: home
# ---------------------------------------------------------------------------
def page_home():
    r = sample_result()
    rep = r["rep"]
    p, s, u = rep["pending"].sum(), rep["short"].sum(), rep["unsold"].sum()
    rows = "".join(
        f'<div class="mrow"><span>{esc(b.brand)}<span class="pill p-{b.light}">{esc(t("light_" + b.light, L))}</span></span>'
        f'<span>{money(b.total_stuck, L)}</span></div>' for b in rep.head(3).itertuples())
    mock = (f'<div class="mock"><div class="k">{esc(t("mock_title", L))}</div><div class="n">{money(p + s + u, L)}</div>'
            f'{split_bar(p, s, u)}'
            f'<div class="leg"><span><i class="dot" style="background:#E5484D"></i>{esc(t("mock_l1", L))}</span><b>{money(p, L)}</b></div>'
            f'<div class="leg"><span><i class="dot" style="background:#F59E0B"></i>{esc(t("mock_l2", L))}</span><b>{money(s, L)}</b></div>'
            f'<div class="leg"><span><i class="dot" style="background:#6366F1"></i>{esc(t("mock_l3", L))}</span><b>{money(u, L)}</b></div>'
            f'<hr>{rows}</div>')

    with st.container(key="hero"):
        left, right = st.columns([1.2, 1], gap="large", vertical_alignment="center")
        with left:
            st.markdown(f'<span class="badge"><i></i>{esc(t("badge", L))}</span>'
                        f'<div class="hero-h">{esc(t("hero_1", L))}<br><em>{esc(t("hero_2", L))}</em></div>'
                        f'<p class="hero-p">{esc(t("hero_sub", L))}</p>', unsafe_allow_html=True)
            b1, b2 = st.columns([1.35, 1])
            b1.button(t("cta_try", L), type="primary", key="b_try", on_click=go, args=("upload",), width="stretch")
            b2.button(t("cta_demo", L), key="b_demo", on_click=use_sample, width="stretch")
            st.markdown(f'<div class="trust"><span>{esc(t("trust_1", L))}</span><span>{esc(t("trust_2", L))}</span>'
                        f'<span>{esc(t("trust_3", L))}</span></div>', unsafe_allow_html=True)
        with right:
            st.markdown(mock, unsafe_allow_html=True)

    steps = "".join(f'<div class="card"><div class="num">{i}</div><h4>{esc(t(f"how_{i}t", L))}</h4>'
                    f'<p>{esc(t(f"how_{i}d", L))}</p></div>' for i in (1, 2, 3))
    st.markdown(f'<div class="sec"><div class="kicker">{esc(t("how_kicker", L))}</div><h2>{esc(t("how_title", L))}</h2>'
                f'<div class="grid g3">{steps}</div></div>', unsafe_allow_html=True)

    icons = [("⏳", "#FDEEEE"), ("✂️", "#FFF6E5"), ("📦", "#EEF0FF"), ("📅", "#E7F6F0")]
    finds = "".join(f'<div class="card"><div class="ico" style="background:{bg}">{ic}</div>'
                    f'<h4>{esc(t(f"find_{i}t", L))}</h4><p>{esc(t(f"find_{i}d", L))}</p></div>'
                    for i, (ic, bg) in enumerate(icons, 1))
    st.markdown(f'<div class="sec"><div class="kicker">{esc(t("find_kicker", L))}</div><h2>{esc(t("find_title", L))}</h2>'
                f'<div class="grid g4">{finds}</div></div>', unsafe_allow_html=True)

    with st.container(key="band"):
        a, b = st.columns([2.2, 1], vertical_alignment="center")
        a.markdown(f'<p class="band-h">{esc(t("band_title", L))}</p>', unsafe_allow_html=True)
        b.button(t("cta_try", L), type="primary", key="b_try2", on_click=go, args=("upload",), width="stretch")


# ---------------------------------------------------------------------------
# PAGE 2: upload (one box for everything)
# ---------------------------------------------------------------------------
def add_files():
    """Called when files are dropped: keep them in our own list, then empty the box."""
    new = ss.get(f"up_{ss.up_ver}") or []
    names = {n for n, _ in ss.files}
    for f in new:
        if f.name not in names:
            ss.files.append((f.name, f.getvalue()))
    ss.up_ver += 1


def remove_file(i):
    ss.files.pop(i)


def clear_files():
    ss.files = []


def use_sample():
    ss.files = [(SAMPLE.name, SAMPLE.read_bytes())]
    start_check()


def start_check():
    ss.page = "check"
    ss.need_inspect = True


def size_txt(n):
    return f"{n / 1024:.0f} KB" if n < 1024 ** 2 else f"{n / 1024 ** 2:.1f} MB"


def page_upload():
    st.button(t("back", L), type="tertiary", on_click=go, args=("home",), key="back_u")
    st.markdown(f'<span class="step">{esc(t("step", L, n=1))}</span><div class="ph">{esc(t("up_title", L))}</div>'
                f'<div class="pp">{esc(t("up_sub", L))}</div>', unsafe_allow_html=True)
    left, right = st.columns([1.7, 1], gap="large")
    with left:
        st.file_uploader("files", type=["xlsx", "xls", "csv"], accept_multiple_files=True,
                         key=f"up_{ss.up_ver}", on_change=add_files, label_visibility="collapsed")
        if ss.files:
            with st.container(key="filebox"):
                h1, h2 = st.columns([3, 1], vertical_alignment="center")
                h1.markdown(f'<b>✅ {esc(t("ready", L, n=len(ss.files)))}</b>', unsafe_allow_html=True)
                h2.button(t("btn_clear", L), type="tertiary", on_click=clear_files, key="clr")
                for i, (name, data) in enumerate(ss.files):
                    a, b = st.columns([12, 1], vertical_alignment="center")
                    a.markdown(f'📄 <span class="fname">{esc(name)}</span><span class="fsize">{size_txt(len(data))}</span>',
                               unsafe_allow_html=True)
                    b.button("✕", key=f"rm_{i}_{name}", type="tertiary", on_click=remove_file, args=(i,))
        st.write("")
        c1, c2 = st.columns([1, 1])
        c1.button(t("btn_check", L), type="primary", disabled=not ss.files, on_click=start_check,
                  key="go_check", width="stretch")
        c2.button(t("btn_sample", L), on_click=use_sample, key="sample_u", width="stretch")
        st.markdown(f'<div class="lock">🔒 {esc(t("footer", L))}</div>', unsafe_allow_html=True)
    with right:
        items = [("📋", "what_1", "must"), ("💰", "what_2", "optional"), ("📦", "what_3", "optional")]
        body = "".join(
            f'<div class="wh"><div class="ico" style="background:#F3F6F5;width:38px;height:38px;font-size:1.05rem">{ic}</div>'
            f'<div><b>{esc(t(k, L))}<span class="tag {"t-must" if tag == "must" else "t-opt"}">{esc(t(tag, L))}</span></b>'
            f'<span>{esc(t(k + "d", L))}</span></div></div>' for ic, k, tag in items)
        with st.container(key="side"):
            st.markdown(f'<div class="kicker" style="margin-bottom:6px">{esc(t("what_title", L))}</div>{body}',
                        unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# PAGE 3: check every sheet and every column
# ---------------------------------------------------------------------------
KIND_ICON = {"claims": ("📋", "#E7F6F0"), "payments": ("💰", "#FFF6E5"), "stock": ("📦", "#EEF0FF"),
             "ignore": ("➖", "#F1F3F6")}
KIND_OPTS = ["claims", "payments", "stock", "ignore"]


def run_inspect():
    box = st.empty()
    steps = ["ck_1", "ck_2", "ck_3", "ck_4"]
    for i, k in enumerate(steps):
        box.markdown(f'<div class="loader"><div class="spin"></div><h3>{esc(t(k, L))}</h3>'
                     f'<div style="color:var(--muted)">{i + 1} / {len(steps)}</div></div>', unsafe_allow_html=True)
        if i == 1:
            ss.tables = E.inspect(ss.files)
        time.sleep(0.45)
    box.empty()
    ss.need_inspect = False


def set_kind(i):
    tbl = ss.tables[i]
    tbl["kind"] = ss[f"kind_{i}"]
    E.refresh_mapping(tbl)


def set_col(i, field):
    tbl = ss.tables[i]
    val = ss[f"col_{i}_{field}"]
    tbl["mapping"][field] = None if val == "__none__" else val
    need = E.FILE_FIELDS[tbl["kind"]]["need"]
    tbl["missing"] = [f for f in need if not tbl["mapping"].get(f)]


def table_card(i, tbl):
    kind = tbl["kind"]
    ic, bg = KIND_ICON[kind]
    df = tbl.get("df")
    ok = df is not None and (kind == "ignore" or not tbl["missing"])
    with st.container(border=True, key=f"tc_{i}_{'ok' if ok else 'bad'}"):
        a, b = st.columns([2.2, 1], vertical_alignment="center")
        sub = t("unreadable", L) if df is None else t("rows", L, n=len(df))
        a.markdown(f'<div class="tcard-h"><div class="ic" style="background:{bg}">{ic}</div>'
                   f'<div><b>{esc(tbl["label"])}</b><span>{esc(sub)}</span></div></div>', unsafe_allow_html=True)
        if df is None:
            return
        b.selectbox(t("sheet_is", L), KIND_OPTS, index=KIND_OPTS.index(kind), key=f"kind_{i}",
                    format_func=lambda k: t("k_" + k, L), on_change=set_kind, args=(i,))
        if kind == "ignore":
            st.caption(t("ignored_hint", L))
            return
        fields = E.FILE_FIELDS[kind]["need"] + E.FILE_FIELDS[kind]["nice"]
        chips = []
        for f in fields:
            col = tbl["mapping"].get(f)
            if col:
                chips.append(f'<span class="chip c-ok">✓ {esc(t("f_" + f, L))} <i>← {esc(col)}</i></span>')
            elif f in tbl["missing"]:
                chips.append(f'<span class="chip c-bad">✕ {esc(t("f_" + f, L))}</span>')
        st.markdown(f'<div class="chips">{"".join(chips)}</div>', unsafe_allow_html=True)
        with st.expander(t("fix_cols", L), expanded=not ok):
            st.caption(t("preview", L))
            st.dataframe(df.head(5).astype(str), hide_index=True, width="stretch")
            opts = ["__none__"] + list(df.columns)
            cols = st.columns(2)
            for j, f in enumerate(fields):
                cur = tbl["mapping"].get(f)
                star = " *" if f in E.FILE_FIELDS[kind]["need"] else ""
                cols[j % 2].selectbox(t("f_" + f, L) + star, opts, index=opts.index(cur) if cur in opts else 0,
                                      key=f"col_{i}_{f}", on_change=set_col, args=(i, f),
                                      format_func=lambda c: t("not_in_file", L) if c == "__none__" else str(c))


def page_check():
    st.button(t("back", L), type="tertiary", on_click=go, args=("upload",), key="back_c")
    if not ss.files:
        go("upload")
        st.rerun()
    if ss.get("need_inspect", True) or "tables" not in ss:
        run_inspect()
    tables = ss.tables
    usable = [x for x in tables if x.get("df") is not None and x["kind"] in E.KINDS and not x["missing"]]
    has_main = any(x["kind"] in ("claims", "stock") for x in usable)
    all_ok = has_main and all(x.get("df") is None or x["kind"] == "ignore" or not x["missing"] for x in tables)

    st.markdown(f'<span class="step">{esc(t("step", L, n=2))}</span><div class="ph">{esc(t("ck_title", L))}</div>'
                f'<div class="pp">{esc(t("ck_sub_ok" if all_ok else "ck_sub_fix", L))}</div>', unsafe_allow_html=True)
    for i, tbl in enumerate(tables):
        table_card(i, tbl)

    result = E.build_all(tables, pd.Timestamp(date.today())) if has_main else None
    ss.result = result
    if result:
        n = result["notes"]
        lines = []
        if n["rows_read"]:
            lines.append(t("checked", L, n=n["rows_read"] - n["rows_skipped"]) +
                         (f' · {t("skipped_rows", L, s=n["rows_skipped"])}' if n["rows_skipped"] else ""))
        if n.get("duplicates"):
            lines.append(t("dupes", L, n=n["duplicates"]))
        if n["brands_merged"]:
            pairs = ", ".join(f"{a} → {b}" for a, b in list(n["brands_merged"].items())[:3])
            lines.append(t("merged", L, x=pairs))
        if result["has_claims"]:
            lines.append(t("how_note_" + result["method"], L))
        if lines:
            st.markdown('<div class="notes">' + "".join(f"<div>{esc(x)}</div>" for x in lines) + "</div>",
                        unsafe_allow_html=True)
    else:
        st.error(t("need_main", L))
    st.write("")
    _, c = st.columns([1.4, 1])
    c.button(t("btn_result", L), type="primary", disabled=result is None, on_click=go, args=("result",),
             key="go_result", width="stretch")


# ---------------------------------------------------------------------------
# PAGE 4: the result - short, only what helps the distributor act
# ---------------------------------------------------------------------------
def brand_why(r):
    bits = []
    if r.get("n_claims", 0) > 0 and r.get("n_paid", 0) == 0:
        bits.append(t("why_nopay", L))
    elif pd.notna(r.get("avg_days")):
        bits.append(t("why_days", L, d=int(round(r["avg_days"]))))
    if r.get("n_short", 0) > 0:
        bits.append(t("why_short", L, k=int(r["n_short"]), n=int(r["n_paid"])))
    stt = r.get("sell_through")
    if stt is not None and pd.notna(stt) and stt < 75:
        bits.append(t("why_sold", L, p=int(stt)))
    return " · ".join(bits)


def excel_report(cdf, rep):
    buf = io.BytesIO()
    summary = pd.DataFrame({
        t("c_brand", L): rep["brand"],
        t("tile_pending", L) + " ₹": rep["pending"].round(0).astype(int),
        t("tile_short", L) + " ₹": rep["short"].round(0).astype(int),
        t("tile_unsold", L) + " ₹": rep["unsold"].round(0).astype(int),
        "Total ₹": rep["total_stuck"].round(0).astype(int),
        "Rating": rep["light"].map(lambda v: t("light_" + v, L)),
    })
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        summary.to_excel(w, sheet_name="Summary", index=False)
        if cdf is not None:
            fu = cdf[cdf["status"] != "paid"].sort_values("days_open", ascending=False)
            pd.DataFrame({
                t("c_claim", L): fu["claim_id"], t("c_brand", L): fu["brand"],
                t("c_type", L): fu["claim_type"].map(lambda v: t("t_" + v, L)),
                t("c_status", L): fu["status"].map(lambda v: t("s_" + v, L)),
                t("c_claimed", L): fu["amount_claimed"].round(0).astype(int),
                t("c_paid", L): fu["amount_paid"].round(0).astype(int),
                t("c_due", L): fu["money_due"].round(0).astype(int),
                t("c_date", L): pd.to_datetime(fu["date_raised"]).dt.strftime("%d-%m-%Y"),
                t("c_days", L): fu["days_open"].astype(int),
            }).to_excel(w, sheet_name="Follow-up", index=False)
        for ws in w.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = max(12, max(len(str(c.value or "")) for c in col) + 2)
    return buf.getvalue()


def action_card(rank, r, cdf):
    due = r["pending"] + r["short"]
    if due >= r["unsold"] and cdf is not None:
        mine = cdf[(cdf["brand"] == r["brand"]) & (cdf["status"] != "paid")].sort_values("days_open", ascending=False)
        amt, n, d = due, len(mine), int(mine["days_open"].max()) if len(mine) else 0
        detail = t("act_claims", L, n=n, d=d)
        do = t("act_claims_do", L)
        ids = ", ".join(mine["claim_id"].astype(str).head(5)) + (" …" if n > 5 else "")
        oldest = pd.to_datetime(mine["date_raised"]).min().strftime("%d-%m-%Y") if n else "-"
        msg = t("wa_claims", L, b=r["brand"], n=n, x=money(amt, L), date=oldest, ids=ids)
    else:
        amt = r["unsold"]
        cases = int(r.get("unsold_cases", 0) or 0)
        detail = t("act_stock", L, n=cases)
        do = t("act_stock_do", L)
        msg = t("wa_stock", L, b=r["brand"], n=cases, x=money(amt, L))
    return (f'<div class="act"><div class="top"><span class="rank">{rank}</span>'
            f'<span class="pill p-{r["light"]}">{esc(t("light_" + r["light"], L))}</span></div>'
            f'<div class="b">{esc(r["brand"])}</div><div class="amt">{money(amt, L)}</div>'
            f'<div class="d">{esc(detail)}</div><div class="do">{esc(do)}</div>'
            f'<a class="wa" href="{wa_link(msg)}" target="_blank">{WA_ICON}{esc(t("btn_wa", L))}</a></div>')


def page_result():
    res = ss.get("result")
    if not res:
        go("upload")
        st.rerun()
    cdf, rep = res["cdf"], res["rep"]
    p, s, u = rep["pending"].sum(), rep["short"].sum(), rep["unsold"].sum()
    total = p + s + u
    n_brands = int((rep["total_stuck"] > 0).sum())

    st.button(t("back", L), type="tertiary", on_click=go, args=("check",), key="back_r")
    st.markdown(f'<div class="rhead"><div class="kicker">{esc(t("r_kicker", L))}</div>'
                f'<div class="rbig">{esc(t("r_head", L, x="§")).replace("§", "<em>" + money(total, L) + "</em>")}</div>'
                f'<div class="rsub">{esc(t("r_sub", L, b=n_brands))}</div>{split_bar(p, s, u)}</div>',
                unsafe_allow_html=True)

    n_pending = int((cdf["status"] == "pending").sum()) if cdf is not None else 0
    n_short = int((cdf["status"] == "short").sum()) if cdf is not None else 0
    tiles = [("#E5484D", "tile_pending", p, t("n_claims", L, n=n_pending) if cdf is not None else t("no_data", L)),
             ("#F59E0B", "tile_short", s, t("n_claims", L, n=n_short) if cdf is not None else t("no_data", L)),
             ("#6366F1", "tile_unsold", u, t("n_cases", L, n=int(rep["unsold_cases"].sum())) if res["has_stock"]
              else t("no_data", L))]
    st.markdown('<div class="tiles">' + "".join(
        f'<div class="tile"><div class="l"><i class="dot" style="background:{c}"></i>{esc(t(k, L))}</div>'
        f'<div class="v">{money(v, L)}</div><div class="s">{esc(sub)}</div></div>' for c, k, v, sub in tiles) + "</div>",
        unsafe_allow_html=True)

    if cdf is not None:
        old = cdf.loc[(cdf["status"] != "paid") & (cdf["days_open"] > 90), "money_due"].sum()
        if old > 0:
            st.markdown(f'<div class="warn">⚠️ {esc(t("old_warn", L, x=money(old, L)))}</div>', unsafe_allow_html=True)

    # --- do these first ---
    top = rep[rep["total_stuck"] > 0].head(3)
    st.markdown(f'<div class="h3">{esc(t("act_title", L))}</div><div class="h3s">{esc(t("act_sub", L))}</div>',
                unsafe_allow_html=True)
    cols = st.columns(3)
    for k, (_, r) in enumerate(top.iterrows()):
        cols[k].markdown(action_card(k + 1, r, cdf), unsafe_allow_html=True)

    # --- brand report card ---
    st.markdown(f'<div class="h3">{esc(t("card_title", L))}</div><div class="h3s">{esc(t("card_sub", L))}</div>',
                unsafe_allow_html=True)
    show = rep.head(7)
    rows = "".join(
        f'<div class="brow"><span class="pill p-{r["light"]}" style="margin:0;min-width:62px;text-align:center">'
        f'{esc(t("light_" + r["light"], L))}</span><span class="nm">{esc(r["brand"])}</span>'
        f'<span class="why">{esc(brand_why(r))}</span><span class="money">{money(r["total_stuck"], L)}</span></div>'
        for _, r in show.iterrows())
    more = f'<div class="more">{esc(t("more_brands", L, n=len(rep) - len(show)))}</div>' if len(rep) > len(show) else ""
    st.markdown(f'<div class="blist">{rows}{more}</div>', unsafe_allow_html=True)
    st.write("")
    st.download_button(t("dl", L), excel_report(cdf, rep), f"{APP_NAME}_money_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="dl")

    # --- turn them into a customer ---
    st.markdown(f'<div class="cta"><div><h3>{esc(t("cta_title", L))}</h3><p>{esc(t("cta_sub", L))}</p></div>'
                f'<a class="wa" href="{wa_link(t("wa_contact", L, x=money(total, L)), CONTACT_WHATSAPP)}" '
                f'target="_blank">{WA_ICON}{esc(t("cta_btn", L))}</a></div>', unsafe_allow_html=True)
    st.write("")
    _, c, _ = st.columns([1, 1, 1])
    c.button(t("again", L), on_click=lambda: (clear_files(), go("upload")), key="again", width="stretch")


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
L = LANGS.get(ss.lang_pick or ss.lang_last, "hg")
css(L)
L = top_bar()
{"home": page_home, "upload": page_upload, "check": page_check, "result": page_result}[ss.page]()
st.markdown(f'<div class="foot"><b>{APP_NAME}</b> · {esc(t("footer", L))}</div>', unsafe_allow_html=True)
