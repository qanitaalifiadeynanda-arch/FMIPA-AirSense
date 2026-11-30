"""FMIPA AirSense — interactive public-facing dashboard of the original daily data.

Run: streamlit run streamlit_app.py
The source data is bundled in data/ and never overwritten.
"""
from __future__ import annotations

import html
import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# 01. CONFIG & DESIGN SYSTEM
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AirSense | FMIPA Data Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
ROOT = Path(__file__).resolve().parent
DEFAULT_DATA = ROOT / "data" / "FMIPA_AirSense_Data_Gabungan_2021_2024.csv"
P = {
    "bg": "#091321", "card": "#111e2f", "card2": "#142338",
    "ink": "#edf5fa", "muted": "#9cb0c0", "mint": "#45e3bf",
    "blue": "#7d9fff", "coral": "#ff9b85", "violet": "#bba7ff",
    "yellow": "#f9c978", "line": "#2a3b52",
}
COLORS = {"ispu_pm10": P["blue"], "ispu_pm25": P["mint"], "ispu_co": P["coral"],
          "suhu_c": P["yellow"], "kelembapan_persen": P["violet"]}
LABELS = {"ispu_pm10": "Indeks PM10", "ispu_pm25": "Indeks PM2.5", "ispu_co": "Indeks CO",
          "suhu_c": "Suhu (°C)", "kelembapan_persen": "Kelembapan (%)"}
