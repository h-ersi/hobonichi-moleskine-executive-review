import altair as alt
import pandas as pd
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Hobonichi vs Moleskine", layout="wide")
ROOT = Path(__file__).parent
HOBO, MOLE = "#e0662f", "#7f8ea3"
COLORS = alt.Scale(domain=["Hobonichi", "Moleskine"], range=[HOBO, MOLE])


@st.cache_data
def q(view: str) -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / f"{view.lower()}.csv")
    if "week" in df.columns:
        df["week"] = pd.to_datetime(df["week"])
    if "launch_week" in df.columns:
        df["launch_week"] = df["launch_week"].astype(str).str.lower() == "true"
    return df


weekly, yearly, season, h2h = q("SEARCH_WEEKLY"), q("YEARLY_AVG"), q("SEASONALITY"), q("HEAD_TO_HEAD")
h2h_show = h2h.assign(year=h2h.year.astype(str))
kpis, tiktok, prices, web = q("KPIS"), q("TIKTOK_MIX"), q("PRICE_GAP"), q("WEBSITE")

# ---------- sidebar filters
st.sidebar.header("Filters")
y0, y1 = st.sidebar.select_slider("Years", options=[2022, 2023, 2024, 2025, 2026], value=(2022, 2026))
brand = st.sidebar.radio("Brand", ["Both", "Hobonichi", "Moleskine"])
brands = ["Hobonichi", "Moleskine"] if brand == "Both" else [brand]
st.sidebar.caption("Data: NOTEBOOK_WARS.ANALYTICS views in Snowflake, exported to CSV. Evidence collected Dec 9, 2026.")


def kpi(b, metric, period=None):
    r = kpis[(kpis.brand == b) & (kpis.metric == metric)]
    if period:
        r = r[r.period == period]
    return float(r.value.iloc[0]) if len(r) else None


ya = yearly.set_index(["brand", "year"]).avg_interest
growth = ya[("Hobonichi", y1)] / ya[("Hobonichi", y0)] if y0 != y1 else None
ahead = h2h.set_index("year").loc[y1]

# ---------- header
st.caption("B6601 Marketing · Group Assignment #2")
st.title("Hobonichi vs Moleskine")
st.markdown(
    "**Executive summary**\n"
    "- **Hobonichi** grows through loyal repeat buyers.\n"
    "- **Moleskine** is well known but losing sales.\n"
    "- **Recommendation:** Moleskine should borrow Hobonichi's yearly ritual."
)

st.markdown("**Hobonichi**")
c = st.columns(3)
c[0].metric("Revenue (FY2025)", f"¥{kpi('Hobonichi', 'Revenue'):.2f}bn")
c[1].metric("Sales abroad", f"{kpi('Hobonichi', 'Overseas share of Techo sales'):.1f}%",
            f"{kpi('Hobonichi', 'Overseas share of Techo sales') - kpi('Hobonichi', 'Overseas share of revenue'):+.1f} pts")
c[2].metric(f"Search growth {y0}–{y1}", f"{growth:.1f}×" if growth else "—")
st.markdown("**Moleskine**")
c = st.columns(3)
c[0].metric("Revenue (2025)", f"€{kpi('Moleskine', 'Revenue', 'FY2025'):.1f}m",
            f"{kpi('Moleskine', 'Revenue change'):.1f}%")
c[1].metric("Adj. operating profit (2025)", f"€{kpi('Moleskine', 'Adjusted operating result'):.1f}m",
            f"{kpi('Moleskine', 'Adjusted operating result change'):.0f}%")
c[2].metric(f"Weeks out-searched by Hobonichi ({y1})", f"{int(ahead.weeks_hobonichi_ahead)} / {int(ahead.weeks)}")

tabs = st.tabs(["Search demand", "Social & scarcity", "Website journey", "CLV what-if", "Strategy", "Data & SQL"])

