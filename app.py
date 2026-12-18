# -*- coding: utf-8 -*-
"""
RO-2022 — Palamarchuk Calculator
Вебдодаток Streamlit для розрахунку одноступеневих і двоступеневих систем зворотного осмосу.
Виконавець: Паламарчук Роман Вікторович, ХН-31.
"""

import io
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


# ==============================================================================
# 1. НАЛАШТУВАННЯ СТОРІНКИ ТА СТИЛІЗАЦІЯ (ТЕМНО-СИНІ ТА БІРЮЗОВІ КОЛЬОРИ)
# ==============================================================================
st.set_page_config(
    page_title="RO-2022 — Palamarchuk Calculator",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    /* Основний фон додатка */
    .stApp {
        background-color: #071426;
        color: #E2F1F8;
    }

    /* Бічна панель */
    [data-testid="stSidebar"] {
        background-color: #0B1D36;
        border-right: 1px solid #134E5E;
    }
    [data-testid="stSidebar"] * {
        color: #E2F1F8;
    }

    /* Заголовки */
    h1, h2, h3, h4 {
        color: #2EE6D6 !important;
        font-weight: 700;
    }

    /* Банер шапки */
    .hero-banner {
        background: linear-gradient(135deg, #0B1D36 0%, #0E2F44 60%, #114B5F 100%);
        border: 1px solid #1CA39E;
        border-radius: 14px;
        padding: 22px 28px;
        margin-bottom: 20px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 2.0rem;
        font-weight: 800;
        color: #2EE6D6;
        margin: 0 0 6px 0;
        letter-spacing: 0.3px;
    }
    .hero-subtitle {
        font-size: 1.0rem;
        color: #B8DCE8;
        margin: 0;
    }
    .hero-badge {
        display: inline-block;
        margin-top: 10px;
        padding: 4px 12px;
        border-radius: 999px;
        background-color: rgba(46, 230, 214, 0.14);
        border: 1px solid #2EE6D6;
        color: #2EE6D6;
        font-size: 0.85rem;
        font-weight: 600;
    }

    /* Картки KPI */
    .kpi-card {
        background-color: #0D233E;
        border: 1px solid #165B6D;
        border-top: 3px solid #2EE6D6;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #96C5D7;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.45rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #2EE6D6;
        margin-top: 2px;
    }

    /* Статус-блоки балансу та умов */
    .status-ok {
        background-color: rgba(20, 184, 166, 0.15);
        border: 1px solid #2EE6D6;
        border-radius: 10px;
        padding: 14px 18px;
        color: #A7F3D0;
        font-weight: 600;
    }
    .status-warn {
        background-color: rgba(245, 158, 11, 0.15);
        border: 1px solid #F59E0B;
        border-radius: 10px;
        padding: 14px 18px;
        color: #FDE68A;
        font-weight: 600;
    }
    .status-err {
        background-color: rgba(239, 68, 68, 0.15);
        border: 1px solid #EF4444;
        border-radius: 10px;
        padding: 14px 18px;
        color: #FCA5A5;
        font-weight: 600;
    }

    /* Кнопки */
    .stButton > button, .stDownloadButton > button {
        background-color: #14919B !important;
        color: #FFFFFF !important;
        border: 1px solid #2EE6D6 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #1CB5B2 !important;
        color: #071426 !important;
    }

    /* Вкладки */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #0B1D36;
        border: 1px solid #164E63;
        border-radius: 8px 8px 0 0;
        color: #B8DCE8;
        padding: 8px 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #114B5F !important;
        border-color: #2EE6D6 !important;
        color: #2EE6D6 !important;
        font-weight: 700;
    }

    /* Таблиці */
    [data-testid="stDataFrame"] {
        border: 1px solid #165B6D;
        border-radius: 8px;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==============================================================================
# 2. МАТЕМАТИЧНІ ФУНКЦІЇ ВИХІДНОГО КОДУ RO-2022
# ==============================================================================
def zmishyvach(Gr: float, Ck: float, Ci: float, Gv: float) -> tuple[float, float]:
    """Змішувач рециркуляту (Gr, Ck) зі свіжою водою (Gi, Ci)."""
    if Gv == 0:
        return 0.0, 0.0
    Gi = Gv - Gr
    Cv = (Gr * Ck + Gi * Ci) / Gv
    return Gi, Cv


def rozdiluvach(Gk: float, Xr: float) -> tuple[float, float]:
    """Розділювач концентрату Gk на рециркулят Gr та скид Gs."""
    Gr = Gk * Xr
    Gs = Gk - Gr
    return Gr, Gs


def membrana(Gv: float, Cv: float, Xz: float, Xp: float) -> tuple[float, float, float, float]:
    """Розрахунок мембранного елемента: перміат (Gp, Cp) і концентрат (Gk, Ck)."""
    Gp = Gv * Xp
    Gk = Gv - Gp
    Cp = Cv * (1.0 - Xz)
    if Gk == 0:
        Ck = 0.0
    else:
        Ck = (Gv * Cv - Gp * Cp) / Gk
    return Gp, Cp, Gk, Ck


def zmish2(Gr1: float, Ck1: float, Gr2: float, Ck2: float) -> tuple[float, float]:
    """
    Змішувач двох потоків рециркуляції для двоступеневої схеми.
    Захист від ділення на нуль у випадку відсутності рециркуляції (Gr1 + Gr2 == 0).
    """
    Gr = Gr1 + Gr2
    if Gr == 0:
        return 0.0, 0.0
    Ck = (Gr1 * Ck1 + Gr2 * Ck2) / Gr
    return Gr, Ck


# ==============================================================================
# 3. АЛГОРИТМИ ІТЕРАЦІЙНИХ РОЗРАХУНКІВ
# ==============================================================================
def run_single_stage(
    Ci: float,
    Gv: float,
    Xz: float,
    Xp: float,
    Xr: float,
    cv_mult: float,
    iterations: int,
) -> dict:
    """Розрахунок одноступеневої системи зворотного осмосу."""
    Cv = cv_mult * Ci
    history = []

    Gp = Cp = Gk = Ck = Gr = Gs = Gi = 0.0

    for step in range(1, iterations + 1):
        Cv_used = Cv
        Gp, Cp, Gk, Ck = membrana(Gv, Cv, Xz, Xp)
        Gr, Gs = rozdiluvach(Gk, Xr)
        Gi, Cv = zmishyvach(Gr, Ck, Ci, Gv)

        history.append(
            {
                "Ітерація": step,
                "Cv": Cv_used,
                "Cp": Cp,
                "Ck": Ck,
                "Gi": Gi,
                "Gp": Gp,
                "Gk": Gk,
                "Gr": Gr,
                "Gs": Gs,
            }
        )

    # Після N оновлень перевіряємо потоки при одному й тому самому Cv.
    Gp, Cp, Gk, Ck = membrana(Gv, Cv, Xz, Xp)
    Gr, Gs = rozdiluvach(Gk, Xr)
    Gi, Cv_next = zmishyvach(Gr, Ck, Ci, Gv)
    residual = abs(Cv_next - Cv)
    # Перевірка матеріального балансу за солями (LP - RP)
    LP_salt = Gi * Ci
    RP_salt = Gp * Cp + Gs * Ck
    delta_salt = abs(LP_salt - RP_salt)
    bbb_salt_ok = delta_salt <= 0.0001

    # Перевірка матеріального балансу за водою (LP - RP)
    LP_water = Gi
    RP_water = Gp + Gs
    delta_water = abs(LP_water - RP_water)
    bbb_water_ok = delta_water <= 0.0001

    df_history = pd.DataFrame(history)

    df_streams = pd.DataFrame(
        [
            {"Потік": "Вихідна свіжа вода", "Позначення": "Gi, Ci", "Витрата (G)": Gi, "Солевміст (C)": Ci, "Сольове навантаження (G·C)": Gi * Ci},
            {"Потік": "Суміш перед мембраною", "Позначення": "Gv, Cv", "Витрата (G)": Gv, "Солевміст (C)": Cv, "Сольове навантаження (G·C)": Gv * Cv},
            {"Потік": "Перміат (очищена вода)", "Позначення": "Gp, Cp", "Витрата (G)": Gp, "Солевміст (C)": Cp, "Сольове навантаження (G·C)": Gp * Cp},
            {"Потік": "Концентрат після мембрани", "Позначення": "Gk, Ck", "Витрата (G)": Gk, "Солевміст (C)": Ck, "Сольове навантаження (G·C)": Gk * Ck},
            {"Потік": "Потік рециркуляції", "Позначення": "Gr, Ck", "Витрата (G)": Gr, "Солевміст (C)": Ck, "Сольове навантаження (G·C)": Gr * Ck},
            {"Потік": "Скид концентрату (продувка)", "Позначення": "Gs, Ck", "Витрата (G)": Gs, "Солевміст (C)": Ck, "Сольове навантаження (G·C)": Gs * Ck},
        ]
    )

    return {
        "history": df_history,
        "streams": df_streams,
        "final": {
            "Ci": Ci,
            "Gv": Gv,
            "Cv": Cv,
            "Gp": Gp,
            "Cp": Cp,
            "Gk": Gk,
            "Ck": Ck,
            "Gr": Gr,
            "Gs": Gs,
            "Gi": Gi,
        },
        "balance": {
            "LP_salt": LP_salt,
            "RP_salt": RP_salt,
            "delta_salt": delta_salt,
            "bbb_salt_ok": bbb_salt_ok,
            "LP_water": LP_water,
            "RP_water": RP_water,
            "delta_water": delta_water,
            "bbb_water_ok": bbb_water_ok,
            "residual": residual,
        },
    }


def run_two_stage(
    Ci: float,
    Gv: float,
    Xz: float,
    Xp: float,
    Xr1: float,
    Xr2: float,
    cv1_mult: float,
    iterations: int,
) -> dict:
    """Розрахунок двоступеневої системи зворотного осмосу (ЗОУ-2)."""
    Cv1 = cv1_mult * Ci
    history = []

    Gp1 = Cp1 = Gk1 = Ck1 = 0.0
    Gp2 = Cp2 = Gk2 = Ck2 = 0.0
    Gr1 = Gs1 = Gr2 = Gs2 = 0.0
    Grr = Ckk = Gii = 0.0

    for step in range(1, iterations + 1):
        Cv1_used = Cv1
        Gp1, Cp1, Gk1, Ck1 = membrana(Gv, Cv1, Xz, Xp)
        Gp2, Cp2, Gk2, Ck2 = membrana(Gp1, Cp1, Xz, Xp)
        Gr1, Gs1 = rozdiluvach(Gk1, Xr1)
        Gr2, Gs2 = rozdiluvach(Gk2, Xr2)
        Grr, Ckk = zmish2(Gr1, Ck1, Gr2, Ck2)
        Gii, Cv1 = zmishyvach(Grr, Ckk, Ci, Gv)

        history.append(
            {
                "Ітерація": step,
                "Cv1": Cv1_used,
                "Cp1": Cp1,
                "Ck1": Ck1,
                "Cp2": Cp2,
                "Ck2": Ck2,
                "Ckk": Ckk,
                "Gii": Gii,
                "Gp1": Gp1,
                "Gk1": Gk1,
                "Gp2": Gp2,
                "Gk2": Gk2,
                "Grr": Grr,
                "Gs1": Gs1,
                "Gs2": Gs2,
            }
        )

    # Оцінка потоків при кінцевому наближенні Cv1.
    Gp1, Cp1, Gk1, Ck1 = membrana(Gv, Cv1, Xz, Xp)
    Gp2, Cp2, Gk2, Ck2 = membrana(Gp1, Cp1, Xz, Xp)
    Gr1, Gs1 = rozdiluvach(Gk1, Xr1)
    Gr2, Gs2 = rozdiluvach(Gk2, Xr2)
    Grr, Ckk = zmish2(Gr1, Ck1, Gr2, Ck2)
    Gii, Cv1_next = zmishyvach(Grr, Ckk, Ci, Gv)
    residual = abs(Cv1_next - Cv1)
    # Перевірка матеріального балансу за солями (LP - RP)
    LP_salt = Gii * Ci
    RP_salt = Gp2 * Cp2 + Gs1 * Ck1 + Gs2 * Ck2
    delta_salt = abs(LP_salt - RP_salt)
    bbb_salt_ok = delta_salt <= 0.0001

    # Перевірка матеріального балансу за водою (LP - RP)
    LP_water = Gii
    RP_water = Gp2 + Gs1 + Gs2
    delta_water = abs(LP_water - RP_water)
    bbb_water_ok = delta_water <= 0.0001

    # Перевірка умови Cv1 == Ci
    cv1_ci_diff = abs(Cv1 - Ci)
    cv1_ci_rel_pct = (cv1_ci_diff / Ci * 100.0) if Ci != 0 else 0.0

    df_history = pd.DataFrame(history)

    df_streams = pd.DataFrame(
        [
            {"Потік": "Вихідна свіжа вода", "Позначення": "Gii, Ci", "Витрата (G)": Gii, "Солевміст (C)": Ci, "Сольове навантаження (G·C)": Gii * Ci},
            {"Потік": "Вхід у 1-й ступінь", "Позначення": "Gv, Cv1", "Витрата (G)": Gv, "Солевміст (C)": Cv1, "Сольове навантаження (G·C)": Gv * Cv1},
            {"Потік": "Перміат 1-го ступеня (живлення 2-го)", "Позначення": "Gp1, Cp1", "Витрата (G)": Gp1, "Солевміст (C)": Cp1, "Сольове навантаження (G·C)": Gp1 * Cp1},
            {"Потік": "Концентрат 1-го ступеня", "Позначення": "Gk1, Ck1", "Витрата (G)": Gk1, "Солевміст (C)": Ck1, "Сольове навантаження (G·C)": Gk1 * Ck1},
            {"Потік": "Перміат 2-го ступеня (кінцевий продукт)", "Позначення": "Gp2, Cp2", "Витрата (G)": Gp2, "Солевміст (C)": Cp2, "Сольове навантаження (G·C)": Gp2 * Cp2},
            {"Потік": "Концентрат 2-го ступеня", "Позначення": "Gk2, Ck2", "Витрата (G)": Gk2, "Солевміст (C)": Ck2, "Сольове навантаження (G·C)": Gk2 * Ck2},
            {"Потік": "Рециркулят 1-го ступеня", "Позначення": "Gr1, Ck1", "Витрата (G)": Gr1, "Солевміст (C)": Ck1, "Сольове навантаження (G·C)": Gr1 * Ck1},
            {"Потік": "Рециркулят 2-го ступеня", "Позначення": "Gr2, Ck2", "Витрата (G)": Gr2, "Солевміст (C)": Ck2, "Сольове навантаження (G·C)": Gr2 * Ck2},
            {"Потік": "Об'єднаний рециркулят", "Позначення": "Grr, Ckk", "Витрата (G)": Grr, "Солевміст (C)": Ckk, "Сольове навантаження (G·C)": Grr * Ckk},
            {"Потік": "Скид концентрату 1-го ступеня", "Позначення": "Gs1, Ck1", "Витрата (G)": Gs1, "Солевміст (C)": Ck1, "Сольове навантаження (G·C)": Gs1 * Ck1},
            {"Потік": "Скид концентрату 2-го ступеня", "Позначення": "Gs2, Ck2", "Витрата (G)": Gs2, "Солевміст (C)": Ck2, "Сольове навантаження (G·C)": Gs2 * Ck2},
        ]
    )

    return {
        "history": df_history,
        "streams": df_streams,
        "final": {
            "Ci": Ci,
            "Gv": Gv,
            "Cv1": Cv1,
            "Gp1": Gp1,
            "Cp1": Cp1,
            "Gk1": Gk1,
            "Ck1": Ck1,
            "Gp2": Gp2,
            "Cp2": Cp2,
            "Gk2": Gk2,
            "Ck2": Ck2,
            "Gr1": Gr1,
            "Gs1": Gs1,
            "Gr2": Gr2,
            "Gs2": Gs2,
            "Grr": Grr,
            "Ckk": Ckk,
            "Gii": Gii,
        },
        "balance": {
            "LP_salt": LP_salt,
            "RP_salt": RP_salt,
            "delta_salt": delta_salt,
            "bbb_salt_ok": bbb_salt_ok,
            "LP_water": LP_water,
            "RP_water": RP_water,
            "delta_water": delta_water,
            "bbb_water_ok": bbb_water_ok,
            "residual": residual,
        },
        "condition": {
            "Cv1": Cv1,
            "Ci": Ci,
            "diff": cv1_ci_diff,
            "rel_pct": cv1_ci_rel_pct,
        },
    }


# ==============================================================================
# 4. ДОПОМІЖНІ ФУНКЦІЇ ДЛЯ ГРАФІКІВ ТА ЕКСПОРТУ
# ==============================================================================
PLOTLY_LAYOUT = dict(
    paper_bgcolor="#0B1D36",
    plot_bgcolor="#071426",
    font=dict(color="#E2F1F8", family="sans-serif"),
    xaxis=dict(gridcolor="#133854", zerolinecolor="#165B6D"),
    yaxis=dict(gridcolor="#133854", zerolinecolor="#165B6D"),
    legend=dict(bgcolor="rgba(11, 29, 54, 0.8)", bordercolor="#165B6D", borderwidth=1),
    margin=dict(l=50, r=25, t=50, b=45),
)


def build_convergence_charts_single(df_hist: pd.DataFrame) -> tuple[go.Figure, go.Figure]:
    """Графіки збіжності концентрацій та витрат для одноступеневої схеми."""
    fig_conc = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Збіжність Cv та Ck", "Концентрація перміату Cp"),
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Cv"], mode="lines", name="Cv (вхід мембрани)", line=dict(color="#2EE6D6", width=2.5)),
        row=1,
        col=1,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Ck"], mode="lines", name="Ck (концентрат)", line=dict(color="#38BDF8", width=2.5)),
        row=1,
        col=1,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Cp"], mode="lines", name="Cp (перміат)", line=dict(color="#A7F3D0", width=2.5)),
        row=1,
        col=2,
    )
    fig_conc.update_layout(title="Збіжність концентрацій по ітераціях (1-ступеневий осмос)", **PLOTLY_LAYOUT)
    fig_conc.update_xaxes(title_text="Ітерація", gridcolor="#133854")
    fig_conc.update_yaxes(title_text="Солевміст, мг/л", gridcolor="#133854")

    fig_flow = go.Figure()
    for col_name, label, color in [
        ("Gi", "Gi (свіжа вода)", "#2EE6D6"),
        ("Gp", "Gp (перміат)", "#A7F3D0"),
        ("Gk", "Gk (концентрат)", "#38BDF8"),
        ("Gr", "Gr (рециркулят)", "#0EA5E9"),
        ("Gs", "Gs (скид)", "#F59E0B"),
    ]:
        fig_flow.add_trace(
            go.Scatter(x=df_hist["Ітерація"], y=df_hist[col_name], mode="lines", name=label, line=dict(color=color, width=2.2))
        )
    fig_flow.update_layout(
        title="Витрати технологічних потоків по ітераціях",
        xaxis_title="Ітерація",
        yaxis_title="Витрата",
        **PLOTLY_LAYOUT,
    )
    return fig_conc, fig_flow


def build_convergence_charts_two(df_hist: pd.DataFrame) -> tuple[go.Figure, go.Figure]:
    """Графіки збіжності концентрацій та витрат для двоступеневої схеми."""
    fig_conc = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Концентрації 1-го ступеня та рециркуляту", "Концентрації 2-го ступеня"),
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Cv1"], mode="lines", name="Cv1 (вхід 1-го ст.)", line=dict(color="#2EE6D6", width=2.5)),
        row=1,
        col=1,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Ck1"], mode="lines", name="Ck1 (конц. 1-го ст.)", line=dict(color="#38BDF8", width=2.5)),
        row=1,
        col=1,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Ckk"], mode="lines", name="Ckk (об'єдн. рецирк.)", line=dict(color="#0EA5E9", width=2, dash="dot")),
        row=1,
        col=1,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Cp1"], mode="lines", name="Cp1 (перм. 1-го ст.)", line=dict(color="#5EEAD4", width=2.2)),
        row=1,
        col=2,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Ck2"], mode="lines", name="Ck2 (конц. 2-го ст.)", line=dict(color="#38BDF8", width=2.2)),
        row=1,
        col=2,
    )
    fig_conc.add_trace(
        go.Scatter(x=df_hist["Ітерація"], y=df_hist["Cp2"], mode="lines", name="Cp2 (перм. 2-го ст.)", line=dict(color="#A7F3D0", width=2.5)),
        row=1,
        col=2,
    )
    fig_conc.update_layout(title="Збіжність концентрацій по ітераціях (2-ступеневий осмос)", **PLOTLY_LAYOUT)
    fig_conc.update_xaxes(title_text="Ітерація", gridcolor="#133854")
    fig_conc.update_yaxes(title_text="Солевміст, мг/л", gridcolor="#133854")

    fig_flow = go.Figure()
    for col_name, label, color in [
        ("Gii", "Gii (свіжа вода)", "#2EE6D6"),
        ("Gp1", "Gp1 (перміат 1-го ст.)", "#5EEAD4"),
        ("Gp2", "Gp2 (кінцевий перміат)", "#A7F3D0"),
        ("Grr", "Grr (об'єднаний рециркулят)", "#0EA5E9"),
        ("Gs1", "Gs1 (скид 1-го ст.)", "#F59E0B"),
        ("Gs2", "Gs2 (скид 2-го ст.)", "#FB7185"),
    ]:
        fig_flow.add_trace(
            go.Scatter(x=df_hist["Ітерація"], y=df_hist[col_name], mode="lines", name=label, line=dict(color=color, width=2.2))
        )
    fig_flow.update_layout(
        title="Витрати технологічних потоків по ітераціях (ЗОУ-2)",
        xaxis_title="Ітерація",
        yaxis_title="Витрата",
        **PLOTLY_LAYOUT,
    )
    return fig_conc, fig_flow


def build_streams_bar_chart(df_streams: pd.DataFrame) -> go.Figure:
    """Стовпчаста діаграма порівняння витрат технологічних потоків."""
    fig = go.Figure(
        data=[
            go.Bar(
                x=df_streams["Позначення"],
                y=df_streams["Витрата (G)"],
                marker=dict(color="#2EE6D6", line=dict(color="#0E7490", width=1.2)),
                text=[f"{v:.2f}" for v in df_streams["Витрата (G)"]],
                textposition="outside",
            )
        ]
    )
    fig.update_layout(
        title="Розподіл витрат технологічних потоків",
        xaxis_title="Потік",
        yaxis_title="Витрата (G)",
        **PLOTLY_LAYOUT,
    )
    return fig


def prepare_csv_export(df_streams: pd.DataFrame, df_history: pd.DataFrame, balance: dict, mode_label: str) -> bytes:
    """CSV технологічних потоків з окремими колонками для балансу."""
    df = df_streams.copy()
    df["Режим"] = mode_label
    for key in ("LP_salt", "RP_salt", "delta_salt", "LP_water", "RP_water", "delta_water", "residual"):
        df[key] = balance[key]
    return df.to_csv(index=False).encode("utf-8-sig")


# ==============================================================================
# 5. ІНТЕРФЕЙС КОРИСТУВАЧА (SIDEBAR + ОСНОВНА ПАНЕЛЬ)
# ==============================================================================
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">💧 RO-2022 — Palamarchuk Calculator</div>
        <p class="hero-subtitle">
            Інтерактивний інженерний розрахунок одноступеневих і двоступеневих систем зворотного осмосу
        </p>
        <span class="hero-badge">Виконавець: Паламарчук Роман Вікторович, ХН-31</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# Скидання параметрів за потреби
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

with st.sidebar:
    st.header("⚙️ Параметри системи")

    mode = st.radio(
        "Режим розрахунку:",
        options=["Одноступеневий зворотний осмос", "Двоступеневий зворотний осмос"],
        index=0,
    )

    st.subheader("Вихідні параметри")
    rk = st.session_state.reset_counter
    Ci = st.number_input("Початковий солевміст Ci (мг/л)", min_value=0.0, value=1000.0, step=50.0, key=f"Ci_{rk}")
    Gv = st.number_input("Витрата перед мембраною Gv (узгоджені об’ємні одиниці/час)", min_value=1.0, value=100.0, step=5.0, key=f"Gv_{rk}")
    Xz = st.slider("Селективність мембрани Xz", min_value=0.0, max_value=1.0, value=0.99, step=0.005, format="%.3f", key=f"Xz_{rk}")
    Xp = st.slider("Частка відбору перміату Xp", min_value=0.01, max_value=0.99, value=0.20, step=0.01, format="%.2f", key=f"Xp_{rk}")
    iterations = st.number_input("Кількість ітерацій N", min_value=1, max_value=2000, value=100, step=10, key=f"N_{rk}")

    st.subheader("Рециркуляція та початкове наближення")
    if mode == "Одноступеневий зворотний осмос":
        Xr = st.slider("Коефіцієнт рециркуляції Xr", min_value=0.0, max_value=0.99, value=0.77, step=0.01, format="%.2f", key=f"Xr_{rk}")
        cv_mult = st.number_input("Множник наближення Cv (× Ci)", min_value=0.1, max_value=10.0, value=1.2, step=0.1, key=f"cv_mult_{rk}")
    else:
        Xr1 = st.slider("Рециркуляція 1-го ступеня Xr1", min_value=0.0, max_value=0.99, value=0.20, step=0.01, format="%.2f", key=f"Xr1_{rk}")
        Xr2 = st.number_input("Рециркуляція 2-го ступеня Xr2", min_value=0.0, max_value=0.99, value=0.25, step=0.000001, format="%.6f", key=f"Xr2_{rk}")
        # Підказка для Cv1 = Ci: розрахунок за балансом рециркулятів.
        a = (1 - Xp * (1 - Xz)) / (1 - Xp)
        den = Xp * (1 - (1 - Xz) * a)
        if Ci > 0 and abs(den) > 1e-15:
            target = Xr1 * (a - 1) / den
            if 0 <= target <= 0.99:
                st.caption(f"Для Cv1 ≈ Ci: рекомендовано Xr2 = {target:.6f}")
            else:
                st.caption("За обраних параметрів точна умова Cv1 = Ci недосяжна в межах Xr2 0–0,99.")
        cv1_mult = st.number_input("Множник наближення Cv1 (× Ci)", min_value=0.1, max_value=10.0, value=1.1, step=0.1, key=f"cv1_mult_{rk}")
        tol_cv1 = st.number_input("Допуск для умови Cv1 = Ci (мг/л)", min_value=0.0001, max_value=100.0, value=1.0, step=0.5, key=f"tol_cv1_{rk}")

    st.markdown("---")
    if st.button("🔄 Скинути до базових значень RO-2022", use_container_width=True):
        st.session_state.reset_counter += 1
        st.rerun()


# ==============================================================================
# 6. ВИКОНАННЯ РОЗРАХУНКУ ТА ВІДОБРАЖЕННЯ РЕЗУЛЬТАТІВ
# ==============================================================================
if mode == "Одноступеневий зворотний осмос":
    result = run_single_stage(Ci, Gv, Xz, Xp, Xr, cv_mult, int(iterations))
    fin = result["final"]
    bal = result["balance"]

    # Верхній ряд KPI
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Свіжа вода (Gi)</div>'
            f'<div class="kpi-value">{fin["Gi"]:.4f}</div>'
            f'<div class="kpi-sub">Солевміст Ci: {fin["Ci"]:.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Перміат (Gp / Cp)</div>'
            f'<div class="kpi-value">{fin["Cp"]:.4f}</div>'
            f'<div class="kpi-sub">Витрата Gp: {fin["Gp"]:.4f}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Концентрат (Gs / Ck)</div>'
            f'<div class="kpi-value">{fin["Ck"]:.4f}</div>'
            f'<div class="kpi-sub">Скид Gs: {fin["Gs"]:.4f}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        bal_text = "BBB is OK" if bal["bbb_salt_ok"] else "BBB is not OK"
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Баланс солей (|LP − RP|)</div>'
            f'<div class="kpi-value">{bal["delta_salt"]:.6f}</div>'
            f'<div class="kpi-sub">{bal_text}</div></div>',
            unsafe_allow_html=True,
        )

