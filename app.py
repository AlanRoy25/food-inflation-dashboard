import this_package_does_not_exist
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page config - wide layout works better for dashboards with multiple charts
st.set_page_config(
    page_title="Global Food Inflation Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
    background-color: #0f1117 !important;
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] {
    background: #15181f !important;
    border-right: 1px solid #1e2433 !important;
}
[data-testid="stSidebar"] * { color: #94a3b8 !important; }
[data-testid="stSidebar"] strong, [data-testid="stSidebar"] h1 { color: #e2e8f0 !important; }
h1 { color: #f1f5f9 !important; font-weight: 700 !important; letter-spacing: -0.03em !important; font-size: 1.9rem !important; }
h2, h3, h4 { color: #e2e8f0 !important; font-weight: 600 !important; }
p, li { color: #94a3b8 !important; }
[data-testid="metric-container"] {
    background: linear-gradient(145deg, #1a1f2e, #151920) !important;
    border: 1px solid #1e2d45 !important;
    border-radius: 12px !important;
    padding: 18px 22px !important;
}
[data-testid="stMetricLabel"] > div { color: #64748b !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: 0.08em; }
[data-testid="stMetricValue"] > div { color: #38bdf8 !important; font-family: 'JetBrains Mono', monospace !important; font-size: 1.8rem !important; font-weight: 600 !important; }
[data-testid="stTabs"] [role="tablist"] {
    background: #15181f !important; border-radius: 10px !important;
    padding: 4px !important; border: 1px solid #1e2433 !important;
}
[data-testid="stTabs"] button[role="tab"] {
    color: #64748b !important; font-size: 13px !important; font-weight: 500 !important;
    border-radius: 7px !important; padding: 6px 16px !important; border: none !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #1e2d45 !important; color: #38bdf8 !important;
}
[data-testid="stSelectbox"] > div > div {
    background: #1a1f2e !important; border: 1px solid #1e2433 !important; border-radius: 8px !important;
}
[data-testid="stDataFrame"] { border: 1px solid #1e2433 !important; border-radius: 10px !important; }
hr { border-color: #1e2433 !important; margin: 6px 0 !important; }
.block-container { padding: 1.5rem 2rem 2rem !important; }
.adv-heading {
    display: inline-block; background: rgba(52,211,153,0.12);
    border: 1px solid rgba(52,211,153,0.3); color: #34d399;
    font-size: 11px; font-weight: 700; padding: 3px 10px;
    border-radius: 5px; letter-spacing: 0.07em; text-transform: uppercase;
    margin-bottom: 6px;
}
.eyebrow { font-size: 10px; font-weight: 600; color: #38bdf8; text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 3px; }
.insight {
    background: rgba(56,189,248,0.05); border: 1px solid rgba(56,189,248,0.15);
    border-left: 3px solid #38bdf8; border-radius: 0 8px 8px 0;
    padding: 10px 14px; margin: 8px 0; font-size: 13px; color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

COLORS = ["#38bdf8","#34d399","#fb923c","#a78bfa","#f472b6","#facc15"]

# Applies the dark background and grid styling to every Plotly chart
def theme(fig, height=380):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#64748b", size=11),
        margin=dict(l=12, r=12, t=36, b=12),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", font=dict(color="#94a3b8")),
        colorway=COLORS
    )
    fig.update_xaxes(gridcolor="#1e2433", zerolinecolor="#1e2433",
                     showline=True, linecolor="#252d3d", linewidth=1)
    fig.update_yaxes(gridcolor="#1e2433", zerolinecolor="#1e2433",
                     showline=True, linecolor="#252d3d", linewidth=1)
    return fig

 # Loads the cleaned datasets and performs initial preprocessing steps like date parsing and merging for the GPR overlay
@st.cache_data
def load_data():
    ffpi         = pd.read_csv("data/cleaned/clean_ffpi.csv")
    crisis_data  = pd.read_csv("data/cleaned/clean_gpr.csv")
    dataset_b    = pd.read_csv("data/cleaned/dataset_country_level.csv")
    nominal_real = pd.read_csv("data/cleaned/clean_nominal_real.csv")

    ffpi["date"]        = pd.to_datetime(ffpi["date"])
    crisis_data["date"] = pd.to_datetime(crisis_data["date"])
    crisis_data = crisis_data.merge(ffpi[["date","foodpriceindex"]], on="date", how="left")
    dataset_b["inflation_display"] = dataset_b["inflation_pct"].clip(upper=50)

    return ffpi, crisis_data, dataset_b, nominal_real

ffpi, crisis_data, dataset_b, nominal_real = load_data()

GPR_COL = "gpr_index" if "gpr_index" in crisis_data.columns else "gpr"


# Sidebar filters and configurations.
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 12px;'>
      <div style='font-size:20px;font-weight:700;color:#f1f5f9;'> Food Inflation</div>
      <div style='font-size:11px;color:#475569;margin-top:3px;text-transform:uppercase;letter-spacing:0.08em;'>Intelligence Dashboard</div>
    </div><hr/>
    """, unsafe_allow_html=True)

    st.markdown('<div class="eyebrow">Time Period</div>', unsafe_allow_html=True)
    year_range = st.slider("yr", int(ffpi.year.min()), int(ffpi.year.max()),
                           (2005, 2024), label_visibility="collapsed")

    st.markdown('<div class="eyebrow" style="margin-top:14px;">Commodity</div>', unsafe_allow_html=True)
    commodity = st.selectbox("comm",
                             ["foodpriceindex","meat","dairy","cereals","oils","sugar"],
                             label_visibility="collapsed")

    st.markdown('<div class="eyebrow" style="margin-top:14px;">Region</div>', unsafe_allow_html=True)
    region_map = {
        "All Regions":  sorted(dataset_b.country.unique().tolist()),
        "Africa":       ["Nigeria","Ethiopia","Egypt","Kenya","South Africa","Ghana","Tanzania","Zimbabwe","Zambia","Mozambique"],
        "Asia":         ["India","China","Pakistan","Bangladesh","Indonesia","Philippines","Vietnam","Sri Lanka","Nepal","Myanmar"],
        "Europe":       ["Germany","France","Turkey","Ukraine","Hungary","Poland","Romania","Bulgaria","Moldova","Serbia"],
        "Americas":     ["Brazil","Argentina","Mexico","Colombia","Peru","Venezuela","Chile","Bolivia","Ecuador","Paraguay"],
        "Middle East":  ["Saudi Arabia","Iran","Iraq","Jordan","Lebanon","Yemen","Afghanistan"],
    }
    selected_region = st.selectbox("reg", list(region_map.keys()), label_visibility="collapsed")

    st.markdown('<div class="eyebrow" style="margin-top:10px;">Country</div>', unsafe_allow_html=True)
    region_countries = [c for c in region_map[selected_region] if c in dataset_b.country.unique()]
    if not region_countries:
        region_countries = sorted(dataset_b.country.unique().tolist())
    selected_country = st.selectbox("ctry", region_countries, label_visibility="collapsed")

    st.markdown('<div class="eyebrow" style="margin-top:14px;">Analysis Parameters</div>', unsafe_allow_html=True)
    rolling_window    = st.slider("Rolling Avg (months)", 1, 12, 3)
    show_gpr          = st.checkbox("Show GPR overlay", value=True)
    show_crisis_bands = st.checkbox("Show crisis bands", value=True)
    cap_map           = st.checkbox("Cap map outliers at 50%", value=True)

    st.markdown("<hr/><div style='font-size:10px;color:#334155;text-align:center;'>FAO · World Bank · GPR Index</div>", unsafe_allow_html=True)

filtered = ffpi[(ffpi.year >= year_range[0]) & (ffpi.year <= year_range[1])].copy()
filtered["rolling_avg"] = filtered[commodity].rolling(rolling_window).mean()


# Header with title and subtitle
st.markdown("""
<h1>Global Food Inflation Intelligence Dashboard</h1>
<p style='margin-top:-8px;font-size:14px;color:#64748b;'>
  Tracking commodity shocks, geopolitical risk, and country-level food price vulnerability · 2000–2026
</p>
""", unsafe_allow_html=True)

# Summary metrics at the top with dynamic insights based on the selected commodity and time period
st.markdown('<div class="adv-heading">Advanced Feature — Summary Metrics</div>', unsafe_allow_html=True)
baseline   = ffpi[ffpi.year.between(2015,2019)][commodity].mean()
current    = filtered[commodity].iloc[-1] if len(filtered) else 0
pct_change = ((current - baseline) / baseline * 100) if baseline != 0 else 0
peak_year  = int(filtered.loc[filtered[commodity].idxmax(),"year"]) if len(filtered) else 0
latest_gpr = round(crisis_data[GPR_COL].dropna().iloc[-1], 1) if GPR_COL in crisis_data.columns else "N/A"

m1, m2, m3, m4 = st.columns(4)
m1.metric("Current Index",     f"{current:.1f}",                    f"{pct_change:+.1f}% vs 2015–19 baseline")
m2.metric("Period Average",    f"{filtered[commodity].mean():.1f}", f"{year_range[0]}–{year_range[1]}")
m3.metric("Period Peak",       f"{filtered[commodity].max():.1f}",  f"in {peak_year}")
m4.metric("Geopolitical Risk", f"{latest_gpr}",                     "GPR Index — latest reading")

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Price Trends", "Commodities", "Country View", "Risk & Correlation", "Data Explorer"
])

# Price Trends tab with dynamic insights and GPR overlay
with tab1:
    commodity_label = commodity.replace("_", " ").title()
    peak_val  = round(filtered[commodity].max(), 1)
    peak_yr   = int(filtered.loc[filtered[commodity].idxmax(), "year"])
    base_avg  = round(ffpi[ffpi.year.between(2015,2019)][commodity].mean(), 1)
    pct_above = round(((filtered[commodity].max() - base_avg) / base_avg) * 100, 1) if base_avg != 0 else 0

    st.markdown("#### Food Price Index Over Time")
    st.markdown(
        f'<div class="insight">The <strong>{commodity_label}</strong> index peaked at '
        f'<strong>{peak_val}</strong> in <strong>{peak_yr}</strong> within the selected period. '
        f'It is <strong>{pct_above:+.1f}%</strong> above the 2015–2019 baseline of {base_avg}.</div>',
        unsafe_allow_html=True
    )

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=filtered["date"], y=filtered[commodity],
        name=commodity_label,
        line=dict(color="#38bdf8", width=2.5),
        fill="tozeroy", fillcolor="rgba(56,189,248,0.05)"
    ))

    if rolling_window > 1:
        fig.add_trace(go.Scatter(
            x=filtered["date"], y=filtered["rolling_avg"],
            name=f"{rolling_window}m Rolling Avg",
            line=dict(color="#34d399", width=1.5, dash="dot")
        ))

    if show_gpr and GPR_COL in crisis_data.columns:
        gpr_f = crisis_data[
            (crisis_data["date"].dt.year >= year_range[0]) &
            (crisis_data["date"].dt.year <= year_range[1])
        ]
        fig.add_trace(go.Scatter(
            x=gpr_f["date"], y=gpr_f[GPR_COL],
            name="GPR Index", yaxis="y2",
            line=dict(color="#fb923c", width=1.2, dash="dash"), opacity=0.6
        ))
        fig.update_layout(yaxis2=dict(
            title="GPR Index", overlaying="y", side="right",
            gridcolor="rgba(0,0,0,0)", color="#64748b",
            showgrid=False, showline=True, linecolor="#252d3d", linewidth=1
        ))
    if show_crisis_bands:
        for x0, x1, col, label in [
            ("2020-01-01","2021-12-31","rgba(250,204,21,0.06)","COVID-19"),
            ("2022-02-01","2023-12-31","rgba(251,146,60,0.07)","Ukraine War"),
            ("2023-10-01","2024-12-31","rgba(248,113,113,0.06)","Middle East"),
        ]:
            fig.add_vrect(x0=x0, x1=x1, fillcolor=col, layer="below", line_width=0,
                          annotation_text=label, annotation_position="top left",
                          annotation=dict(font_size=10, font_color="#475569"))

    fig.update_layout(
        yaxis=dict(title=f"{commodity_label} Index", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1),
        xaxis=dict(title="Date", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1)
    )
    theme(fig, 420)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Crisis Period Comparison")
    periods = []
    for label, y0, y1 in [
        ("Pre-COVID (2015–19)", 2015, 2019),
        ("COVID Era (2020–21)", 2020, 2021),
        ("Ukraine War (2022–23)", 2022, 2023),
        ("Current (2024+)", 2024, 2099),
    ]:
        subset = ffpi[ffpi.year.between(y0, y1)]
        if not subset.empty:
            periods.append({"Period": label, "Avg Index": round(subset["foodpriceindex"].mean(), 1)})
    crisis_df = pd.DataFrame(periods)

    fig2 = px.bar(crisis_df, x="Period", y="Avg Index", text="Avg Index", color="Period",
                  color_discrete_sequence=["#34d399","#facc15","#fb923c","#f87171"],
                  labels={"Avg Index": "Average Food Price Index"})
    fig2.update_traces(textposition="outside", textfont=dict(size=12, color="#e2e8f0"))
    fig2.update_layout(
        showlegend=False,
        yaxis=dict(title="Average Food Price Index", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1),
        xaxis=dict(title="", showline=True, linecolor="#252d3d", linewidth=1)
    )
    theme(fig2, 340)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Year-on-Year % Change — " + commodity_label)
    st.markdown(
        '<div class="insight">This shows how fast prices were moving each year, not just the level. '
        'The 2021–22 period had the sharpest single-year jump in the dataset.</div>',
        unsafe_allow_html=True
    )
    filtered_annual = filtered.groupby("year")[commodity].mean().reset_index()
    filtered_annual["yoy_pct"] = filtered_annual[commodity].pct_change() * 100
    filtered_annual = filtered_annual.dropna(subset=["yoy_pct"])

    fig_yoy = px.bar(filtered_annual, x="year", y="yoy_pct", color="yoy_pct",
                     color_continuous_scale=["#34d399","#facc15","#fb923c","#ef4444"],
                     color_continuous_midpoint=0,
                     labels={"yoy_pct": "YoY Change (%)", "year": "Year"})
    fig_yoy.add_hline(y=0, line_color="#475569", line_width=1)
    fig_yoy.update_layout(
        coloraxis_showscale=False,
        yaxis=dict(title="Year-on-Year Change (%)", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1),
        xaxis=dict(title="Year", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1)
    )
    theme(fig_yoy, 300)
    st.plotly_chart(fig_yoy, use_container_width=True)

# Nominal vs Real food price index with long-run context
    try:
        nr = nominal_real.copy()
        if {"nominal_foodpriceindex","real_foodpriceindex"}.issubset(nr.columns):
            nr = nr.rename(columns={"nominal_foodpriceindex":"nominal","real_foodpriceindex":"real"})
        elif len(nr.columns) == 3:
            nr.columns = ["year","nominal","real"]
        nr["year"] = pd.to_numeric(nr["year"], errors="coerce")
        nr = nr[nr["year"] >= 1990].dropna(subset=["year","nominal","real"])
        st.markdown("#### Nominal vs Real Food Prices — Long-Run (1990–Present)")
        st.markdown(
            '<div class="insight">Real (inflation-adjusted) prices remain below the 1974 commodity supercycle peak '
            '— but nominal prices are at all-time highs. This chart is fixed to give historical context '
            'independent of the sidebar year filter.</div>',
            unsafe_allow_html=True
        )
        fig_nr = px.line(nr, x="year", y=["nominal","real"],
                         labels={"value":"Food Price Index","variable":"Series","year":"Year"},
                         color_discrete_sequence=["#38bdf8","#fb923c"])
        fig_nr.update_layout(
            yaxis=dict(title="Food Price Index", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1),
            xaxis=dict(title="Year", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1)
        )
        theme(fig_nr, 300)
        st.plotly_chart(fig_nr, use_container_width=True)
    except Exception as e:
        st.warning(f"Nominal/Real chart could not load: {e}")


# Tab 2 : Commodity-specific trends, volatility, and correlation analysis
with tab2:
    st.markdown("#### All Commodity Indices Over Time")
    st.markdown(
        '<div class="insight">Oils spiked the hardest in 2022 — Ukraine and Russia together supply '
        'around 75% of global sunflower oil. Cereals followed because both countries are also major '
        'wheat exporters (~30% of global trade).</div>',
        unsafe_allow_html=True
    )

    fig3 = px.line(filtered, x="date", y=["meat","dairy","cereals","oils","sugar"],
                   labels={"value":"Index","variable":"Commodity","date":"Date"},
                   color_discrete_sequence=COLORS)
    fig3.update_traces(line=dict(width=1.8))
    fig3.update_layout(
        yaxis=dict(title="Commodity Price Index", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1),
        xaxis=dict(title="Date", title_font=dict(color="#64748b", size=11),
                   showline=True, linecolor="#252d3d", linewidth=1)
    )

    if "oils" in filtered.columns and not filtered["oils"].dropna().empty:
        oils_peak_val  = filtered["oils"].max()
        oils_peak_date = filtered.loc[filtered["oils"].idxmax(), "date"]
        fig3.add_annotation(
            x=oils_peak_date, y=oils_peak_val,
            text="Oils peak<br>Ukraine war",
            showarrow=True, arrowhead=2, arrowcolor="#a78bfa",
            font=dict(size=10, color="#a78bfa"), ax=45, ay=-45
        )
    theme(fig3, 380)
    st.plotly_chart(fig3, use_container_width=True)

    cv, cc = st.columns(2)
    with cv:
        st.markdown("#### Commodity Volatility (Selected Period)")
        fig4 = px.box(filtered, y=["meat","dairy","cereals","oils","sugar"],
                      color_discrete_sequence=COLORS,
                      labels={"variable":"Commodity","value":"Index"})
        fig4.update_layout(
            yaxis=dict(title="Price Index", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1),
            xaxis=dict(title="Commodity", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1)
        )
        theme(fig4, 340)
        st.plotly_chart(fig4, use_container_width=True)

    with cc:
        st.markdown('<div class="adv-heading">Advanced Feature — Correlation Heatmap</div>', unsafe_allow_html=True)
        st.markdown("#### Commodity Correlation Matrix")
        corr = filtered[["meat","dairy","cereals","oils","sugar"]].corr()
        fig5 = px.imshow(corr, text_auto=".2f", color_continuous_scale="Blues",
                         zmin=0.5, zmax=1, labels={"color":"Correlation"})
        fig5.update_layout(
            xaxis=dict(title="Commodity", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1),
            yaxis=dict(title="Commodity", title_font=dict(color="#64748b", size=11),
                       showline=True, linecolor="#252d3d", linewidth=1),
            coloraxis_colorbar=dict(
                title=dict(text="Correlation", font=dict(color="#64748b", size=11)),
                tickfont=dict(color="#64748b", size=10), bgcolor="rgba(0,0,0,0)"
            )
        )
        theme(fig5, 340)
        st.plotly_chart(fig5, use_container_width=True)

        dairy_cereal_r = round(corr.loc["dairy","cereals"], 2)
        sugar_avg_r    = round(corr["sugar"].drop("sugar").mean(), 2)
        st.markdown(
            f'<div class="insight">Dairy and cereals move together most closely (r = {dairy_cereal_r}). '
            f'Sugar is the least correlated commodity (avg r ≈ {sugar_avg_r}) — it reacts more to '
            f'biofuel policy and local weather than to global supply shocks.</div>',
            unsafe_allow_html=True
        )

    st.markdown("#### Commodity Rankings — Average Index in Selected Period")
    rankings = filtered[["meat","dairy","cereals","oils","sugar"]].mean().sort_values(ascending=False).reset_index()
    rankings.columns = ["Commodity", "Avg Index"]
    rankings["Commodity"] = rankings["Commodity"].str.title()
    rankings["Avg Index"]  = rankings["Avg Index"].round(1)
    rankings.insert(0, "Rank", range(1, len(rankings) + 1))
    st.dataframe(rankings, use_container_width=True, hide_index=True)


# Tab 3 : Country-level food inflation heatmap, top 15 list, and deep dive into selected country trends and metrics
with tab3:
    st.markdown("#### Global Food Inflation Heatmap")
    map_year     = st.slider("Map Year", int(dataset_b.year.min()), int(dataset_b.year.max()), 2022, key="map_yr")
    country_data = dataset_b[dataset_b.year == map_year].copy()
    map_var      = "inflation_display" if cap_map else "inflation_pct"

    mc, rc = st.columns([3, 2])
    with mc:
        if "code" in country_data.columns:
            fig6 = px.choropleth(
                country_data, locations="code",
                color=map_var, hover_name="country",
                hover_data={"inflation_pct":":.1f", map_var: False},
                color_continuous_scale="RdYlGn_r", range_color=[0, 50],
                labels={map_var: "Inflation %"}
            )
            fig6.update_layout(
                geo=dict(bgcolor="rgba(0,0,0,0)", lakecolor="#0f1117", landcolor="#1a1f2e",
                         showcoastlines=True, coastlinecolor="#252d3d", showframe=False),
                coloraxis_colorbar=dict(
                    tickfont=dict(color="#64748b", size=10),
                    title=dict(font=dict(color="#64748b", size=11), text="Inflation %"),
                    bgcolor="rgba(0,0,0,0)"
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#64748b"),
                margin=dict(l=0, r=0, t=20, b=0), height=380
            )
            st.plotly_chart(fig6, use_container_width=True)
        else:
            st.warning("Country code column not found — add ISO 3-letter codes to dataset_b.")

    with rc:
        st.markdown(f"**Top 15 — {map_year}**")
        top15 = (country_data[country_data["inflation_pct"] > 0]
                 .sort_values("inflation_pct", ascending=False).head(15))
        fig7 = px.bar(top15, x="inflation_pct", y="country", orientation="h",
                      color="inflation_pct", color_continuous_scale="Reds",
                      labels={"inflation_pct":"Inflation %","country":""})
        fig7.update_layout(yaxis=dict(autorange="reversed"), showlegend=False, coloraxis_showscale=False)
        theme(fig7, 400)
        st.plotly_chart(fig7, use_container_width=True)

    st.markdown("---")
    st.markdown(f"####  Country Deep Dive — {selected_country}")
    st.caption("Updates when you change Region and Country in the sidebar.")

    ctry = dataset_b[dataset_b.country == selected_country].sort_values("year").copy()
    if not ctry.empty:
        ctry["inflation_pct"] = pd.to_numeric(ctry["inflation_pct"], errors="coerce")
        valid_ctry   = ctry.dropna(subset=["inflation_pct"]).copy()
        latest_valid = valid_ctry.iloc[-1] if not valid_ctry.empty else None
        latest_inf   = float(latest_valid["inflation_pct"]) if latest_valid is not None else np.nan
        latest_yr    = int(latest_valid["year"]) if latest_valid is not None else int(ctry.iloc[-1]["year"])
        if pd.notna(latest_inf):
            v = latest_inf
            if v > 30:
                st.error(f" **Crisis Level** — {selected_country} at **{v:.1f}%** in {latest_yr}. Severe food insecurity risk.")
            elif v > 15:
                st.warning(f" **High Inflation** — {selected_country} at **{v:.1f}%**. Significantly above the global median of ~5–7%.")
            elif v > 5:
                st.info(f" **Moderate** — {selected_country} at **{v:.1f}%**. Elevated but manageable.")
            else:
                st.success(f" **Stable** — {selected_country} at **{v:.1f}%**. Within normal bounds.")
        else:
            st.info(f"No recent inflation data available for {selected_country}.")

        if not valid_ctry.empty:
            peak_idx = valid_ctry["inflation_pct"].idxmax()
            d1, d2, d3 = st.columns(3)
            d1.metric("Latest Inflation", f"{latest_inf:.1f}%",  f"Year {latest_yr}")
            d2.metric("Peak Inflation",   f"{valid_ctry.loc[peak_idx,'inflation_pct']:.1f}%", f"in {int(valid_ctry.loc[peak_idx,'year'])}")
            d3.metric("Long-run Average", f"{valid_ctry['inflation_pct'].mean():.1f}%")

            fig8 = px.line(valid_ctry, x="year", y="inflation_pct", markers=True,
                           labels={"inflation_pct":"Inflation %","year":"Year"})
            fig8.update_traces(line=dict(color="#38bdf8", width=2.5), marker=dict(size=5))
            fig8.add_hline(y=float(valid_ctry["inflation_pct"].mean()),
                           line_dash="dot", line_color="#475569",
                           annotation_text="Country avg", annotation_font_color="#475569")

            if "region" in dataset_b.columns:
                country_rows = dataset_b[dataset_b.country == selected_country]
                if not country_rows.empty:
                    country_region = country_rows["region"].iloc[0]
                    regional_avg = (
                        dataset_b[dataset_b.region == country_region]
                        .groupby("year")["inflation_pct"].mean().reset_index()
                    )
                    regional_avg = regional_avg[regional_avg.year.between(valid_ctry.year.min(), valid_ctry.year.max())]
                    if not regional_avg.empty:
                        fig8.add_scatter(
                            x=regional_avg["year"], y=regional_avg["inflation_pct"],
                            mode="lines", name=f"{country_region} avg",
                            line=dict(color="#a78bfa", dash="dot", width=1.5)
                        )

            theme(fig8, 320)
            st.plotly_chart(fig8, use_container_width=True)
    else:
        st.info(f"No inflation data available for {selected_country}.")


# Tab 4: RISK & CORRELATION ANALYSIS — GPR Index vs Food Prices, Pearson correlation coefficients, and era-specific trends
with tab4:
    st.markdown("#### Geopolitical Risk Index vs Food Prices")
    st.markdown(
        '<div class="insight">The overall Pearson correlation between GPR and food prices is near zero — '
        'the relationship is episodic rather than continuous. During the Pre-COVID period, high GPR events '
        '(Iraq War 2003, Syria 2014) did not push food prices. During 2022–23, both spiked together. '
        'Each era has its own trendline to make this visible.</div>',
        unsafe_allow_html=True
    )

    if GPR_COL in crisis_data.columns and "foodpriceindex" in crisis_data.columns:
        sdf = crisis_data.dropna(subset=[GPR_COL,"foodpriceindex"]).copy()

        def get_era(y):
            if y < 2020:   return "Pre-COVID"
            elif y < 2022: return "COVID Era"
            elif y < 2024: return "Ukraine War"
            else:          return "Current"

        sdf["era"] = sdf["date"].dt.year.apply(get_era)

        fig9 = px.scatter(
            sdf, x=GPR_COL, y="foodpriceindex",
            color="era", trendline="ols",
            color_discrete_map={
                "Pre-COVID":   "#38bdf8",
                "COVID Era":   "#facc15",
                "Ukraine War": "#fb923c",
                "Current":     "#f87171"
            },
            labels={GPR_COL:"GPR Index","foodpriceindex":"Food Price Index","era":"Period"},
            opacity=0.7
        )

        ukraine_pts = sdf[sdf["era"] == "Ukraine War"]
        if not ukraine_pts.empty:
            fig9.add_annotation(
                x=ukraine_pts[GPR_COL].median(), y=ukraine_pts["foodpriceindex"].median(),
                text="Ukraine War<br>cluster (2022+)",
                showarrow=True, arrowhead=2, arrowcolor="#fb923c",
                font=dict(size=10, color="#fb923c"), ax=70, ay=-50
            )

        theme(fig9, 420)
        st.plotly_chart(fig9, use_container_width=True)

        st.markdown("#### Pearson Correlation — Each Commodity vs GPR Index")
        st.markdown(
            '<div class="insight">All values are close to zero — GPR does not consistently predict '
            'food prices across the full dataset. The impact only shows up during specific conflict '
            'periods that directly affect major food-producing regions.</div>',
            unsafe_allow_html=True
        )

        gpr_m = crisis_data[[GPR_COL,"date"]].merge(
            ffpi[["date","foodpriceindex","meat","dairy","cereals","oils","sugar"]],
            on="date", how="left"
        )
        corr_rows = []
        for col in ["foodpriceindex","meat","dairy","cereals","oils","sugar"]:
            r = gpr_m[[GPR_COL, col]].dropna().corr().iloc[0, 1]
            corr_rows.append({"Commodity": col.replace("_"," ").title(), "Pearson r": round(r, 3)})

        cdf   = pd.DataFrame(corr_rows).sort_values("Pearson r")
        fig10 = px.bar(cdf, x="Pearson r", y="Commodity", orientation="h",
                       color="Pearson r",
                       color_continuous_scale=["#1e3a5f","#38bdf8","#fb923c"],
                       labels={"Pearson r":"Correlation with GPR"})
        fig10.update_layout(
            coloraxis_showscale=True,
            coloraxis_colorbar=dict(
                title=dict(text="r value", font=dict(color="#64748b", size=11)),
                tickfont=dict(color="#64748b", size=10), bgcolor="rgba(0,0,0,0)"
            )
        )
        theme(fig10, 300)
        st.plotly_chart(fig10, use_container_width=True)
    else:
        st.warning("GPR or food price index column not found in crisis_data.")


# Tab 5: Interactive data table with sorting, searching, and CSV download of the current view
with tab5:
    st.markdown('<div class="adv-heading">Advanced Feature — Interactive Data Table</div>', unsafe_allow_html=True)
    st.markdown("#### Country Data Explorer — Filter, Sort & Download")
    st.caption("Click any column header to sort. Use the search box to filter by country name.")

    ex_year = st.slider("Select Year", int(dataset_b.year.min()), int(dataset_b.year.max()), 2022, key="ex_yr")
    search  = st.text_input("Search country", "", placeholder="Type a country name to filter…")

    ex_df = dataset_b[dataset_b.year == ex_year].copy()
    if search:
        ex_df = ex_df[ex_df["country"].str.contains(search, case=False, na=False)]
    display_cols = [c for c in ["country","code","year","inflation_pct","food_cpi_avg"] if c in ex_df.columns]
    ex_df = ex_df[display_cols].sort_values("inflation_pct", ascending=False).reset_index(drop=True)

    cfg = {
        "country": st.column_config.TextColumn("Country", width="large"),
        "code":    st.column_config.TextColumn("ISO Code", width="small"),
        "year":    st.column_config.NumberColumn("Year", format="%d", width="small"),
    }
    if "inflation_pct" in ex_df.columns:
        inf_max = min(float(ex_df["inflation_pct"].quantile(0.90)), 60.0)
        cfg["inflation_pct"] = st.column_config.ProgressColumn(
            "Inflation %", format="%.1f%%", min_value=0.0, max_value=inf_max
        )
    if "food_cpi_avg" in ex_df.columns:
        cfg["food_cpi_avg"] = st.column_config.NumberColumn("Food CPI Index", format="%.1f")

    st.dataframe(ex_df, column_config=cfg, use_container_width=True, hide_index=True, height=500)
    st.caption(
        "Food CPI Index is base-year indexed (2014–2016 = 100). "
        "Countries with hyperinflation (Zimbabwe, Sudan, Lebanon) show extreme values "
        "due to currency collapse rather than food prices alone."
    )

    csv = ex_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download this view as CSV", csv, f"food_inflation_{ex_year}.csv", "text/csv")


# footer with data sources and credits
st.markdown("---")
st.markdown("""
<div style='text-align:center;font-size:11px;padding:6px 0;'>
  Sources:
  <a href='https://www.fao.org/worldfoodsituation/foodpricesindex/en/' style='color:#38bdf8;text-decoration:none;'>FAO Food Price Index</a> ·
  <a href='https://fenixservices.fao.org/faostat/static/bulkdownloads/' style='color:#38bdf8;text-decoration:none;'>FAOSTAT CPI</a> ·
  <a href='https://ourworldindata.org/grapher/inflation-of-consumer-prices' style='color:#38bdf8;text-decoration:none;'>Our World in Data</a> ·
  <a href='https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG' style='color:#38bdf8;text-decoration:none;'>World Bank Inflation Data</a> ·
  <a href='https://www.matteoiacoviello.com/gpr.htm' style='color:#38bdf8;text-decoration:none;'>Caldara & Iacoviello GPR Index</a>
</div>
""", unsafe_allow_html=True)
