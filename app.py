import base64
import math
from collections import Counter

import matplotlib.pyplot as plt
import streamlit as st

import model as m

st.set_page_config(
    page_title="إخفاء البيانات واسترجاعها بتحويل موبيوس",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _background_uri():
    circles = []
    for n in range(1, 9):
        r = 190 / n
        for cx, cy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            circles.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-400 -400 800 800" fill="none" '
        'stroke="#3b5b8c" stroke-width="1.2" opacity="0.13">'
        + "".join(circles)
        + '<path d="M-400 0H400M0-400V400"/></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _theme():
    try:
        t = st.context.theme.type
        return t if t in ("light", "dark") else None
    except Exception:
        return None


THEME = _theme()
IS_DARK = THEME == "dark"

LIGHT = """--bg:#fafafa;--text:#1f2937;--muted:#6b7280;--card:#ffffff;--border:#e5e7eb;
--accent:#3b5b8c;--accent-text:#3b5b8c;--cell:#f3f4f6;--input:#ffffff;--tab:#4b5563;
--err-bg:#fee2e2;--err-bd:#dc2626;--ok-bg:#dcfce7;--ok-bd:#16a34a;
--warn-bg:#fef3c7;--warn-bd:#d97706;--info-bg:#dbeafe;--info-bd:#2563eb;"""
DARK = """--bg:#0e1117;--text:#e5e7eb;--muted:#9ca3af;--card:#1a1f2b;--border:#374151;
--accent:#3b5b8c;--accent-text:#8fb3f0;--cell:#232a38;--input:#1a1f2b;--tab:#9ca3af;
--err-bg:#450a0a;--err-bd:#f87171;--ok-bg:#052e16;--ok-bd:#4ade80;
--warn-bg:#451a03;--warn-bd:#fbbf24;--info-bg:#172554;--info-bd:#60a5fa;"""

if THEME == "dark":
    VARS = f":root{{{DARK}color-scheme:dark;}}"
elif THEME == "light":
    VARS = f":root{{{LIGHT}color-scheme:light;}}"
else:
    VARS = (f":root{{{LIGHT}color-scheme:light dark;}}"
            f"@media (prefers-color-scheme: dark){{:root{{{DARK}}}}}")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
__VARS__

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp span {direction: rtl; text-align: right;}
[data-testid="stDataFrame"], [data-testid="stDataFrame"] * {direction: ltr !important;}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {direction: rtl; text-align: right;}
[data-testid="stSidebar"][aria-expanded="false"],
[data-testid="stSidebar"][aria-expanded="false"] * {
    display: none !important; width: 0 !important; min-width: 0 !important;
    border: none !important; box-shadow: none !important;
}
[data-testid="stSidebarResizeHandle"],
[data-testid="stSidebar"] > div:last-child {display: none !important;}

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp button {font-family: 'Cairo', sans-serif;}
.stApp {background: var(--bg) url("__BG__") no-repeat fixed left -220px bottom -220px / 780px;
    color: var(--text);}
.stApp h1, .stApp h2, .stApp h3, .stApp [data-testid="stMain"] p,
.stApp [data-testid="stMain"] label, .stApp [data-testid="stMain"] span {color: var(--text);}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1050px; padding-top: 2.5rem;}

.hero {text-align: center; border-bottom: 3px double var(--accent-text);
    margin-bottom: 30px; padding-bottom: 16px;}
.stApp .hero h1 {font-size: clamp(1.4rem, 2.8vw, 2rem); font-weight: 700;
    line-height: 1.6; margin: 0; padding: 0; text-align: center;}
.stApp [data-testid="stMain"] .hero p {color: var(--muted); margin: 6px 0 0; text-align: center;}
.stApp [data-testid="stMain"] .hero p.org {color: var(--accent-text); font-weight: 600;
    letter-spacing: 0; margin: 0 0 6px;}

.stTextInput [data-baseweb="input"] {background: var(--input); border: 1px solid var(--border);
    border-radius: 8px;}