# ---------- search
with tabs[0]:
    w = weekly[(weekly.year.between(y0, y1)) & (weekly.brand.isin(brands))]
    st.subheader("Every September 1, Hobonichi's launch outshines Moleskine's whole year")
    line = alt.Chart(w).mark_line(strokeWidth=2).encode(
        x=alt.X("week:T", title=None), y=alt.Y("interest:Q", title="Search interest (0–100)"),
        color=alt.Color("brand:N", scale=COLORS, legend=alt.Legend(orient="top", title=None)),
        tooltip=["week:T", "brand", "interest"])
    rules = alt.Chart(w[w.launch_week & (w.brand == w.brand.iloc[0])]).mark_rule(strokeDash=[2, 3], color=HOBO, opacity=.5).encode(x="week:T")
    st.altair_chart((rules + line).properties(height=340), use_container_width=True)
    st.caption("Google Trends, worldwide, weekly. Dotted lines = Hobonichi launch weeks (around Sept 1).")

    l, r = st.columns(2)
    with l:
        st.subheader("Launch season vs gift season")
        s = season[(season.year.between(y0, y1)) & (season.brand.isin(brands))].groupby(["brand", "month_num", "month"], as_index=False).avg_interest.mean()
        st.altair_chart(alt.Chart(s).mark_rect().encode(
            x=alt.X("month:N", sort=alt.SortField("month_num"), title=None), y=alt.Y("brand:N", title=None),
            color=alt.Color("avg_interest:Q", scale=alt.Scale(scheme="oranges"), title="Avg"),
            tooltip=["brand", "month", alt.Tooltip("avg_interest:Q", format=".1f")]).properties(height=140), use_container_width=True)
    with r:
        st.subheader("The gap is closing")
        yy = yearly[(yearly.year.between(y0, y1)) & (yearly.brand.isin(brands))]
        st.altair_chart(alt.Chart(yy).mark_bar().encode(
            x=alt.X("brand:N", title=None, axis=alt.Axis(labels=False, ticks=False)),
            y=alt.Y("avg_interest:Q", title="Avg weekly interest"),
            color=alt.Color("brand:N", scale=COLORS, legend=alt.Legend(orient="top", title=None)),
            column=alt.Column("year:O", title=None, header=alt.Header(labelOrient="bottom", labelColor="#a3acb9", labelFontSize=12)),
            tooltip=["year", "brand", "avg_interest"]).properties(width=48, height=220))
    st.dataframe(h2h_show[h2h.year.between(y0, y1)].sort_values("year").reset_index(drop=True), use_container_width=True)

# ---------- social & scarcity
with tabs[1]:
    l, r = st.columns(2)
    with l:
        st.subheader("TikTok: ritual vs brand")
        t = tiktok[tiktok.brand.isin(brands)].dropna(subset=["videos"])
        st.altair_chart(alt.Chart(t).mark_bar().encode(
            y=alt.Y("brand:N", title=None, axis=alt.Axis(labels=False, ticks=False)),
            x=alt.X("videos:Q", title="Videos out of top 30", scale=alt.Scale(domain=[0, 30])),
            color=alt.Color("brand:N", scale=COLORS, legend=alt.Legend(orient="top", title=None)),
            row=alt.Row("measure:N", title=None, sort=None, header=alt.Header(labelAngle=0, labelAlign="left", labelLimit=260, labelColor="#a3acb9", labelFontSize=12)),
            tooltip=["measure", "brand", "videos"]).properties(width=280, height=36))
        st.caption("Top 30 videos on each hashtag page, coded from captions, Dec 9, 2026. Missing bar = not coded for that brand.")
    with r:
        st.subheader("Scarcity is real only for Hobonichi")
        p = prices[prices.brand.isin(brands)].copy()
        p["label"] = p.brand + " · " + p.item + "  (" + p.change_pct.map(lambda v: f"{v:+.0f}%") + ")"
        bars = alt.Chart(p).mark_bar().encode(
            y=alt.Y("label:N", title=None, sort="-x", axis=alt.Axis(labelLimit=360)),
            x=alt.X("change_pct:Q", title="Price seen vs official price (%)"),
            color=alt.Color("brand:N", scale=COLORS, legend=alt.Legend(orient="top", title=None)),
            tooltip=["brand", "item", "official", "seen", "change_pct", "where_seen"])
        zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#a3acb9").encode(x="x:Q")
        st.altair_chart((bars + zero).properties(height=220), use_container_width=True)
        st.caption("Right of zero = fans pay MORE than the shop price (resale). Left of zero = brand cuts its own price (sale). Sources: Mercari Japan resale asks, Sept 2026; moleskine.com sale page, Dec 2026.")
        st.caption("Hobonichi: Mercari Japan resale asks, Sept 2026. Moleskine: moleskine.com sale page, Dec 2026.")

