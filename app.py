"""Offer list lookup dashboard. Run from the repo root: streamlit run app.py"""
import re
from pathlib import Path

import pandas as pd
import streamlit as st
import altair as alt

ROOT = Path(__file__).resolve().parent
OFFERS = ROOT / "reports" / "offer_list.csv"
EXPECTED_ROWS = 5000
PLANS = ["Individual", "Duo", "Family", "Student"]
COUNTRIES = ["US", "UK", "Germany", "Brazil", "Sweden"]
FIELDS = ["subscriber_id", "risk_rank", "cancel_risk_score", "reason_1", "reason_2", "reason_3",
          "plan_type", "country", "offer_code", "discount_spend_usd"]

# Retention Marketing's reason-to-message table.
REASONS: dict[str, tuple[str, str]] = {
    "days_since_last_listen": ("Hasn't listened for a while", "RE-ENGAGE"),
    "listening_minutes_30d": ("Listening dropped in the last month", "RE-ENGAGE"),
    "listening_minutes_31_60d": ("Listening changed one to two months ago", "RE-ENGAGE"),
    "listening_minutes_61_90d": ("Listening changed two to three months ago", "RE-ENGAGE"),
    "sessions_30d": ("Opening the app less often", "RE-ENGAGE"),
    "active_days_30d": ("Fewer days listening this month", "RE-ENGAGE"),
    "offline_downloads_30d": ("Few or no offline downloads lately", "RE-ENGAGE"),
    "skip_rate_30d": ("Skipping a lot of tracks", "DISCOVERY"),
    "playlists_created_90d": ("Making few new playlists", "DISCOVERY"),
    "tenure_months": ("How long they have been a subscriber", "LOYALTY"),
    "monthly_price": ("What they pay each month now", "PRICE-VALUE"),
    "price_before_rise": ("What they paid before the price rise", "PRICE-VALUE"),
    "price_rise_email_opened": ("Read the price rise email", "PRICE-VALUE"),
    "plan_type": ("Which Premium plan they are on", "PRICE-VALUE"),
    "payment_failures_90d": ("Recent failed payments", "PAYMENT-HELP"),
    "payment_method": ("How they pay", "PAYMENT-HELP"),
    "support_contacts_90d": ("Contacted customer support recently", "SUPPORT-FOLLOWUP"),
    "devices_used_30d": ("Number of devices they listen on", "GENERAL"),
    "country": ("Which market they are in", "GENERAL"),
}

COPY_LEADS = {
    "RE-ENGAGE": "Come back to your music, with the half-price offer",
    "DISCOVERY": "New music picked for you, with the half-price offer",
    "PRICE-VALUE": "What Premium gives you for the price, with the half-price offer",
    "LOYALTY": "Thank you for staying with us, with the half-price offer",
    "PAYMENT-HELP": "Help to update your payment details, with the half-price offer",
    "SUPPORT-FOLLOWUP": "Follow-up on your recent support contact, with the half-price offer",
    "GENERAL": "Standard half-price offer copy",
}

HIGH_SHARE, MEDIUM_SHARE = 0.10, 0.40
SHOWN = ["subscriber_id", "risk_rank", "cancel_risk_score", "risk_tier",
         "reason_1", "variant_1", "reason_2", "variant_2", "reason_3", "variant_3",
         "plan_type", "country", "offer_code", "discount_spend_usd"]

COLUMN_CONFIG = {
    "subscriber_id": st.column_config.TextColumn("Subscriber"),
    "risk_rank": st.column_config.NumberColumn("Rank", format="#%d"),
    "cancel_risk_score": st.column_config.ProgressColumn(
        "Risk score",
        min_value=0.0,
        max_value=1.0,
        format="%.4f",
    ),
    "risk_tier": st.column_config.TextColumn("Risk tier"),
    "reason_1": st.column_config.TextColumn("Reason 1"),
    "variant_1": st.column_config.TextColumn("Variant 1"),
    "reason_2": st.column_config.TextColumn("Reason 2"),
    "variant_2": st.column_config.TextColumn("Variant 2"),
    "reason_3": st.column_config.TextColumn("Reason 3"),
    "variant_3": st.column_config.TextColumn("Variant 3"),
    "plan_type": st.column_config.TextColumn("Plan"),
    "country": st.column_config.TextColumn("Market"),
    "offer_code": st.column_config.TextColumn("Offer"),
    "discount_spend_usd": st.column_config.NumberColumn("Spend (USD)", format="$%.2f"),
}