.stTextInput [data-baseweb="input"]:focus-within {border-color: var(--accent-text);}
.stTextInput input {background: var(--input); color: var(--text);}
.stButton button {background: #3b5b8c; border: none; border-radius: 8px; padding: .5rem 2rem;}
.stButton button:hover {background: #2f4970;}
.stApp .stButton button p {color: #fff !important; font-weight: 600;}

.stTabs [data-baseweb="tab-list"] {direction: rtl; gap: 28px; justify-content: center;
    border-bottom: 1px solid var(--border);}
.stTabs [data-baseweb="tab"] p {color: var(--tab) !important;}
.stTabs [aria-selected="true"] p {color: var(--accent-text) !important; font-weight: 700;}
.stTabs [data-baseweb="tab-highlight"] {background: var(--accent-text);}
.stTabs [data-baseweb="tab-panel"] {padding-top: 18px;}

[data-testid="stMetric"], [data-testid="stExpander"] details {background: var(--card);
    border: 1px solid var(--border) !important; border-radius: 10px;}
[data-testid="stMetric"] {padding: 14px 18px;}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"],
[data-testid="stMetricValue"] *, [data-testid="stMetricLabel"] *,
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {color: var(--text) !important;}

.result {direction: rtl; text-align: right; font-size: 1.3rem; background: var(--card);
    border: 1px solid var(--border); border-radius: 10px; padding: 14px 18px;
    margin-bottom: 14px; word-break: break-word; color: var(--text);}

[data-testid="stSidebar"] {background: var(--card); border-left: 1px solid var(--border);}
.stApp [data-testid="stSidebar"] :is(h2, h3, p, label, span) {color: var(--text);}
.stApp .katex, .stApp .katex * {direction: ltr !important;}
.stApp [data-testid="stSidebar"] .side-title {background: #3b5b8c; color: #fff;
    text-align: center; font-weight: 700; border-radius: 8px; padding: 6px; margin: 6px 0;}
.grid {display: flex; flex-direction: column; gap: 4px; direction: ltr;}
.cell {display: flex; justify-content: space-between; align-items: center; gap: 8px;
    background: var(--cell); border: 1px solid var(--border); border-radius: 6px;
    padding: 3px 8px; overflow-x: auto;}
.stApp [data-testid="stSidebar"] .cell span {direction: ltr; white-space: nowrap;
    font-family: monospace; font-size: .75rem;}
.stApp [data-testid="stSidebar"] .cell span.name {color: var(--accent-text); font-weight: 700;}

/* hide the whole sidebar when it is collapsed */
.stApp [data-testid="stSidebar"][aria-expanded="false"],
.stApp:has([data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"],
.stApp:has([data-testid="stSidebarCollapsedControl"]) [data-testid="stSidebar"]
    {display: none !important;}

/* سهم الشريط الجانبي */
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"] button,
header[data-testid="stHeader"] button {
    display: inline-flex !important; visibility: visible !important; opacity: 1 !important;
    color: var(--text) !important; background: var(--card) !important;
    border: 1px solid var(--border) !important; border-radius: 8px !important;
    z-index: 999999 !important;
}
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stExpandSidebarButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg,
header[data-testid="stHeader"] button svg {color: var(--text) !important; fill: var(--text) !important;}

/* رسائل الخطأ والنجاح والتنبيه والمعلومة */
[data-testid="stAlert"] {background: var(--cell) !important; border: 1px solid var(--border) !important;
    border-radius: 10px !important;}
[data-testid="stAlert"] * {color: var(--text) !important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
    background: var(--err-bg) !important; border-color: var(--err-bd) !important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
    background: var(--ok-bg) !important; border-color: var(--ok-bd) !important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {
    background: var(--warn-bg) !important; border-color: var(--warn-bd) !important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
    background: var(--info-bg) !important; border-color: var(--info-bd) !important;}
</style>
"""

st.markdown(CSS.replace("__VARS__", VARS).replace("__BG__", _background_uri()), unsafe_allow_html=True)

st.markdown(
    """
    <div class="hero">
        <p class="org">جامعة مصراتة · قسم الرياضيات</p>
        <h1> إخفاء البيانات واسترجاعها باستخدام تحويل موبيوس في المستوى المركب</h1>
        <p>إخفاء النص كنقاط مركبة ثم استرجاعه بدون تشفير.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="side-title">معاملات النموذج</div>', unsafe_allow_html=True)
    st.latex(r"f(z)=\frac{az+b}{cz+d}")
    params = [("k", m.k), ("M", m.M), ("a", m.A), ("b", m.B), ("c", m.C), ("d", m.D)]
    cells = "".join(
        f'<div class="cell"><span class="name">{name}</span><span>{value}</span></div>'
        for name, value in params
    )
    cells += (
        '<div class="cell wide"><span class="name">|ad − bc|=</span>'
        f"<span>{abs(m.MOBIUS_DETERMINANT):.6f}</span></div>"
    )
    st.markdown(f'<div class="grid">{cells}</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-title">إختبارات  الرفض</div>', unsafe_allow_html=True)
    noise = st.radio(
        "التشويش المضاف للنقاط",
        options=[0.0, 1e-8, 1e-7, 1e-6, 1e-5],
        index=0,
        format_func=lambda x: f"{x:.0e}" if x else "بدون تشويش",
    )
    st.markdown('<div class="side-title">حالات الرفض</div>', unsafe_allow_html=True)
    drop_last = st.checkbox("نقص عدد النقاط")
    break_padding = st.checkbox("بتات حشو غير صحيحة")
    change_length = st.checkbox("إدخال طول بتات غير صحيح")
    wrong_length = st.number_input(
        "الطول المُعطى L (بالبت)", min_value=0, value=7, step=1, disabled=not change_length
    )

text = st.text_input("النص المراد إخفاؤه", value="")

if st.button("إخفاء واسترجاع", type="primary"):
    if not text:
        st.warning("الرجاء إدخال نص.")
        st.stop()

    data = text.encode("utf-8")
    points, bit_length = m.geometric_encode(data)
    bits = m.bytes_to_bits(data)
    padded_bits, padding = m.pad_bits(bits)

    tab1, tab2, tab3, tab4 = st.tabs(["الترميز", "النقاط المخفية", "الاسترجاع", "الرسم"])

    with tab1:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("عدد البايتات", len(data), border=True)
        c2.metric("عدد البتات (L)", bit_length, border=True)
        c3.metric("عدد النقاط (N)", len(points), border=True)
        c4.metric("بتات الحشو", padding, border=True)

    with tab2:
        with st.expander("عرض جدول النقاط", expanded=True):
            groups = [padded_bits[i:i + m.k] for i in range(0, len(padded_bits), m.k)]
            table = [
                {
                    "الرقم": i + 1,
                    "المجموعة": g,
                    "الحالة z": f"{m.CODEBOOK[g].real:.0f}{m.CODEBOOK[g].imag:+.0f}i",
                    "النقطة المخفية f(z)": f"{p.real:.6f}{p.imag:+.6f}i",
                }
                for i, (g, p) in enumerate(zip(groups, points))
            ]
            st.dataframe(table, use_container_width=True, hide_index=True)

    received = list(points)
    length = bit_length
    if break_padding and padding > 0:
        changed = padded_bits[-m.k:][:-1] + "1"
        received[-1] = m.mobius(m.CODEBOOK[changed])
    if change_length:
        length = int(wrong_length)
    if noise:
        received = m.add_noise(received, noise)
    if drop_last and received:
        received = received[:-1]
    rejected = False

    with tab3:
        try:
            recovered = m.geometric_decode(received, length)
            recovered_text = recovered.decode("utf-8")
            st.markdown(f'<div class="result">{recovered_text}</div>', unsafe_allow_html=True)
            if recovered == data:
                st.success("نجح الاسترجاع: النص المسترجع مطابق للأصل.")
            else:
                st.error("فشل الاسترجاع: النص المسترجع مختلف عن الأصل.")
            states = [m.mobius_inverse(p) for p in received]
            expected = m.bits_to_states(bits)
            errors = [abs(x - y) for x, y in zip(states, expected)]
            worst = max(errors)
            if worst == 0:
                err_html = "0"
            else:
                exp = math.floor(math.log10(worst))
                mant = worst / 10 ** exp
                err_html = f"{mant:.3f} × 10<sup>{exp}</sup>"
            st.markdown(
                f'أقصى خطأ في الاسترجاع: <span style="direction:ltr; unicode-bidi:isolate; font-size:1.1rem;">{err_html}</span>',
                unsafe_allow_html=True,
            )
        except (ValueError, TypeError) as error:
            rejected = True
            st.error(f"رُفضت البيانات — {type(error).__name__}: {error}")

    with tab4:
        if rejected:
            st.info("لا يوجد رسم: رُفضت البيانات.")
        else:
            grp = [padded_bits[i:i + m.k] for i in range(0, len(padded_bits), m.k)]
            counts = Counter(grp)
            labels = list(m.CODEBOOK.keys())
            if IS_DARK:
                colors = ["#7aa2e0", "#a5c4f0", "#cbd5e1", "#e0b48a", "#7fc4a5", "#c9a0c6", "#e5c866", "#94a3b8"] * len(labels)
                FG, BG = "#e5e7eb", "#0e1117"
            else:
                colors = ["#3b5b8c", "#7a9cc6", "#8a8f98", "#b08968", "#5f8575", "#9d7a9a", "#c2a14d", "#4b5563"] * len(labels)
                FG, BG = "#1f2937", "#ffffff"

            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8), facecolor=BG)

            for ax, fn, title in (
                (ax1, lambda z: z, "Before: states z"),
                (ax2, m.mobius, "After: hidden points f(z)"),
            ):
                for g, c in counts.items():
                    p = fn(m.CODEBOOK[g])
                    ax.scatter(p.real, p.imag, s=60 + 50 * c,
                               color=colors[labels.index(g)], alpha=0.85)
                    ax.annotate(f"{g} x{c}", (p.real, p.imag),
                                textcoords="offset points", xytext=(8, 8), fontsize=9,
                                color=FG)
                ax.set_facecolor(BG)
                ax.set_title(title, fontweight="bold", color=FG)
                ax.spines[["top", "right"]].set_visible(False)
                for sp in ax.spines.values():
                    sp.set_color(FG)
                ax.set_xlabel("Re", color=FG)
                ax.set_ylabel("Im", color=FG)
                ax.tick_params(colors=FG)
                ax.axhline(0, color="gray", lw=0.5)
                ax.axvline(0, color="gray", lw=0.5)
                ax.grid(alpha=0.3)

            if noise:
                ax2.scatter([p.real for p in received], [p.imag for p in received],
                            color=FG, marker="x", s=25, label="received (noisy)")
                ax2.legend(fontsize=8, facecolor=BG, labelcolor=FG)

            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