else:
    result = run_two_stage(Ci, Gv, Xz, Xp, Xr1, Xr2, cv1_mult, int(iterations))
    fin = result["final"]
    bal = result["balance"]
    cond = result["condition"]

    # Верхній ряд KPI
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Свіжа вода (Gii)</div>'
            f'<div class="kpi-value">{fin["Gii"]:.4f}</div>'
            f'<div class="kpi-sub">Вхід 1-го ст. Cv1: {fin["Cv1"]:.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Кінцевий перміат (Gp2 / Cp2)</div>'
            f'<div class="kpi-value">{fin["Cp2"]:.4f}</div>'
            f'<div class="kpi-sub">Витрата Gp2: {fin["Gp2"]:.4f}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Сумарний рециркулят (Grr / Ckk)</div>'
            f'<div class="kpi-value">{fin["Grr"]:.4f}</div>'
            f'<div class="kpi-sub">Концентрація Ckk: {fin["Ckk"]:.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        bal_text = "BBB is OK" if bal["bbb_salt_ok"] else "BBB is not OK"
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Баланс солей (|LP − RP|)</div>'
            f'<div class="kpi-value">{bal["delta_salt"]:.6f}</div>'
            f'<div class="kpi-sub">{bal_text}</div></div>',
            unsafe_allow_html=True,
        )

    # Перевірка умови Cv1 = Ci
    if cond["diff"] <= tol_cv1:
        st.markdown(
            f'<div class="status-ok">✅ Умова <b>Cv1 = Ci</b> виконана в межах допуску ({tol_cv1:.4f}): '
            f'Cv1 = {cond["Cv1"]:.4f}, Ci = {cond["Ci"]:.4f}, |Cv1 − Ci| = {cond["diff"]:.4f} ({cond["rel_pct"]:.3f}%)</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="status-warn">⚠️ Умова <b>Cv1 = Ci</b> не виконана: '
            f'Cv1 = {cond["Cv1"]:.4f}, Ci = {cond["Ci"]:.4f}, різниця |Cv1 − Ci| = {cond["diff"]:.4f} ({cond["rel_pct"]:.3f}%). '
            f'Спробуйте підкоригувати коефіцієнти рециркуляції Xr1 та Xr2.</div>',
            unsafe_allow_html=True,
        )