# ---------- website
with tabs[2]:
    st.subheader("What each brand shows a U.S. shopper (Dec 9, 2026)")
    st.dataframe(web[web.brand.isin(brands)], use_container_width=True)
    shots = [("hobo_ranking_soldout.jpg", "Hobonichi", "Bestsellers out of stock"), ("hobo_ship_us.jpg", "Hobonichi", "Ships direct from Japan"),
             ("tiktok_hobonichi.jpg", "Hobonichi", "#hobonichi"), ("mole_sale_collab.jpg", "Moleskine", "Collab at 50% off"),
             ("mole_classic_26.jpg", "Moleskine", "Classic, $26"), ("mole_home_pins.jpg", "Moleskine", "Homepage"),
             ("tiktok_moleskine.jpg", "Moleskine", "#moleskine")]
    shots = [s for s in shots if s[1] in brands]
    cols = st.columns(4)
    for i, (f, b, cap) in enumerate(shots):
        cols[i % 4].image(str(ROOT / "evidence" / f), caption=f"{b}: {cap}", use_column_width=True)

# ---------- CLV
with tabs[3]:
    st.subheader("Why a planner that expires is worth more")
    st.caption("Margin multiple = r ÷ (1 + i − r), i = 10% (Session 1). Retention rates are OUR ASSUMPTIONS, not company data.")
    a, b = st.columns(2)
    rh = a.slider("Hobonichi: % who buy again each year", 10, 95, 80, 5) / 100
    rm = b.slider("Moleskine: % who buy again each year", 10, 95, 40, 5) / 100
    mult = lambda r: r / (1.10 - r)
    a.metric("Hobonichi margin multiple", f"{mult(rh):.2f}×")
    b.metric("Moleskine margin multiple", f"{mult(rm):.2f}×")
    st.markdown(f"### Each Hobonichi customer is worth **{mult(rh) / mult(rm):.1f}×** a Moleskine customer for the same yearly margin.")

# ---------- strategy
with tabs[4]:
    st.subheader("Two playbooks for the same need")
    st.table(pd.DataFrame({
        "": ["Story", "Product", "Pricing", "Promotion", "Advertising", "Channel", "Strength"],
        "Hobonichi": ["Your own daily life", "Dated, expires yearly", "Cheap book, collectible covers", "One launch, September 1", "None; fans post", "Direct, pull", "Loyalty and advocacy"],
        "Moleskine": ["Famous artists' lives", "Undated, lasts", "One steady premium price", "Campaigns, licensed editions", "Campaigns, gifting", "Wholesale, push", "Awareness"],
    }).set_index(""))
    st.info("Moleskine is the weaker brand: everyone knows it, but nothing brings buyers back. "
            "Tradeoff: more focus on fans could shrink the mass reach its wholesale partners rely on.")

# ---------- data
with tabs[5]:
    st.subheader("Where every number comes from")
    st.caption("Built in Snowflake: RAW = loaded files · ANALYTICS = SQL views. This public copy reads CSV exports of those views.")
    v = st.selectbox("View", ["SEARCH_WEEKLY", "YEARLY_AVG", "SEASONALITY", "HEAD_TO_HEAD", "KPIS", "TIKTOK_MIX", "PRICE_GAP", "WEBSITE"])
    ddl = (ROOT / "sql" / f"{v.lower()}.sql").read_text()
    st.code(ddl, language="sql")
    dv = q(v)
    if "year" in dv.columns:
        dv = dv.assign(year=dv.year.astype(str))
    st.dataframe(dv, use_container_width=True)