@st.cache_data
def load(path: str, modified: float) -> pd.DataFrame:
    """Read the list, and update the app if the csv is updated."""
    df = pd.read_csv(path, dtype={"subscriber_id": str})
    missing = [c for c in FIELDS if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    df = df[FIELDS].sort_values("risk_rank", kind="stable").reset_index(drop=True)

    share = df["risk_rank"].rank(method="first") / len(df)
    df["risk_tier"] = "Lower"
    df.loc[share <= MEDIUM_SHARE, "risk_tier"] = "Medium"
    df.loc[share <= HIGH_SHARE, "risk_tier"] = "High"

    for i in (1, 2, 3):
        raw = df[f"reason_{i}"]
        df[f"variant_{i}"] = raw.map(
            lambda r: REASONS.get(str(r), (str(r), "NOT IN TABLE"))[1]
        )   
        df[f"reason_{i}"] = raw.map(
            lambda r: REASONS.get(str(r), (str(r), ""))[0]
        )
    return df[SHOWN]


def show_one(row: pd.Series) -> None:
    values = {name: str(row[name]) for name in SHOWN}
    values["cancel_risk_score"] = f"{row.cancel_risk_score:.4f}"
    values["discount_spend_usd"] = f"{row.discount_spend_usd:.2f}"
    st.table(pd.DataFrame({"Field": list(values), "Value": list(values.values())}).set_index("Field"))


st.set_page_config(page_title="Offer list · Retention Studio", layout="wide")

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at 12% 0%, rgba(29, 185, 84, 0.22), transparent 42%), #121212;
            color: #FFFFFF;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }
        .hero {
            background: linear-gradient(135deg, rgba(29, 185, 84, 0.24) 0%, #181818 65%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 18px;
        }
        .hero h1 {
            margin: 6px 0 4px 0;
            font-size: 2.1rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .pill {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #1DB954;
            background: rgba(29, 185, 84, 0.14);
            border: 1px solid rgba(29, 185, 84, 0.35);
            padding: 3px 10px;
            border-radius: 999px;
        }
        .muted { color: #B3B3B3; font-size: 0.9rem; }
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }
        .kpi-card {
            background: #181818;
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 14px;
            padding: 18px 20px;
            transition: transform 140ms ease, border-color 140ms ease, background 140ms ease;
        }
        .kpi-card:hover {
            background: #202020;
            border-color: rgba(29, 185, 84, 0.45);
            transform: translateY(-1px);
        }
        .kpi-label { color: #B3B3B3; font-size: 0.82rem; font-weight: 600; }
        .kpi-value { color: #FFFFFF; font-size: 1.9rem; font-weight: 800; margin-top: 4px; }
        .kpi-sub { color: #1DB954; font-size: 0.8rem; margin-top: 4px; }
        .kpi-sub.kpi-warn { color: #F5B942; font-weight: 600; }
        .sub-card {
            background: #181818;
            border: 1px solid rgba(29, 185, 84, 0.35);
            border-radius: 16px;
            padding: 22px 24px;
            margin: 12px 0 18px 0;
        }
        .sub-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; }
        .risk-box { text-align: right; }
        .risk-score { font-size: 1.7rem; font-weight: 800; color: #1DB954; }
        .reason-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
        }
        .divider { border: none; border-top: 1px solid rgba(255,255,255,0.08); margin: 16px 0; }
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            overflow: hidden;
        }
        div[data-baseweb="tag"] {
            background-color: rgba(29, 185, 84, 0.18) !important;
            border: 1px solid rgba(29, 185, 84, 0.45) !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if not OFFERS.exists():
    st.error(f"No offer list found at {OFFERS}. Run notebooks 02 and 03, then reload this page.")
    st.stop()
try:
    offers = load(str(OFFERS), OFFERS.stat().st_mtime)
except Exception as error:
    st.error(f"Could not read {OFFERS.name}: {error}")
    st.stop()

row_delta_class = "kpi-sub" if len(offers) == EXPECTED_ROWS else "kpi-sub kpi-warn"
row_delta_text = (
    f"Matches target {EXPECTED_ROWS:,}"
    if len(offers) == EXPECTED_ROWS
    else f"{len(offers) - EXPECTED_ROWS:+,} vs target {EXPECTED_ROWS:,}"
)

avg_spend = offers.discount_spend_usd.mean() if len(offers) else 0.0
codes = ", ".join(offers.offer_code.astype(str).unique())

st.markdown(
    f"""
    <div class="hero">
        <span class="pill">Retention Marketing · Cohort View</span>
        <h1>Retention offer list</h1>
        <div class="muted">Prioritized half-price win-back queue ranked by cancellation risk.</div>
    </div>
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Subscribers on the list</div>
            <div class="kpi-value">{len(offers):,}</div>
            <div class="{row_delta_class}">{row_delta_text}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Total discount spend (USD)</div>
            <div class="kpi-value">${offers.discount_spend_usd.sum():,.2f}</div>
            <div class="kpi-sub">Avg ${avg_spend:.2f} / subscriber</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Offer code</div>
            <div class="kpi-value">{codes}</div>
            <div class="kpi-sub">Active promotion</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption("Risk tier is the position on this list: High is the top 10%, Medium the next 30%, "
           "Lower the rest. High does not mean certain to cancel.")
query = st.text_input("Search by subscriber ID", placeholder="SUB-104372").strip().upper()
if query:
    if not re.fullmatch(r"SUB-[0-9]{6}", query):
        st.info("Enter an ID as SUB- followed by six digits, for example SUB-104372.")
    else:
        match = offers[offers.subscriber_id == query]
        if match.empty:
            st.warning(f"{query}: not on this month's offer list")
        else:
            show_one(match.iloc[0])
    st.caption("Clear the search box to go back to the full list.")
else:
    left, right = st.columns(2)
    plans = left.multiselect("Plan type", PLANS, placeholder="All plans")
    countries = right.multiselect("Country", COUNTRIES, placeholder="All countries")
    view = offers
    if plans:
        view = view[view.plan_type.isin(plans)]
    if countries:
        view = view[view.country.isin(countries)]

    variant_counts = (
        view["variant_1"]
        .value_counts()
        .rename_axis("variant")
        .reset_index(name="count")
    )
    chart = (
        alt.Chart(variant_counts)
        .mark_bar(cornerRadiusEnd=6, color="#1DB954")
        .encode(
            x=alt.X("count:Q", title="Primary message variant (count)"),
            y=alt.Y("variant:N", sort="-x", title=None),
            tooltip=["variant", "count"],
        )
        .properties(height=150)
    )
    st.altair_chart(chart, use_container_width=True)

    st.write(f"**{len(view):,}** of {len(offers):,} subscribers shown, highest risk first")
    st.dataframe(view, hide_index=True, column_config=COLUMN_CONFIG, height=600)

with st.expander("What each message variant leads with"):
    st.table(pd.DataFrame(COPY_LEADS.items(), columns=["Message variant", "Copy leads with"]).set_index("Message variant"))