st.caption(f"Нев’язка останнього кроку змішувача: {bal['residual']:.8g} мг/л. Витрати задаються в узгоджених об’ємних одиницях; сольове навантаження G·C подано у відповідних розрахункових одиницях.")
if not bal["bbb_salt_ok"] or bal["residual"] > 0.0001:
    st.warning("Розрахунок ще не збігся за заданим допуском. Збільште кількість ітерацій або перевірте параметри.")
st.markdown("")

# Вкладки з деталізацією
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📊 Таблиці потоків та експорт",
        "📈 Графіки збіжності",
        "⚖️ Матеріальний баланс (LP − RP)",
        "🧮 Історія ітерацій",
    ]
)

with tab1:
    st.subheader("Таблиця витрат і концентрацій технологічних потоків")
    st.dataframe(
        result["streams"].style.format(
            {
                "Витрата (G)": "{:.4f}",
                "Солевміст (C)": "{:.4f}",
                "Сольове навантаження (G·C)": "{:.4f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.plotly_chart(build_streams_bar_chart(result["streams"]), use_container_width=True)

    csv_bytes = prepare_csv_export(result["streams"], result["history"], bal, mode)
    file_suffix = "1stage" if mode == "Одноступеневий зворотний осмос" else "2stage"
    st.download_button(
        label="⬇️ Завантажити результати у форматі CSV",
        data=csv_bytes,
        file_name=f"RO_2022_{file_suffix}_results.csv",
        mime="text/csv",
    )

with tab2:
    st.subheader("Динаміка виходу системи на стаціонарний режим")
    if mode == "Одноступеневий зворотний осмос":
        fig_c, fig_f = build_convergence_charts_single(result["history"])
    else:
        fig_c, fig_f = build_convergence_charts_two(result["history"])

    st.plotly_chart(fig_c, use_container_width=True)
    st.plotly_chart(fig_f, use_container_width=True)

with tab3:
    st.subheader("Перевірка матеріального балансу за солями та водою")
    col_b1, col_b2 = st.columns(2)

    with col_b1:
        st.markdown("#### 🧂 Баланс за солями")
        if bal["bbb_salt_ok"]:
            st.markdown(
                f'<div class="status-ok">Статус: <b>BBB is OK</b> (|LP − RP| = {bal["delta_salt"]:.8f} ≤ 0.0001)</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="status-err">Статус: <b>BBB is not OK</b> (|LP − RP| = {bal["delta_salt"]:.8f} > 0.0001)</div>',
                unsafe_allow_html=True,
            )
        salt_df = pd.DataFrame(
            [
                {"Складова": "Ліва частина (LP — прихід солей)", "Значення": bal["LP_salt"]},
                {"Складова": "Права частина (RP — вихід солей)", "Значення": bal["RP_salt"]},
                {"Складова": "Нев'язка abs(LP − RP)", "Значення": bal["delta_salt"]},
            ]
        )
        st.dataframe(salt_df.style.format({"Значення": "{:.6f}"}), use_container_width=True, hide_index=True)

    with col_b2:
        st.markdown("#### 💧 Баланс за водою")
        if bal["bbb_water_ok"]:
            st.markdown(
                f'<div class="status-ok">Статус: <b>Баланс сходиться</b> (|LP − RP| = {bal["delta_water"]:.8f} ≤ 0.0001)</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="status-err">Статус: <b>Виявлено розбіжність</b> (|LP − RP| = {bal["delta_water"]:.8f} > 0.0001)</div>',
                unsafe_allow_html=True,
            )
        water_df = pd.DataFrame(
            [
                {"Складова": "Ліва частина (LP — прихід води)", "Значення": bal["LP_water"]},
                {"Складова": "Права частина (RP — вихід води)", "Значення": bal["RP_water"]},
                {"Складова": "Нев'язка abs(LP − RP)", "Значення": bal["delta_water"]},
            ]
        )
        st.dataframe(water_df.style.format({"Значення": "{:.6f}"}), use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Поітераційна таблиця розрахунків")
    st.download_button("Завантажити історію ітерацій CSV", result["history"].to_csv(index=False).encode("utf-8-sig"), "RO_2022_iterations.csv", "text/csv")
    st.dataframe(
        result["history"].style.format("{:.4f}", subset=[c for c in result["history"].columns if c != "Ітерація"]),
        use_container_width=True,
        hide_index=True,
    )
