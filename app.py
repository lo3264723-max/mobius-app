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

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');

    .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3,
    .stApp h4, .stApp span, .stApp input, .stApp button {
        font-family: 'Cairo', sans-serif;
    }

    .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3,
    .stApp h4, .stApp span {
        direction: rtl;
        text-align: right;
    }

    [data-testid="stDataFrame"], [data-testid="stDataFrame"] * {
        direction: ltr !important;
    }

    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
        direction: rtl;
        text-align: right;
    }

    /* إبقاء زر/سهم فتح وإغلاق الشريط الجانبي ظاهراً وواضحاً في الوضعين */
    header[data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stExpandSidebarButton"],
    button[kind="header"] {
        display: inline-flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        color: #1f2937 !important;
        background-color: rgba(255, 255, 255, 0.92) !important;
        border: 1px solid rgba(59, 91, 140, 0.35) !important;
        border-radius: 8px !important;
        z-index: 999999 !important;
    }

    [data-testid="stSidebarCollapseButton"] svg,
    [data-testid="stSidebarCollapsedControl"] svg,
    [data-testid="stExpandSidebarButton"] svg {
        color: #1f2937 !important;
        fill: #1f2937 !important;
    }

    .stApp {
        background: #fafafa url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii00MDAgLTQwMCA4MDAgODAwIiBmaWxsPSJub25lIiBzdHJva2U9IiMzYjViOGMiIHN0cm9rZS13aWR0aD0iMS4yIiBvcGFjaXR5PSIwLjEzIj48Y2lyY2xlIGN4PSIxOTAuMCIgY3k9IjAuMCIgcj0iMTkwLjAiLz48Y2lyY2xlIGN4PSItMTkwLjAiIGN5PSIwLjAiIHI9IjE5MC4wIi8+PGNpcmNsZSBjeD0iMC4wIiBjeT0iMTkwLjAiIHI9IjE5MC4wIi8+PGNpcmNsZSBjeD0iMC4wIiBjeT0iLTE5MC4wIiByPSIxOTAuMCIvPjxjaXJjbGUgY3g9Ijk1LjAiIGN5PSIwLjAiIHI9Ijk1LjAiLz48Y2lyY2xlIGN4PSItOTUuMCIgY3k9IjAuMCIgcj0iOTUuMCIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9Ijk1LjAiIHI9Ijk1LjAiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItOTUuMCIgcj0iOTUuMCIvPjxjaXJjbGUgY3g9IjYzLjMiIGN5PSIwLjAiIHI9IjYzLjMiLz48Y2lyY2xlIGN4PSItNjMuMyIgY3k9IjAuMCIgcj0iNjMuMyIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjYzLjMiIHI9IjYzLjMiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItNjMuMyIgcj0iNjMuMyIvPjxjaXJjbGUgY3g9IjQ3LjUiIGN5PSIwLjAiIHI9IjQ3LjUiLz48Y2lyY2xlIGN4PSItNDcuNSIgY3k9IjAuMCIgcj0iNDcuNSIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjQ3LjUiIHI9IjQ3LjUiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItNDcuNSIgcj0iNDcuNSIvPjxjaXJjbGUgY3g9IjM4LjAiIGN5PSIwLjAiIHI9IjM4LjAiLz48Y2lyY2xlIGN4PSItMzguMCIgY3k9IjAuMCIgcj0iMzguMCIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjM4LjAiIHI9IjM4LjAiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItMzguMCIgcj0iMzguMCIvPjxjaXJjbGUgY3g9IjMxLjciIGN5PSIwLjAiIHI9IjMxLjciLz48Y2lyY2xlIGN4PSItMzEuNyIgY3k9IjAuMCIgcj0iMzEuNyIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjMxLjciIHI9IjMxLjciLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItMzEuNyIgcj0iMzEuNyIvPjxjaXJjbGUgY3g9IjI3LjEiIGN5PSIwLjAiIHI9IjI3LjEiLz48Y2lyY2xlIGN4PSItMjcuMSIgY3k9IjAuMCIgcj0iMjcuMSIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjI3LjEiIHI9IjI3LjEiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItMjcuMSIgcj0iMjcuMSIvPjxjaXJjbGUgY3g9IjIzLjgiIGN5PSIwLjAiIHI9IjIzLjgiLz48Y2lyY2xlIGN4PSItMjMuOCIgY3k9IjAuMCIgcj0iMjMuOCIvPjxjaXJjbGUgY3g9IjAuMCIgY3k9IjIzLjgiIHI9IjIzLjgiLz48Y2lyY2xlIGN4PSIwLjAiIGN5PSItMjMuOCIgcj0iMjMuOCIvPjxwYXRoIGQ9Ik0tNDAwIDBINDAwTTAtNDAwVjQwMCIvPjwvc3ZnPg==") no-repeat fixed left -220px bottom -220px / 780px;
        color: #1f2937;
    }

    .stApp h1, .stApp h2, .stApp h3, .stApp [data-testid="stMain"] p,
    .stApp [data-testid="stMain"] label {
        color: #1f2937;
    }

    .block-container {
        max-width: 1050px;
        padding-top: 2.5rem;
    }

    .hero {
        text-align: center;
        border-bottom: 3px double #3b5b8c;
        margin-bottom: 30px;
        padding-bottom: 16px;
    }
    .stApp .hero h1 {
        font-size: clamp(1.4rem, 2.8vw, 2rem);
        font-weight: 700;
        line-height: 1.6;
        margin: 0;
        padding: 0;
        text-align: center;
    }
    .stApp [data-testid="stMain"] .hero p {
        color: #6b7280;
        margin: 6px 0 0;
        text-align: center;
    }
    .stApp [data-testid="stMain"] .hero p.org {
        color: #3b5b8c;
        font-weight: 600;
        margin: 0 0 6px;
    }

    .stTextInput [data-baseweb="input"] {
        background: #fff;
        border: 1px solid #d1d5db;
        border-radius: 8px;
    }
    .stTextInput [data-baseweb="input"]:focus-within {
        border-color: #3b5b8c;
    }
    .stTextInput input {
        background: #fff;
        color: #1f2937;
    }

    .stButton button {
        background: #3b5b8c;
        border: none;
        border-radius: 8px;
        padding: .5rem 2rem;
    }
    .stButton button:hover {
        background: #2f4970;
    }
    .stApp .stButton button p {
        color: #fff !important;
        font-weight: 600;
    }

    .stTabs [data-baseweb="tab-list"] {
        direction: rtl;
        gap: 28px;
        justify-content: center;
        border-bottom: 1px solid #e5e7eb;
    }
    .stTabs [aria-selected="true"] p {
        color: #3b5b8c !important;
        font-weight: 700;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background: #3b5b8c;
    }
    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 18px;
    }

    [data-testid="stMetric"], [data-testid="stExpander"] details {
        background: #fff;
        border: 1px solid #e5e7eb !important;
        border-radius: 10px;
    }
    [data-testid="stMetric"] {
        padding: 14px 18px;
    }

    .result {
        direction: rtl;
        text-align: right;
        font-size: 1.3rem;
        background: #fff;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 14px;
        word-break: break-word;
        color: #1f2937;
    }

    /* صناديق التنبيه والخطأ والنجاح: تباين واضح في الوضعين الفاتح والمظلم */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
        border-width: 1px !important;
        border-style: solid !important;
    }
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: inherit !important;
    }
    div[data-baseweb="notification"][kind="error"],
    [data-testid="stAlert"][data-baseweb="notification"] {
        background-color: #fee2e2 !important;
        border-color: #dc2626 !important;
        color: #7f1d1d !important;
    }
    div[data-baseweb="notification"][kind="info"] {
        background-color: #dbeafe !important;
        border-color: #2563eb !important;
        color: #1e3a8a !important;
    }
    div[data-baseweb="notification"][kind="warning"] {
        background-color: #fef3c7 !important;
        border-color: #d97706 !important;
        color: #78350f !important;
    }
    div[data-baseweb="notification"][kind="positive"] {
        background-color: #dcfce7 !important;
        border-color: #16a34a !important;
        color: #14532d !important;
    }

    [data-testid="stSidebar"] {
        background: #fff;
        border-left: 1px solid #e5e7eb;
    }
    .stApp [data-testid="stSidebar"] :is(h2, h3, p, label, span) {
        color: #1f2937;
    }
    .stApp .katex, .stApp .katex * {
        direction: ltr !important;
    }
    .stApp [data-testid="stSidebar"] .side-title {
        background: #3b5b8c;
        color: #fff;
        text-align: center;
        font-weight: 700;
        border-radius: 8px;
        padding: 6px;
        margin: 6px 0;
    }
    .grid {
        display: flex;
        flex-direction: column;
        gap: 4px;
        direction: ltr;
    }
    .cell {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        background: #f3f4f6;
        border: 1px solid #e5e7eb;
        border-radius: 6px;
        padding: 3px 8px;
        overflow-x: auto;
    }
    .stApp [data-testid="stSidebar"] .cell span {
        direction: ltr;
        white-space: nowrap;
        font-family: monospace;
        font-size: .75rem;
    }
    .stApp [data-testid="stSidebar"] .cell span.name {
        color: #3b5b8c;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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
            colors = ["#38BDF8", "#FBBF24", "#34D399", "#C084FC", "#FB7185", "#60A5FA", "#A3E635", "#F97316"] * len(labels)
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8))

            for ax, fn, title in (
                (ax1, lambda z: z, "Before: states z"),
                (ax2, m.mobius, "After: hidden points f(z)"),
            ):
                for g, c in counts.items():
                    p = fn(m.CODEBOOK[g])
                    ax.scatter(
                        p.real,
                        p.imag,
                        s=60 + 50 * c,
                        color=colors[labels.index(g)],
                        alpha=0.9,
                        edgecolors="#1e293b",
                        linewidths=0.6,
                    )
                    ax.annotate(
                        f"{g} x{c}",
                        (p.real, p.imag),
                        textcoords="offset points",
                        xytext=(8, 8),
                        fontsize=9,
                    )
                ax.set_title(title, fontweight="bold", color="#1f2937")
                ax.spines[["top", "right"]].set_visible(False)
                ax.set_xlabel("Re")
                ax.set_ylabel("Im")
                ax.axhline(0, color="gray", lw=0.5)
                ax.axvline(0, color="gray", lw=0.5)
                ax.grid(alpha=0.3)

            if noise:
                ax2.scatter(
                    [p.real for p in received],
                    [p.imag for p in received],
                    color="black",
                    marker="x",
                    s=25,
                    label="received (noisy)",
                )
                ax2.legend(fontsize=8)

            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