METEO = ["suhu_c", "kelembapan_persen"]
POLL = ["ispu_pm10", "ispu_pm25", "ispu_co"]
VARIABLES = METEO + POLL
MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root {--mint:#45e3bf;--ink:#edf5fa;--muted:#9cb0c0;--card:#111e2f;--line:#2a3b52}
html, body, [data-testid="stAppViewContainer"] {background:#091321!important;color:var(--ink)}
[data-testid="stHeader"] {background:transparent!important}
[data-testid="stSidebar"] {background:#0c1828!important;border-right:1px solid #20324a}
[data-testid="stSidebar"] * {font-family:'DM Sans',sans-serif}
[data-testid="stMainBlockContainer"] {padding-top:1.15rem; max-width:1500px; padding-left:2.15rem; padding-right:2.15rem}
html, body, h1,h2,h3,p,div,span, label {font-family:'DM Sans',sans-serif}
h1,h2,h3 {font-family:'Space Grotesk',sans-serif;letter-spacing:-.025em}
h1 {font-size:2.25rem!important}
h3 {margin-bottom:.5rem!important}
[data-testid="stMetric"] {background:#111e2f;border:1px solid #23364d;border-radius:15px;padding:15px}
[data-testid="stWidgetLabel"] {color:#b5c4d4}
[data-testid="stDownloadButton"] button {background:#11253a;border:1px solid #2e5262;color:#e2fff7;border-radius:10px}
[data-testid="stDownloadButton"] button:hover {border-color:#45e3bf;color:#45e3bf}
[data-testid="stDataFrame"] {border:1px solid #243650;border-radius:11px;overflow:hidden}
.stTabs [data-baseweb="tab-list"] {gap:1rem}
hr {border-color:#27364c!important}
.brand {padding:17px 14px 19px;border-radius:14px;background:linear-gradient(145deg,#143a45,#132137);border:1px solid #286c70;margin-bottom:12px}
.brand .logo {font-family:'Space Grotesk';font-weight:800;letter-spacing:.09em;font-size:1.3rem;color:#d5fff4}
.brand small {display:block;margin-top:3px;color:#9bbfc6;font-size:.76rem;letter-spacing:.07em}
.hero {background:radial-gradient(circle at 78% 20%,rgba(69,227,191,.18),transparent 32%),linear-gradient(120deg,#173447 2%,#11233a 54%,#142142 100%);border:1px solid #285365;border-radius:23px;padding:31px 35px;margin:3px 0 24px;position:relative;overflow:hidden}
.eyebrow {color:#71f1d0;font-size:.78rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase}
.hero h1 {font-size:clamp(2.2rem,4vw,3.8rem)!important;line-height:1.12;margin:13px 0 11px;color:#f3faff}
.hero h1 em {color:#63eac9;font-style:normal}
.hero p {color:#bacfdc;font-size:1rem;max-width:760px;line-height:1.62;margin:0 0 15px}
.pill {display:inline-block;border:1px solid #416975;border-radius:99px;padding:5px 11px;font-size:.74rem;color:#bcf9e7;background:#153544;margin:5px 7px 0 0}
.sectionhead {display:flex;justify-content:space-between;align-items:end;padding:10px 0 13px}
.sectionhead h2 {font-size:1.43rem!important;margin:0}
.sectionhead p {color:#94acbd;font-size:.84rem;margin:.3rem 0 0}
.kpi {min-height:143px;padding:18px 19px;border-radius:18px;background:linear-gradient(162deg,#13263a,#101c2e);border:1px solid #274154;position:relative;overflow:hidden}
.kpi:before {content:'';width:36px;height:3px;background:var(--accent,#45e3bf);border-radius:4px;position:absolute;left:19px;top:0}
.kpi .label {color:#a4b8c8;font-size:.79rem;font-weight:600}
.kpi .value {font-family:'Space Grotesk';font-size:2.05rem;font-weight:700;color:#ecfaff;margin:12px 0 4px;line-height:1.1}
.kpi .note {color:#8da6b8;font-size:.72rem}
.panel-note {padding:14px 17px;border:1px solid #2e4d58;border-left:3px solid #45e3bf;background:#112533;border-radius:11px;color:#b5d3dc;font-size:.84rem;line-height:1.55;margin:8px 0 16px}
.warn-note {border-left-color:#f9c978;border-color:#514a3a;background:#242634;color:#e2d2b7}
.mini-tag {color:#8ce6d0;font-weight:700;letter-spacing:.07em;font-size:.76rem}
.subtle {color:#9cb0c0;font-size:.86rem}
[data-testid="stSidebar"] [data-baseweb="radio"] label {border-radius:9px;padding:4px 8px}
[data-testid="stSidebar"] [data-baseweb="radio"] label:has(input:checked){background:#163b42}
@media(max-width:780px){[data-testid="stMainBlockContainer"]{padding-left:.85rem;padding-right:.85rem}.hero{padding:22px}.kpi .value{font-size:1.65rem}}
</style>
""", unsafe_allow_html=True)


def metric(label: str, value: str, note: str = "", accent: str = "#45e3bf") -> None:
    st.markdown(
        '<div class="kpi" style="--accent:%s"><div class="label">%s</div>'
        '<div class="value">%s</div><div class="note">%s</div></div>'
        % (accent, html.escape(label), html.escape(value), html.escape(note)),
        unsafe_allow_html=True,
    )


def heading(title: str, subtitle: str = "") -> None:
    st.markdown('<div class="sectionhead"><div><h2>%s</h2><p>%s</p></div></div>'
                % (html.escape(title), html.escape(subtitle)), unsafe_allow_html=True)


def notice(message: str, kind: str = "info") -> None:
    st.markdown('<div class="panel-note%s">%s</div>' %
                (' warn-note' if kind == 'warn' else '', html.escape(message)), unsafe_allow_html=True)


def style_plot(fig: go.Figure, ytitle: str | None = None, height: int = 365) -> go.Figure:
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="#111e2f", plot_bgcolor="#111e2f",
        font=dict(family="DM Sans, Arial", color="#d6e3ed", size=12),
        margin=dict(l=12, r=12, t=24, b=16), height=height,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#345067")
    fig.update_yaxes(gridcolor="#23384b", zeroline=False, linecolor="#345067",
                     title_text=ytitle)
    return fig

# ---------------------------------------------------------------------------
# 02. RAW DATA INGESTION: NEVER FILL MISSING POLLUTANTS WITH ZERO
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def read_default_csv() -> pd.DataFrame:
    return pd.read_csv(DEFAULT_DATA, encoding="utf-8-sig")


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    required = {"tanggal", *VARIABLES}
    missing_cols = required.difference(raw.columns)
    if missing_cols:
        raise ValueError("Kolom wajib tidak ditemukan: " + ", ".join(sorted(missing_cols)))
    x = raw.copy()
    x["tanggal"] = pd.to_datetime(x["tanggal"], errors="coerce")
    if x["tanggal"].isna().any():
        raise ValueError("Terdapat nilai tanggal tidak valid di file sumber.")
    for col in VARIABLES:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    x["tahun"] = x["tanggal"].dt.year
    x["bulan_num"] = x["tanggal"].dt.month
    x = x.sort_values("tanggal").reset_index(drop=True)
    x["_polutan_lengkap"] = x[POLL].notna().all(axis=1)
    x["_maks_3"] = x[POLL].max(axis=1).where(x["_polutan_lengkap"])
    edges = [-np.inf, 50, 100, 200, 300, np.inf]
    names = ["Baik", "Sedang", "Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"]
    x["_kategori_3"] = pd.cut(x["_maks_3"], bins=edges, labels=names)
    return x


def load_uploaded(uploaded) -> pd.DataFrame:
    if uploaded is None:
        return read_default_csv()
    if uploaded.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded, encoding="utf-8-sig")
    book = pd.ExcelFile(uploaded)
    sheet = "Data Gabungan" if "Data Gabungan" in book.sheet_names else book.sheet_names[0]
    return pd.read_excel(book, sheet_name=sheet)


def get_period(df: pd.DataFrame, freq: str, cols: list[str]) -> pd.DataFrame:
    return (df.set_index("tanggal")[cols]
            .resample(freq).mean(numeric_only=True).reset_index())


def qstr(v: float, decimals: int = 1) -> str:
    return "—" if pd.isna(v) else f"{v:,.{decimals}f}"


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1 + z*z/n
    center = (p + z*z/(2*n)) / denom
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / denom
    return max(0.0, center-half), min(1.0, center+half)


# ---------------------------------------------------------------------------
# 03. SIDEBAR + GLOBAL CONTROLS
# ---------------------------------------------------------------------------
st.sidebar.markdown('''<div class="brand"><div class="logo">◈ AIRSENSE</div>
<small>FMIPA • ENVIRONMENTAL INTELLIGENCE</small></div>''', unsafe_allow_html=True)
nav = st.sidebar.radio(
    "JELAJAH DASHBOARD",
    ["◈  Overview", "⌁  Tren & Musiman", "⤨  Relasi Variabel",
     "◎  Risk Explorer", "▦  Data Quality & Explorer"],
    label_visibility="visible",
)
st.sidebar.divider()
with st.sidebar.expander("📂 Sumber data", expanded=False):
    uploaded = st.file_uploader(
        "Opsional: ganti dengan file asli CSV/XLSX", type=["csv", "xlsx"],
        help="Jika kosong, aplikasi menggunakan file CSV gabungan 2021–2024 yang disertakan.",
    )
    st.caption("Dataset bawaan: 1.461 baris, 22 kolom asli. ISPU missing tetap NaN.")
try:
    raw = load_uploaded(uploaded)
    data = prepare(raw)
except Exception as exc:
    st.error(f"Data gagal dibaca: {exc}")
    st.stop()

st.sidebar.markdown("#### Filter global")
years = sorted(data["tahun"].unique().tolist())
chosen_years = st.sidebar.multiselect("Tahun", years, default=years)
if not chosen_years:
    st.warning("Pilih minimal satu tahun di sidebar.")
    st.stop()
start_all = data.loc[data["tahun"].isin(chosen_years), "tanggal"].min()
end_all = data.loc[data["tahun"].isin(chosen_years), "tanggal"].max()
selected_dates = st.sidebar.date_input(
    "Rentang tanggal", value=(start_all.date(), end_all.date()),
    min_value=data["tanggal"].min().date(), max_value=data["tanggal"].max().date(),
)
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    date_a, date_b = pd.Timestamp(selected_dates[0]), pd.Timestamp(selected_dates[1])
else:
    date_a, date_b = start_all, end_all
selected = data.loc[
    data["tahun"].isin(chosen_years)
    & data["tanggal"].between(date_a, date_b)
].copy()
if selected.empty:
    st.warning("Tidak ada baris pada rentang filter ini.")
    st.stop()

st.sidebar.divider()
st.sidebar.markdown('''<div class="subtle"><span class="mini-tag">● HISTORICAL DATA</span><br>
Bukan pembacaan sensor real-time atau prediksi kualitas udara resmi.<br><br>
Data cuaca berasal dari pendekatan grid sekitar Sleman; data ISPU bersumber dari pengamatan AQMS Yogyakarta. Tahun 2021 memakai metode agregasi berbeda.</div>''', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 04. MAIN HERO & FILTERED METRICS
# ---------------------------------------------------------------------------
st.markdown('''<div class="hero"><div class="eyebrow">SMART CAMPUS · DATA-DRIVEN AIR QUALITY</div>
<h1>Know the air.<br><em>Act smarter.</em></h1>
<p>Jelajahi suhu, kelembapan, dan tiga indikator polutan Yogyakarta melalui data harian, analisis risiko historis, serta transparansi kualitas data.</p>
<span class="pill">● 2021–2024 Historical Dataset</span>
<span class="pill">◉ Five-variable analysis</span>
<span class="pill">↗ Interactive research dashboard</span></div>''', unsafe_allow_html=True)
valid = selected["ispu_pm25"].notna()
n_valid = int(valid.sum())
n_missing = int((~valid).sum())
p_exceed = (selected.loc[valid, "ispu_pm25"] > 50).mean() if n_valid else math.nan
m1, m2, m3, m4 = st.columns(4, gap="medium")
with m1:
    metric("Tanggal dalam filter", f"{len(selected):,}", "semua hari; tidak menghapus NaN", P["blue"])
with m2:
    metric("Cakupan data PM2.5", f"{100*n_valid/len(selected):.1f}%", f"{n_valid:,} hari valid", P["mint"])
with m3:
    metric("Rata-rata indeks PM2.5", qstr(selected["ispu_pm25"].mean()), "berdasarkan hari yang tersedia", P["violet"])
with m4:
    metric("Proporsi PM2.5 > 50", "—" if pd.isna(p_exceed) else f"{p_exceed:.1%}", "frekuensi historis, bukan prediksi", P["coral"])

# ---------------------------------------------------------------------------
# 05. PAGES
# ---------------------------------------------------------------------------
if nav == "◈  Overview":
    heading("Air quality at a glance", "Tren utama, perbandingan tahunan, dan kategori indikatif tiga polutan")
    left, right = st.columns([1.7, 1], gap="large")
    with left:
        st.markdown("**Tren indeks polutan**")
        freq_label = st.segmented_control("Agregasi", ["Harian", "Mingguan", "Bulanan"], default="Bulanan", key="overview_freq")
        freq = {"Harian": "D", "Mingguan": "W-MON", "Bulanan": "MS"}[freq_label]
        trend = get_period(selected, freq, POLL)
        fig = go.Figure()
        for col in POLL:
            fig.add_trace(go.Scatter(x=trend["tanggal"], y=trend[col], mode="lines",
                name=LABELS[col], connectgaps=False,
                line=dict(color=COLORS[col], width=2.7)))
        fig = style_plot(fig, "Indeks ISPU", height=382)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with right:
        st.markdown("**Indeks rata-rata per tahun**")
        annual = selected.groupby("tahun", as_index=False)[POLL].mean().melt(
            id_vars="tahun", var_name="polutan", value_name="indeks")
        annual["polutan"] = annual["polutan"].map(LABELS)
        fig = px.bar(annual, x="tahun", y="indeks", color="polutan", barmode="group",
                     color_discrete_map={LABELS[c]: COLORS[c] for c in POLL},
                     labels={"indeks": "Indeks rata-rata", "tahun": "Tahun", "polutan": ""})
        fig = style_plot(fig, "Indeks rata-rata", height=382)
        fig.update_xaxes(type="category")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    heading("Kategori indikatif tiga polutan", "Maksimum PM10, PM2.5, dan CO pada hari dengan ketiganya tersedia")
    cat_count = (selected.loc[selected["_polutan_lengkap"]]
                 .groupby(["tahun", "_kategori_3"], observed=False).size()
                 .rename("n").reset_index())
    if cat_count.empty:
        st.info("Belum ada hari dengan ketiga polutan terisi dalam filter.")
    else:
        byyear = cat_count.pivot(index="tahun", columns="_kategori_3", values="n").fillna(0)
        byyear = byyear.div(byyear.sum(axis=1), axis=0).mul(100)
        fig = go.Figure()
        for cat, color in zip(["Baik", "Sedang", "Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"],
                              [P["mint"], P["yellow"], P["coral"], "#d36a8d", "#b03e6a"]):
            if cat in byyear.columns:
                fig.add_trace(go.Bar(x=[str(x) for x in byyear.index], y=byyear[cat],
                                     name=cat, marker_color=color))
        fig.update_layout(barmode="stack")
        fig = style_plot(fig, "Proporsi hari valid (%)", 315)
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    notice("Kategori di atas dihitung hanya dari tiga polutan, bukan ISPU keseluruhan resmi. Tahun 2021 menggunakan rerata indeks per jam sehingga perbandingan antarperiode bersifat eksploratif.", "warn")

elif nav == "⌁  Tren & Musiman":
    heading("Tren & seasonal patterns", "Telusuri perubahan meteorologi dan polutan dalam skala waktu berbeda")
    a, b, c = st.columns([1.3, 1.4, 1], gap="medium")
    with a:
        chosen_col = st.selectbox("Variabel fokus", VARIABLES, index=3, format_func=lambda c: LABELS[c])
    with b:
        aggregation = st.selectbox("Agregasi", ["Harian", "Mingguan", "Bulanan"], index=2)
    with c:
        smooth = st.toggle("Moving average (7 titik)", value=False)
    freq = {"Harian": "D", "Mingguan": "W-MON", "Bulanan": "MS"}[aggregation]
    p = get_period(selected, freq, [chosen_col])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=p["tanggal"], y=p[chosen_col], name=LABELS[chosen_col],
                 mode="lines+markers" if freq == "MS" else "lines", connectgaps=False,
                 line=dict(color=COLORS[chosen_col], width=2.7)))
    if smooth:
        smooth_s = p[chosen_col].rolling(7, min_periods=3).mean()
        fig.add_trace(go.Scatter(x=p["tanggal"], y=smooth_s,
                                 name="Rata-rata bergerak 7 titik", line=dict(color=P["yellow"], width=3)))
    fig = style_plot(fig, LABELS[chosen_col], 405)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    l, r = st.columns([1.2, 1], gap="large")
    with l:
        st.markdown("**Pola bulan × tahun**")
        table = selected.groupby(["tahun", "bulan_num"])[chosen_col].mean().unstack()
        table = table.reindex(columns=range(1, 13))
        fig = go.Figure(go.Heatmap(z=table.to_numpy(), x=MONTHS,
            y=[str(x) for x in table.index], colorscale=[[0, "#1a2e47"], [.48, "#2b8a96"], [1, "#9bf1bd"]],
            hovertemplate="Tahun %{y}<br>Bulan %{x}<br>Rata-rata %{z:.2f}<extra></extra>",
            colorbar=dict(title="Rata-rata")))
        fig = style_plot(fig, None, 315)
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with r:
        st.markdown("**Perbandingan tahunan**")
        stats = selected.groupby("tahun")[chosen_col].agg(["count", "mean", "median", "min", "max"])
        stats.columns = ["Hari valid", "Mean", "Median", "Minimum", "Maksimum"]
        st.dataframe(stats.style.format({"Mean":"{:.2f}", "Median":"{:.2f}", "Minimum":"{:.2f}", "Maksimum":"{:.2f}"}),
                     width="stretch")
        st.caption("Rata-rata dihitung hanya dari nilai teramati; periode kosong tidak diganti angka nol.")
    if chosen_col in POLL:
        notice("Data indeks 2021 adalah rerata indeks per jam; tahun 2022–2024 menggunakan indeks harian terlapor. Jangan tafsirkan perbedaan antartahun sebagai perubahan pencemaran murni tanpa memeriksa metodologi.", "warn")

elif nav == "⤨  Relasi Variabel":
    heading("Explore relationships", "Asosiasi statistik, bukan bukti hubungan sebab-akibat")
    l, r, s = st.columns([1, 1, 1], gap="medium")
    with l:
        var_x = st.selectbox("Sumbu X", VARIABLES, index=0, format_func=lambda c: LABELS[c])
    with r:
        var_y = st.selectbox("Sumbu Y", VARIABLES, index=3, format_func=lambda c: LABELS[c])
    with s:
        corr_method = st.selectbox("Metode korelasi", ["Spearman", "Pearson"], index=0)
    pair = selected[[var_x, var_y, "tahun", "tanggal"]].dropna(subset=[var_x, var_y])
    if pair.empty:
        st.info("Tidak ada pasangan observasi valid pada filter yang dipilih.")
    else:
        fig = px.scatter(pair, x=var_x, y=var_y, color="tahun",
                         opacity=.68, color_continuous_scale=["#8b7afd", "#33dac0", "#fbd382"],
                         labels={var_x:LABELS[var_x], var_y:LABELS[var_y], "tahun":"Tahun"},
                         hover_data={"tanggal": "|%d %b %Y", "tahun": True})
        fig.update_traces(marker=dict(size=7))
        fig = style_plot(fig, LABELS[var_y], 408)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        if var_x != var_y:
            co = pair[[var_x,var_y]].corr(method=corr_method.lower()).iloc[0,1]
            notice(f"Jumlah pasangan valid: {len(pair):,} hari. Korelasi {corr_method}: {co:+.3f}. Korelasi pooled dapat dipengaruhi perbedaan antartahun.")
    st.markdown("**Matriks korelasi lima variabel**")
    cm = selected[VARIABLES].corr(method=corr_method.lower())
    fig = go.Figure(go.Heatmap(z=cm.to_numpy(), x=[LABELS[c] for c in cm.columns],
                              y=[LABELS[c] for c in cm.index], zmin=-1, zmax=1, zmid=0,
                              colorscale=[[0, "#6888cb"], [.5, "#1d2b42"], [1, "#45e3bf"]],
                              text=np.round(cm.to_numpy(), 2), texttemplate="%{text}",
                              hovertemplate="%{y} vs %{x}<br>r=%{z:.3f}<extra></extra>"))
    fig = style_plot(fig, None, 400)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption("Korelasi dihitung secara pairwise pada data teramati. Nilai nol yang tercatat tetap dipertahankan.")

elif nav == "◎  Risk Explorer":
    heading("Historical risk explorer", "Analisis peluang empiris, bukan keluaran model prediksi")
    aa, bb = st.columns([2, 1], gap="large")
    with aa:
        threshold = st.slider("Ambang indeks PM2.5", 0, 120, 50, 1,
                              help="Kejadian didefinisikan sebagai PM2.5 > ambang.")
    with bb:
        drop_zeros = st.toggle("Uji sensitivitas: kecualikan nol", value=False)
    focus = selected.loc[selected["ispu_pm25"].notna()].copy()
    if drop_zeros:
        focus = focus.loc[focus["ispu_pm25"] > 0]
    focus["kejadian"] = focus["ispu_pm25"] > threshold
    n, k = len(focus), int(focus["kejadian"].sum())
    p = k/n if n else math.nan
    lo, hi = wilson(k, n)
    exceedance = (focus["ispu_pm25"] - threshold).clip(lower=0)
    severity = exceedance[exceedance>0].mean()
    expected = exceedance.mean()
    ca, cb, cc, cd = st.columns(4, gap="medium")
    with ca: metric("Hari valid yang dianalisis", f"{n:,}", "setelah filter & skenario", P["blue"])
    with cb: metric("Probabilitas empiris", "—" if not n else f"{p:.1%}", f"{k:,} kejadian", P["mint"])
    with cc: metric("Interval Wilson 95%", "—" if not n else f"{lo:.1%}–{hi:.1%}", "asumsi observasi independen", P["violet"])
    with cd: metric("Expected exceedance", qstr(expected,2), "poin indeks / hari valid", P["coral"])
    if n:
        annual = focus.groupby("tahun")["kejadian"].agg(["sum", "count"])
        annual["prob"] = 100*annual["sum"]/annual["count"]
        l,r = st.columns([1.3,1], gap="large")
        with l:
            st.markdown("**Peluang kejadian per tahun**")
            fig=go.Figure(go.Bar(x=[str(t) for t in annual.index],y=annual["prob"],
                text=[f"{x:.1f}%" for x in annual["prob"]], textposition="outside",
                marker_color=P["mint"], hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            fig=style_plot(fig,"Proporsi kejadian (%)", 325)
            fig.update_yaxes(range=[0, max(100, annual["prob"].max()*1.12)])
            st.plotly_chart(fig,width="stretch",config={"displayModeBar":False})
        with r:
            st.markdown("**Ringkasan frequency–severity**")
            risk_table = pd.DataFrame({
                "Metrik": ["P(PM2.5 > ambang)", "Frekuensi kejadian", "Severity kondisional", "Expected exceedance", "P95 indeks PM2.5"],
                "Nilai": [f"{p:.2%}", f"{k:,} / {n:,}",
                          qstr(severity,2) + " poin", qstr(expected,2) + " poin", qstr(focus["ispu_pm25"].quantile(.95),2)],
            })
            st.dataframe(risk_table, hide_index=True, width="stretch")
            st.caption("Severity = rata-rata (indeks − ambang) pada hari kejadian. Expected exceedance memasukkan hari tanpa kejadian sebagai 0 pelampauan, bukan mengganti ISPU missing.")
    notice("Perhatian: nilai nol dapat memengaruhi estimasi peluang; toggle hanya uji sensitivitas. Rentang Wilson mengasumsikan hari independen. Untuk analisis resmi, pertimbangkan ketergantungan temporal, missing values, dan perbedaan metode tahun 2021.", "warn")

else:
    heading("Data quality & data explorer", "Jaga transparansi: setiap tanggal tetap disimpan, missing ≠ nol")
    cover = selected.groupby("tahun").agg(
        hari_kalender=("tanggal", "size"),
        hari_valid_pm10=("ispu_pm10", "count"),
        hari_valid_pm25=("ispu_pm25", "count"),
        hari_valid_co=("ispu_co", "count"),
    )
    cover["hari_missing_pm25"] = cover["hari_kalender"]-cover["hari_valid_pm25"]
    cover["cakupan_pm25_%"] = (cover["hari_valid_pm25"] / cover["hari_kalender"] * 100).round(2)
    st.markdown("**Cakupan observasi berdasarkan filter**")
    st.dataframe(cover, width="stretch")
    l, r = st.columns([1.2,1], gap="large")
    with l:
        st.markdown("**Cakupan PM2.5 bulanan**")
        monthly = selected.groupby(["tahun", "bulan_num"], observed=True).agg(
            hari=("tanggal","size"), valid=("ispu_pm25","count"))
        monthly["coverage"] = 100*monthly["valid"]/monthly["hari"]
        grid = monthly["coverage"].unstack("bulan_num").reindex(columns=range(1,13))
        fig=go.Figure(go.Heatmap(z=grid.to_numpy(),x=MONTHS,y=[str(z) for z in grid.index],
            zmin=0,zmax=100,colorscale=[[0,"#f17b86"],[.5,"#e8bd72"],[1,"#45e3bf"]],
            text=np.round(grid.to_numpy(),0),texttemplate="%{text}%",
            colorbar=dict(title="Cakupan %"),hovertemplate="%{y} %{x}<br>Cakupan %{z:.0f}%<extra></extra>"))
        fig=style_plot(fig,None,330)
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig,width="stretch",config={"displayModeBar":False})
    with r:
        st.markdown("**Nilai nol tercatat (bukan missing)**")
        zero_count = pd.DataFrame({"Polutan":[LABELS[c] for c in POLL],
                                   "Jumlah nol":[int((selected[c]==0).sum()) for c in POLL],
                                   "Hari missing":[int(selected[c].isna().sum()) for c in POLL]})
        st.dataframe(zero_count, hide_index=True, width="stretch")
        st.caption("Nilai nol tetap ditampilkan sebagai 0. Pemeriksaan sumber diperlukan sebelum memutuskan bahwa nilainya tidak valid.")
    st.divider()
    st.markdown("**Eksplorasi & unduh data yang difilter**")
    show_cols = [c for c in ["tanggal", "tahun", "bulan", "suhu_c", "kelembapan_persen",
                "ispu_pm10", "ispu_pm25", "ispu_co", "metode_ispu", "catatan_qa"] if c in selected.columns]
    st.dataframe(selected[show_cols], height=395, hide_index=True, width="stretch")
    st.download_button("⬇ Unduh data asli sesuai filter (CSV)",
                       selected[[c for c in raw.columns if c in selected.columns]].to_csv(index=False).encode("utf-8-sig"),
                       file_name="AirSense_Data_Asli_Terfilter.csv", mime="text/csv")
    notice("Data yang ditampilkan mempertahankan baris/tanggal asli. Cakupan bulanan dihitung atas tanggal yang masuk dalam filter saat ini, sehingga tidak selalu mewakili satu bulan kalender penuh.")

# ---------------------------------------------------------------------------
# 06. FOOTER
# ---------------------------------------------------------------------------
st.divider()
st.markdown('''<p class="subtle" style="text-align:center; padding:10px 0 25px">
<b style="color:#bff7e8">FMIPA AirSense</b> · Data exploration, not an official air-quality bulletin ·
Sumber: Dataset gabungan ISPU AQMS Yogyakarta dan data cuaca Open-Meteo ·
Designed for transparent research insights</p>''', unsafe_allow_html=True)
