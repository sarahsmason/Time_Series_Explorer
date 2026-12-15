# TimeSeriesExplorer.py
# Date-based interactive time series explorer using Streamlit, Plotly, and Pandas
# Allows users to upload a CSV, select date and value columns,
# choose date ranges and aggregation granularity, and view KPIs and charts.
# Runs inside the web browser via stlite (see index.html and run_in_browser.bat).
# Author: Sarah Mason
# Date: 2026-01-03
# Updated : 2026-12-15

import os
import warnings
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide", page_title="Time Series Explorer")
# Tighter layout: small, even margin above the title and at the top of the sidebar.
# (Selectors cover both older and newer Streamlit versions.)
st.markdown(
    """
    <style>
    [data-testid="stMainBlockContainer"], .block-container { padding-top: 2rem; }
    [data-testid="stSidebarHeader"] { height: 2rem; padding-top: 0.5rem; padding-bottom: 0; }
    [data-testid="stSidebarUserContent"] { padding-top: 0.5rem; }
    h1 { padding-top: 0; }
    /* Sidebar about 6-7 characters wider than Streamlit's default (only while open, so it can still collapse) */
    section[data-testid="stSidebar"][aria-expanded="true"] { width: 27rem !important; min-width: 27rem !important; }
    /* KPI card numbers the same size as the "Highlights" heading */
    h3, [data-testid="stMetricValue"], [data-testid="stMetricValue"] > div { font-size: 1.75rem !important; }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Time Series Explorer")

# Upload CSV
# Allow upload or fallback to the default CSV path
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV_NAME = "RetailSalesHealthPersonalCare.csv"
DEFAULT_CSV_CANDIDATES = [
    os.path.join(APP_DIR, DEFAULT_CSV_NAME),
    os.path.join(os.getcwd(), DEFAULT_CSV_NAME),
]

# Granularities from finest to coarsest. Periods are labelled by their start date
# ("MS"/"QS"/"YS", weeks starting Monday). The old "M"/"Q"/"A" aliases were
# removed in pandas 3 and crash there.
GRANULARITIES = ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"]
FREQ_MAP = {"Daily": "D", "Weekly": "W-MON", "Monthly": "MS", "Quarterly": "QS", "Yearly": "YS"}
# Chart height in pixels, set to line up with the Highlights cards and the sidebar menu.
# Raise or lower it if your screen shows the chart shorter or taller than the cards.
CHART_HEIGHT = 620
PERIOD_NAME = {"Daily": "day", "Weekly": "week", "Monthly": "month", "Quarterly": "quarter", "Yearly": "year"}


def period_label(ts, granularity):
    if granularity == "Yearly":
        return f"{ts.year}"
    if granularity == "Quarterly":
        return f"{ts.year} Q{ts.quarter}"
    if granularity == "Monthly":
        return ts.strftime("%b %Y")
    if granularity == "Weekly":
        return "Week of " + ts.strftime("%Y-%m-%d")
    return ts.strftime("%Y-%m-%d")


# ---------- Data loading (cached so reruns don't re-read the file) ----------
@st.cache_data(show_spinner=False)
def load_csv(source):
    """source is a file path (str) or the raw bytes of an uploaded file."""
    if isinstance(source, bytes):
        import io
        source = io.BytesIO(source)
    return pd.read_csv(source, thousands=",")


def date_columns(df):
    """Columns whose values read as dates or times. Number columns are never offered."""
    found = []
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            continue
        sample = df[c].dropna().astype(str).str.strip()
        sample = sample[sample != ""].iloc[:200]
        if sample.empty:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
        if parsed.notna().mean() >= 0.8:
            found.append(c)
    # columns named like a date or time first
    found.sort(key=lambda c: 0 if ("date" in str(c).lower() or "time" in str(c).lower()) else 1)
    return found


def native_granularity(dates):
    """Finest granularity that makes sense for how often the data is recorded."""
    gaps = dates.drop_duplicates().sort_values().diff().dt.days.dropna()
    if gaps.empty:
        return "Daily"
    step = gaps.median()
    if step >= 360:
        return "Yearly"
    if step >= 85:
        return "Quarterly"
    if step >= 28:
        return "Monthly"
    if step >= 7:
        return "Weekly"
    return "Daily"


def unit_suffix(col_name):
    name = str(col_name).lower()
    for word, suffix in (("billion", "B"), ("million", "M"), ("thousand", "K")):
        if word in name:
            return suffix
    return ""


# ---------- Load ----------
uploaded = st.sidebar.file_uploader("Upload CSV (or leave empty to use the sample data)", type=["csv"])
if uploaded is not None:
    df = load_csv(uploaded.getvalue())
else:
    default_csv = next((p for p in DEFAULT_CSV_CANDIDATES if os.path.exists(p)), None)
    if default_csv is None:
        st.error(f"No CSV provided and no default file found. Upload a CSV or place '{DEFAULT_CSV_NAME}' next to this script.")
        st.stop()
    st.sidebar.caption("Using sample data: U.S. retail sales, health & personal care stores (U.S. Census Bureau via FRED)")
    df = load_csv(default_csv)

if df.empty:
    st.error("The CSV has no rows.")
    st.stop()
df = df.copy()  # never mutate the cached frame

# ---------- Column selection ----------
date_options = date_columns(df)
if not date_options:
    st.error("No date or time column found. The file needs a column of dates, e.g. 2025-01-31 or 01/31/2025.")
    st.stop()
date_col = st.sidebar.selectbox("Date column", date_options, index=0)
numeric_cols = [c for c in df.select_dtypes(include="number").columns if c != date_col]
if not numeric_cols:
    st.sidebar.error("No numeric columns detected. Please upload a dataset with a numeric value column.")
    st.stop()
def looks_like_id(name):
    n = str(name).lower().strip()
    return n in ("id", "index", "row", "unnamed: 0") or n.endswith("_id") or n.endswith(" id")


value_default = next((i for i, c in enumerate(numeric_cols) if not looks_like_id(c)), 0)
value_col = st.sidebar.selectbox("Value column", numeric_cols, index=value_default)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
df = df.dropna(subset=[date_col]).sort_values(date_col)
if df.empty:
    st.error(f"Could not read any dates from column '{date_col}'. Pick a different date column.")
    st.stop()

# ---------- Date range ----------
min_date = df[date_col].min().date()
max_date = df[date_col].max().date()
date_range = st.sidebar.date_input("Date range", (min_date, max_date), min_value=min_date, max_value=max_date)
# While the user is mid-selection Streamlit returns a single date; wait for both ends.
if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
    st.info("Pick an end date to finish selecting the range.")
    st.stop()
start_date, end_date = date_range

# ---------- Granularity & aggregation ----------
native = native_granularity(df[date_col])
allowed = GRANULARITIES[GRANULARITIES.index(native):]
gran_choice = st.sidebar.selectbox("Granularity", ["Auto"] + allowed, index=0)
agg_choice = st.sidebar.radio("Aggregate by", ["Sum", "Average"], horizontal=True)

span_days = (end_date - start_date).days
if gran_choice == "Auto":
    if span_days <= 60:
        chosen = "Daily"
    elif span_days <= 365:
        chosen = "Weekly"
    elif span_days <= 365 * 2:
        chosen = "Monthly"
    elif span_days <= 365 * 5:
        chosen = "Quarterly"
    else:
        chosen = "Yearly"
    # Never go finer than the data itself (e.g. weekly bins on monthly data are mostly empty)
    chosen = GRANULARITIES[max(GRANULARITIES.index(chosen), GRANULARITIES.index(native))]
    st.sidebar.caption(f"Auto selected: {chosen} for {span_days} days (data is recorded {native.lower()})")
else:
    chosen = gran_choice

is_currency = st.sidebar.checkbox("Show values as currency ($)", value=True)
suffix = unit_suffix(value_col)
prefix = "$" if is_currency else ""


def fmt(v):
    decimals = 0 if abs(v) >= 1000 else 2
    return f"{prefix}{v:,.{decimals}f}{suffix}"


# ---------- Filter & resample ----------
dates = df[date_col]
mask = (dates >= pd.Timestamp(start_date)) & (dates < pd.Timestamp(end_date) + pd.Timedelta(days=1))
filtered = df.loc[mask, [date_col, value_col]]
if filtered.empty:
    st.warning("No data in the selected date range. Adjust the range.")
    st.stop()

series = filtered.set_index(date_col)[value_col]
grouped = series.resample(FREQ_MAP[chosen], label="left", closed="left")
counts = grouped.count()
# min_count=1 -> empty bins become NaN instead of 0 so they don't distort min/avg
values = grouped.sum(min_count=1) if agg_choice == "Sum" else grouped.mean()
resampled = pd.DataFrame({"date": values.index, "value": values.to_numpy(), "n": counts.to_numpy()}).dropna(subset=["value"])
resampled = resampled.reset_index(drop=True)

total = resampled["value"].sum()
avg_per_period = resampled["value"].mean()
agg_label = "sum" if agg_choice == "Sum" else "average"

# ---------- Layout ----------
left_col, right_col = st.columns([3, 1])

with right_col:
    st.markdown("### Highlights")
    min_row = resampled.loc[resampled["value"].idxmin()]
    max_row = resampled.loc[resampled["value"].idxmax()]
    if agg_choice == "Sum":
        with st.container(border=True):
            st.metric(label=f"Total ({value_col})", value=fmt(total))
    with st.container(border=True):
        st.metric(label=f"Avg per {PERIOD_NAME[chosen]}", value=fmt(avg_per_period))
    with st.container(border=True):
        st.metric(label="Max", value=fmt(max_row["value"]))
        st.caption(period_label(max_row["date"], chosen))
    with st.container(border=True):
        st.metric(label="Min", value=fmt(min_row["value"]))
        st.caption(period_label(min_row["date"], chosen))

with left_col:
    fig = px.line(resampled, x="date", y="value", title=f"{value_col} — {chosen} {agg_label}", markers=len(resampled) <= 120)
    fig.update_layout(yaxis_title=value_col, xaxis_title=None, height=CHART_HEIGHT,
                      margin=dict(t=60, r=10, b=10, l=10))
    fig.update_yaxes(tickformat=f"{prefix},.0f" if prefix else ",.0f", ticksuffix=suffix)
    hover_val = "%{y:$,.2f}" if prefix else "%{y:,.2f}"
    fig.update_traces(hovertemplate=f"%{{x|%Y-%m-%d}}<br>{hover_val}{suffix}<extra></extra>")
    fig.add_hline(
        y=avg_per_period,
        line_dash="dash",
        line_color="green",
        annotation_text=f"Avg = {fmt(avg_per_period)}",
        annotation_position="top left",
    )
    st.plotly_chart(fig)

# ---------- Table & download ----------
if st.checkbox("Show filtered table"):
    st.dataframe(filtered, hide_index=True)

st.download_button(
    "Download aggregated data (CSV)",
    resampled[["date", "value"]].rename(columns={"value": f"{value_col} ({chosen} {agg_label})"}).to_csv(index=False),
    file_name=f"timeseries_{chosen.lower()}_{agg_label}.csv",
    mime="text/csv",
)
