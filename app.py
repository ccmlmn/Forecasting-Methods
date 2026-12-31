from pathlib import Path
import pandas as pd
import streamlit as st
import altair as alt

# -----------------------------------------------------------------------------
# 1. SETUP & CONFIGURATION
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"

st.set_page_config(
    page_title="Netflix Weekly Viewing Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Premium Cinematic Black and Red Aesthetics
st.markdown("""
    <style>
    /* Dark Cinematic App Container */
    .stApp {
        background-color: #0c0c0c;
        color: #e5e5e5;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Sleek Sidebar Design */
    section[data-testid="stSidebar"] {
        background-color: #141414 !important;
        border-right: 1px solid #222222;
    }
    
    .block-container {
        padding-top: 2rem;
        max-width: 1400px;
    }
    
    /* Premium Netflix Gradient Hero Header */
    .hero {
        background: linear-gradient(135deg, #000000 0%, #141414 50%, #B00710 100%);
        padding: 3rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        border: 1px solid #2d0e0e;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7);
    }
    
    .hero h1 {
        font-weight: 800;
        font-size: 3.2rem;
        letter-spacing: -1.5px;
        margin: 0;
        color: #fff;
    }
    
    .hero p {
        font-size: 1.15rem;
        color: #cccccc;
        margin-top: 12px;
        max-width: 800px;
    }
    
    /* Section Title Custom Styling */
    .section-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #E50914;
        margin-top: 2.5rem;
        margin-bottom: 1.2rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        border-left: 5px solid #E50914;
        padding-left: 15px;
    }
    
    /* Premium Dashboard KPI Grid Panels */
    .summary-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.5rem;
        margin-bottom: 1.5rem;
    }
    
    .summary-card {
        background: linear-gradient(145deg, #141414, #1a1a1a);
        border: 1px solid #222222;
        border-radius: 14px;
        padding: 1.75rem;
        box-shadow: 0 6px 20px rgba(0,0,0,0.4);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    }
    
    .summary-card:hover {
        border-color: #E50914;
        box-shadow: 0 10px 25px rgba(229, 9, 20, 0.2);
        transform: translateY(-2px);
    }
    
    .summary-card .label {
        color: #999999;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
    }
    
    .summary-card .value {
        font-size: 2.2rem;
        font-weight: 800;
        color: #E50914;
        margin-top: 6px;
        letter-spacing: -0.5px;
    }
    
    .summary-card .detail {
        color: #aaaaaa;
        font-size: 0.9rem;
        margin-top: 10px;
        line-height: 1.5;
    }
    
    /* Equal Height CSS Flex Grid for the Playbook Cards */
    .insights-flex-container {
        display: flex;
        flex-direction: row;
        gap: 1.5rem;
        width: 100%;
        align-items: stretch; /* Forces all cards inside the container to match heights */
        margin-top: 1rem;
    }
    
    .insight-card {
        flex: 1;
        background: linear-gradient(145deg, #141414, #1c1c1c);
        border-left: 6px solid #E50914;
        padding: 1.75rem;
        border-radius: 12px;
        color: #e5e5e5;
        border-top: 1px solid #222;
        border-right: 1px solid #222;
        border-bottom: 1px solid #222;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        display: flex;
        flex-direction: column;
    }
    
    .insight-card strong {
        color: #ffffff;
        font-size: 1.2rem;
        display: block;
        margin-bottom: 12px;
    }
    .insight-card li strong, .insight-card p strong {
        display: inline !important;
        font-size: inherit !important;
        margin: 0 !important;
    }
    
    .insight-card ul, .insight-card ol {
        padding-left: 1.2rem;
        margin: 0;
    }
    
    .insight-card li {
        margin-bottom: 10px;
        font-size: 0.95rem;
        color: #cccccc;
        line-height: 1.5;
    }
    
    @media (max-width: 992px) {
        .insights-flex-container {
            flex-direction: column;
        }
    }
    
    /* Tabs Customization styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0c0c0c;
        padding: 6px;
        border-radius: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #141414;
        border-radius: 6px !important;
        color: #888888 !important;
        padding: 10px 20px !important;
        font-weight: 600;
        border: 1px solid #222222 !important;
    }

    .stTabs [aria-selected="true"] {
        background-color: #E50914 !important;
        color: #ffffff !important;
        border: 1px solid #E50914 !important;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. DATA LOADERS & HELPERS (stops with a message if a CSV is missing)
# -----------------------------------------------------------------------------
REQUIRED_FILES = [
    "cleaned_dataset.csv",
    "forecasted_values.csv",
    "evaluation_tables.csv",
    "powerbi_category_forecasts.csv",
    "category_forecast_summary.csv",
]
missing_files = [name for name in REQUIRED_FILES if not (DATA_DIR / name).exists()]
if missing_files:
    st.error(f"Missing data files: {', '.join(missing_files)}. Run Netflix_Forecasting_Project.ipynb to create them.")
    st.stop()

@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / filename)

@st.cache_data
def load_base_data() -> pd.DataFrame:
    df = load_csv("cleaned_dataset.csv")
    df["week"] = pd.to_datetime(df["week"])
    return df

@st.cache_data
def build_weekly_demand(df: pd.DataFrame) -> pd.DataFrame:
    weekly = df.groupby("week", as_index=False)["weekly_hours_viewed"].sum().sort_values("week")
    weekly["month"] = weekly["week"].dt.month
    weekly["month_name"] = weekly["week"].dt.strftime("%b")
    return weekly

def format_number(value: float) -> str:
    return f"{value:,.0f}"

def safe_percent(value: float) -> str:
    return f"{value:.2%}"

# -----------------------------------------------------------------------------
# 3. DATA INITIALIZATION & CALCULATIONS
# -----------------------------------------------------------------------------
df = load_base_data()
weekly = build_weekly_demand(df)

forecast_df = load_csv("forecasted_values.csv")
forecast_df["week"] = pd.to_datetime(forecast_df["week"])

eval_df = load_csv("evaluation_tables.csv")

category_dashboard_df = load_csv("powerbi_category_forecasts.csv")
category_dashboard_df["week"] = pd.to_datetime(category_dashboard_df["week"])
category_summary_df = load_csv("category_forecast_summary.csv")

df["Format"] = df["category"].apply(lambda val: "TV" if "TV" in str(val) else "Films")

# -----------------------------------------------------------------------------
# 4. SIDEBAR CONTROLS
# -----------------------------------------------------------------------------
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", width=160)
st.sidebar.markdown("<br>", unsafe_allow_html=True)
st.sidebar.header("Dashboard Controls")
top_categories = sorted(df["category"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Category focus", options=["All categories"] + top_categories)
focused_category = None if selected_category == "All categories" else selected_category

st.sidebar.markdown(
    """
    <hr style="border-color:#333333; margin: 1.5rem 0;">
    <span style="color:#888888; font-size:0.8rem; font-weight:700; text-transform:uppercase; letter-spacing:1px;">Boardroom Playbook</span>
    <p style="color:#b3b3b3; font-size:0.85rem; margin-top:8px; line-height:1.5;">
        • Monitor category-specific trends to identify structural changes.<br>
        • Check evaluation leaderboards to verify forecasting reliability.<br>
        • Dynamically inspect seasonal profiles for tactical budget decisions.
    </p>
    """,
    unsafe_allow_html=True
)

if focused_category is not None:
    st.sidebar.markdown(f"""
        <div style="background-color: rgba(229, 9, 20, 0.15); border: 1px solid #E50914; padding: 10px; border-radius: 8px; margin-top: 15px; text-align: center;">
            <strong style="color: #ffffff; font-size: 0.85rem;">🎯 Segment Focus Active:</strong><br>
            <span style="color: #E50914; font-size: 0.85rem; font-weight: bold;">{focused_category}</span>
        </div>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 5. DYNAMIC REACTIVE PIPELINE CALCULATIONS (Guarding image_6e3e1e.png KeyError)
# -----------------------------------------------------------------------------
if focused_category is not None:
    # FILTER METRICS TO ACTIVE CATEGORY ONLY
    cat_hist = df[df["category"] == focused_category].sort_values("week")
    cat_weekly = cat_hist.groupby("week", as_index=False)["weekly_hours_viewed"].sum()
    
    # Bug Fix for KeyError: 'month' (image_6e3e1e.png)
    cat_weekly["month"] = cat_weekly["week"].dt.month
    cat_weekly["month_name"] = cat_weekly["week"].dt.strftime("%b")
    
    cat_fore = category_dashboard_df[
        (category_dashboard_df["category"] == focused_category) & 
        (category_dashboard_df["data_type"] == "Forecast")
    ].sort_values("week")
    
    historical_avg_weekly = float(cat_weekly["weekly_hours_viewed"].mean()) if not cat_weekly.empty else 0.0
    forecast_8w_total = float(cat_fore["weekly_hours_viewed"].sum()) if not cat_fore.empty else 0.0
    forecast_8w_avg = float(cat_fore["weekly_hours_viewed"].mean()) if not cat_fore.empty else 0.0
    latest_history_week = cat_weekly["week"].max() if not cat_weekly.empty else weekly["week"].max()
    historical_start_week = cat_weekly["week"].min() if not cat_weekly.empty else weekly["week"].min()
    
    # Best model calculation for focused category
    cat_summary_row = category_summary_df[category_summary_df["category"] == focused_category].iloc[0]
    best_overall_model = cat_summary_row["best_model"]
    best_overall_mape = float(cat_summary_row["best_mape"])
        
    executive_forecast_direction = (forecast_8w_avg / historical_avg_weekly - 1) if historical_avg_weekly > 0 else 0.0
    
    # Prepare reactive visualization datasets
    active_history_df = cat_weekly
    active_forecast_df = cat_fore.rename(columns={"weekly_hours_viewed": "forecast_hours_viewed"})
    
else:
    # GLOBAL CALCULATIONS (ALL CATEGORIES COMBINED)
    historical_avg_weekly = float(weekly["weekly_hours_viewed"].mean())
    forecast_8w_total = float(forecast_df["forecast_hours_viewed"].sum())
    forecast_8w_avg = float(forecast_df["forecast_hours_viewed"].mean())
    latest_history_week = weekly["week"].max()
    historical_start_week = weekly["week"].min()
    
    best_overall_model = eval_df.loc[eval_df["MAPE"].idxmin(), "Model"]
    best_overall_mape = float(eval_df["MAPE"].min())
    best_overall_rmse = float(eval_df.loc[eval_df["MAPE"].idxmin(), "RMSE"])
    best_overall_mae = float(eval_df.loc[eval_df["MAPE"].idxmin(), "MAE"])
    
    executive_forecast_direction = forecast_8w_avg / historical_avg_weekly - 1
    
    # Prepare reactive visualization datasets
    active_history_df = weekly
    active_forecast_df = forecast_df

# Ensure temporal columns are ALWAYS present in the history dataframe to prevent image_6e3e1e.png KeyErrors
active_history_df["month"] = active_history_df["week"].dt.month
active_history_df["month_name"] = active_history_df["week"].dt.strftime("%b")

# -----------------------------------------------------------------------------
# CONNECTOR ENGINE (Resolves visual separation gap shown in image_7aff48.png)
# -----------------------------------------------------------------------------
if not active_history_df.empty and not active_forecast_df.empty:
    # Extract the absolute final historical data point
    last_hist_row = active_history_df.tail(1).copy()
    # Map key column name so they merge smoothly
    last_hist_row["forecast_hours_viewed"] = last_hist_row["weekly_hours_viewed"]
    # Prepended to active forecast timeline
    connected_forecast_df = pd.concat([last_hist_row, active_forecast_df], ignore_index=True)
else:
    connected_forecast_df = active_forecast_df

# Seasonal Naive repeats last year's weeks, so say where the forecast peak comes from
seasonal_naive_note = None
if best_overall_model == "Seasonal Naive":
    peak_week = active_forecast_df.loc[active_forecast_df["forecast_hours_viewed"].idxmax(), "week"]
    source_week = peak_week - pd.Timedelta(weeks=52)
    source_titles = df[df["week"] == source_week]
    if focused_category is not None:
        source_titles = source_titles[source_titles["category"] == focused_category]
    top_title = source_titles.loc[source_titles["weekly_hours_viewed"].idxmax()]
    seasonal_naive_note = (
        f"**How to read this forecast:** Seasonal Naive repeats the same weeks from last year, including last year's hits. "
        f"The peak in the week of {peak_week:%d %b %Y} copies the week of {source_week:%d %b %Y}, when **{top_title['show_title']}** "
        f"had {top_title['weekly_hours_viewed'] / 1e6:,.0f}M hours. Without a similar release this year, that peak is probably too high."
    )

# -----------------------------------------------------------------------------
# 6. HEADER HERO BANNER
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>Netflix Weekly Viewing Dashboard</h1>
        <p>8-week forecast of Netflix Top 10 viewing hours, with model accuracy and viewing patterns. Based on weekly data, not a live feed.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    f"Active Segment: **{selected_category}** | Monitoring: {historical_start_week.date()} to {latest_history_week.date()}. Projection Scope: 8-week horizon."
)

# -----------------------------------------------------------------------------
# 7. EXECUTIVE SUMMARY (Cinematic KPIs)
# -----------------------------------------------------------------------------
st.markdown("<div class='section-title'>Executive Summary</div>", unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="summary-grid">
        <div class="summary-card">
            <div class="label">Focus Scope</div>
            <div class="value">{selected_category}</div>
            <div class="detail">All indicators, models, evaluations, and EDA below automatically filter to match this active view.</div>
        </div>
        <div class="summary-card">
            <div class="label">Primary Model Choice</div>
            <div class="value">{best_overall_model}</div>
            <div class="detail">Lowest average error of 7 models. MAPE {safe_percent(best_overall_mape)} across 12 separate 8-week tests.</div>
        </div>
        <div class="summary-card">
            <div class="label">Demand Outlook Trend</div>
            <div class="value">{executive_forecast_direction:+.1%}</div>
            <div class="detail">Forecast weekly average compared with the average of all past weeks.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Projected Total Hours", format_number(forecast_8w_total))
col2.metric("Projected Weekly Average", format_number(forecast_8w_avg))
col3.metric("Historical Weekly Average", format_number(historical_avg_weekly))

if focused_category is not None:
    col4.metric("Subsegment Best Fit", f"{best_overall_model} ({safe_percent(best_overall_mape)})")
else:
    most_accurate = category_summary_df.loc[category_summary_df["best_mape"].idxmin()]
    col4.metric("Most Predictable Category", most_accurate["category"], f"{most_accurate['best_model']}, {safe_percent(most_accurate['best_mape'])} MAPE", delta_color="off", delta_arrow="off")

# -----------------------------------------------------------------------------
# 8. FORECAST & MODEL PERFORMANCE TABS (Altair Interactive Plots)
# -----------------------------------------------------------------------------
st.markdown("<div class='section-title'>Forecasts & Accuracy Audits</div>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs([
    "Historical vs Model Forecast",
    "Isolated Forecast Horizon",
    "Model Evaluation Leaderboard",
    "Category-level view"
])

# Define custom theme configuration for Altair charts
def get_dark_theme_chart(base_chart):
    return base_chart.properties(
        background='#141414'
    ).configure_view(
        strokeOpacity=0
    ).configure_axis(
        gridColor='#222222',
        labelColor='#e5e5e5',
        titleColor='#e5e5e5',
        domainColor='#333333'
    ).configure_legend(
        labelColor='#e5e5e5',
        titleColor='#e5e5e5'
    )

with tab1:
    # 1. Historical Layer (Solid line, grey)
    hist_line = alt.Chart(active_history_df).mark_line(
        color='#888888',
        strokeWidth=2.5
    ).encode(
        x=alt.X('week:T', title='Timeline'),
        y=alt.Y('weekly_hours_viewed:Q', title='Weekly Viewing Hours')
    )

    # 1b. Highly-Sensitive Tooltip Layer (Resolves hover issues requested in feedback)
    hist_tooltips = alt.Chart(active_history_df).mark_circle(
        size=100,
        color='#888888',
        opacity=0.01
    ).encode(
        x='week:T',
        y='weekly_hours_viewed:Q',
        tooltip=[
            alt.Tooltip('week:T', format='%Y-%m-%d', title='Date'),
            alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Historical Hours')
        ]
    )

    # 2. Connected Forecast Layer (Clean solid red line, NO DASHES OR POINTS - Resolves image_7aff48.png & image_7af801.png)
    fore_line = alt.Chart(connected_forecast_df).mark_line(
        color='#E50914',
        strokeWidth=3.0
    ).encode(
        x='week:T',
        y='forecast_hours_viewed:Q'
    )

    # 2b. Highly-Sensitive Tooltip Layer
    fore_tooltips = alt.Chart(connected_forecast_df).mark_circle(
        size=100,
        color='#E50914',
        opacity=0.01
    ).encode(
        x='week:T',
        y='forecast_hours_viewed:Q',
        tooltip=[
            alt.Tooltip('week:T', format='%Y-%m-%d', title='Date'),
            alt.Tooltip('forecast_hours_viewed:Q', format=',.0f', title='Forecast Hours')
        ]
    )

    layered_chart1 = get_dark_theme_chart(alt.layer(hist_line, hist_tooltips, fore_line, fore_tooltips).properties(height=380))
    st.altair_chart(layered_chart1, width="stretch")
    
    st.info(
        f"Showing **{selected_category}**. Forecast model: **{best_overall_model}**, average backtest MAPE {safe_percent(best_overall_mape)}."
    )
    if seasonal_naive_note:
        st.warning(seasonal_naive_note)

with tab2:
    # Isolated Forecast Line chart (Clean solid lines, red)
    fore_only_line = alt.Chart(active_forecast_df).mark_line(
        color='#E50914',
        strokeWidth=3.5
    ).encode(
        x=alt.X('week:T', title='Projection Weeks'),
        y=alt.Y('forecast_hours_viewed:Q', title='Projected Viewing Hours')
    )

    # High-sensitivity Hover Dots for isolated view
    fore_only_tooltips = alt.Chart(active_forecast_df).mark_circle(
        size=100,
        color='#E50914',
        opacity=0.01
    ).encode(
        x='week:T',
        y='forecast_hours_viewed:Q',
        tooltip=[
            alt.Tooltip('week:T', format='%Y-%m-%d', title='Projection Week'),
            alt.Tooltip('forecast_hours_viewed:Q', format=',.0f', title='Projected Hours')
        ]
    )

    layered_chart2 = get_dark_theme_chart(alt.layer(fore_only_line, fore_only_tooltips).properties(height=380))
    st.altair_chart(layered_chart2, width="stretch")
    st.write(
        f"The next 8 weeks only, for **{selected_category}**."
    )

with tab3:
    st.markdown("### Platform Forecasting Model Leaderboard")
    
    col_lead_l, col_lead_r = st.columns([1.2, 0.8])
    with col_lead_l:
        st.dataframe(
            eval_df.sort_values("MAPE").style.format(
                {
                    "RMSE": "{:,.0f}",
                    "MAE": "{:,.0f}",
                    "MAPE": "{:.2%}",
                }
            ),
            width="stretch",
        )
        st.caption("Total demand only. Average error over 12 separate 8-week forecasts, each using past data only. The top models are close, so the ranking is not final.")
        
    with col_lead_r:
        if focused_category is not None:
            st.markdown(f"""
                <div class="insight-card" style="margin-top:0px;">
                    <strong>Segment Specific Best Fit</strong>
                    <p style="color:#aaaaaa; font-size:0.9rem;">For the active focus <strong>{focused_category}</strong>, the model with the lowest backtest error is:</p>
                    <ul style="margin-top:10px;">
                        <li>Best Algorithm: <strong style="color:#E50914;">{best_overall_model}</strong></li>
                        <li>Average Backtest Error: <strong style="color:#E50914;">{safe_percent(best_overall_mape)} MAPE</strong></li>
                        <li>Horizon Status: <strong>8 Weeks Active</strong></li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div class="insight-card" style="margin-top:0px;">
                    <strong>Submodel Category Summary</strong>
                    <p style="color:#aaaaaa; font-size:0.9rem;">Each category uses the model with its own lowest backtest error:</p>
                    <table style="width:100%; color:#e5e5e5; font-size:0.85rem; border-collapse: collapse; margin-top:8px;">
                        <tr style="border-bottom:1px solid #333; text-align:left;">
                            <th style="padding:4px;">Segment</th>
                            <th style="padding:4px;">Model</th>
                            <th style="padding:4px;">MAPE</th>
                        </tr>
                        { "".join([f"<tr style='border-bottom:1px solid #222;'><td style='padding:4px;'>{r['category']}</td><td style='padding:4px;'>{r['best_model']}</td><td style='padding:4px; color:#E50914;'>{r['best_mape']:.2%}</td></tr>" for _, r in category_summary_df.iterrows()]) }
                    </table>
                </div>
            """, unsafe_allow_html=True)

with tab4:
    available_categories = sorted(category_dashboard_df["category"].dropna().unique().tolist())
    category_index = available_categories.index(focused_category) if focused_category in available_categories else 0
    category_choice = st.selectbox("Choose a category", options=available_categories, index=category_index)
    category_view = category_dashboard_df[category_dashboard_df["category"] == category_choice].sort_values("week")
    category_history = category_view[category_view["data_type"] == "Historical"].copy()
    category_forecast = category_view[category_view["data_type"] == "Forecast"].copy()

    # Prepend last history row to category forecast to close the gap
    if not category_history.empty and not category_forecast.empty:
        last_cat_hist = category_history.tail(1).copy()
        connected_category_forecast = pd.concat([last_cat_hist, category_forecast], ignore_index=True)
    else:
        connected_category_forecast = category_forecast

    # 1. Historical Layer
    cat_hist_line = alt.Chart(category_history).mark_line(
        color='#888888',
        strokeWidth=2.5
    ).encode(
        x=alt.X('week:T', title='Timeline'),
        y=alt.Y('weekly_hours_viewed:Q', title='Weekly Viewing Hours')
    )

    # 1b. Highly-Sensitive Tooltip Layer
    cat_hist_tooltips = alt.Chart(category_history).mark_circle(
        size=100,
        color='#888888',
        opacity=0.01
    ).encode(
        x='week:T',
        y='weekly_hours_viewed:Q',
        tooltip=[
            alt.Tooltip('week:T', format='%Y-%m-%d', title='Date'),
            alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Historical Hours')
        ]
    )

    # 2. Connected Forecast Layer
    cat_fore_line = alt.Chart(connected_category_forecast).mark_line(
        color='#E50914',
        strokeWidth=3.0
    ).encode(
        x='week:T',
        y='weekly_hours_viewed:Q'
    )

    # 2b. Highly-Sensitive Tooltip Layer
    cat_fore_tooltips = alt.Chart(connected_category_forecast).mark_circle(
        size=100,
        color='#E50914',
        opacity=0.01
    ).encode(
        x='week:T',
        y='weekly_hours_viewed:Q',
        tooltip=[
            alt.Tooltip('week:T', format='%Y-%m-%d', title='Date'),
            alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Forecast Hours')
        ]
    )

    layered_chart4 = get_dark_theme_chart(alt.layer(cat_hist_line, cat_hist_tooltips, cat_fore_line, cat_fore_tooltips).properties(height=380))
    st.altair_chart(layered_chart4, width="stretch")

    category_best_row = category_summary_df[category_summary_df["category"] == category_choice].iloc[0]
    st.success(
        f"Best model for {category_choice}: {category_best_row['best_model']} | Average backtest MAPE: {category_best_row['best_mape']:.2%} | Forecast horizon: {int(category_best_row['forecast_weeks'])} weeks"
    )

# -----------------------------------------------------------------------------
# 9. EXPLORATORY DATA ANALYSIS (EDA) SECTION (Polished Interactive Charts)
# -----------------------------------------------------------------------------
st.markdown("<div class='section-title'>Exploratory Data Analysis (EDA)</div>", unsafe_allow_html=True)
eda1, eda2, eda3 = st.tabs([
    "Distribution of Weekly Hours Viewed",
    "Total Hours Viewed by Format / Segment Portfolio",
    "Seasonal Month-of-Year Patterns",
])

# Process reactive EDA dataframes
if focused_category is not None:
    eda_hist_df = df[df["category"] == focused_category]
    eda_weekly_df = active_history_df
else:
    eda_hist_df = df
    eda_weekly_df = weekly

with eda1:
    # Interactive Distribution Histogram in Altair
    hist_eda = alt.Chart(eda_weekly_df).mark_bar(
        color='#B00710',
        stroke='#0c0c0c',
        strokeWidth=1
    ).encode(
        x=alt.X('weekly_hours_viewed:Q', bin=alt.Bin(maxbins=15), title='Weekly Hours Viewed Band'),
        y=alt.Y('count():Q', title='Frequency of Weeks'),
        tooltip=[
            alt.Tooltip('weekly_hours_viewed:Q', bin=alt.Bin(maxbins=15), title='Hours Viewed Band'),
            alt.Tooltip('count():Q', title='Weeks Count')
        ]
    ).properties(height=350)
    
    st.altair_chart(get_dark_theme_chart(hist_eda), width="stretch")
    st.write(f"How often each level of weekly viewing occurs for **{selected_category}**.")

with eda2:
    if focused_category is not None:
        # Dynamic category bars: Highlights chosen item in Crimson and others in soft grey
        category_totals = df.groupby("category", as_index=False)["weekly_hours_viewed"].sum().sort_values("weekly_hours_viewed")
        category_totals["is_focused"] = category_totals["category"] == focused_category
        
        # Version-Proof conditional mapping in pandas
        category_totals["color_val"] = category_totals["is_focused"].map({True: '#E50914', False: '#262626'})
        
        category_chart = alt.Chart(category_totals).mark_bar(
            stroke='#141414',
            strokeWidth=1
        ).encode(
            x=alt.X('weekly_hours_viewed:Q', title='Aggregate Viewed Hours'),
            y=alt.Y('category:N', sort='-x', title='Category Segment'),
            color=alt.Color('color_val:N', scale=None),
            tooltip=[
                alt.Tooltip('category:N', title='Category'),
                alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Total Viewed Hours')
            ]
        ).properties(height=350)
        
        st.altair_chart(get_dark_theme_chart(category_chart), width="stretch")
        st.write(f"Portfolio Segment Scale: '{focused_category}' Highlighted in red.")
    else:
        # Global format bar chart (TV vs Films)
        format_totals = df.groupby("Format", as_index=False)["weekly_hours_viewed"].sum()
        
        format_chart = alt.Chart(format_totals).mark_bar(
            stroke='#141414',
            strokeWidth=1.5
        ).encode(
            x=alt.X('Format:N', title='Portfolio Formats'),
            y=alt.Y('weekly_hours_viewed:Q', title='Aggregate Viewed Hours'),
            color=alt.Color('Format:N', scale=alt.Scale(domain=['TV', 'Films'], range=['#E50914', '#500005']), legend=None),
            tooltip=[
                alt.Tooltip('Format:N', title='Format Portfolio'),
                alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Aggregate Hours')
            ]
        ).properties(height=350)
        
        st.altair_chart(get_dark_theme_chart(format_chart), width="stretch")
        st.write("Total Top 10 viewing hours by format, across all weeks.")

with eda3:
    # Monthly Seasonality averages
    monthly_avg = eda_weekly_df.groupby("month")["weekly_hours_viewed"].mean().reset_index()
    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    }
    monthly_avg["month_label"] = monthly_avg["month"].map(month_names)
    
    season_chart = alt.Chart(monthly_avg).mark_bar(
        color='#B00710',
        stroke='#141414',
        strokeWidth=1
    ).encode(
        x=alt.X('month_label:N', sort=alt.EncodingSortField(field='month', order='ascending'), title='Month of Year'),
        y=alt.Y('weekly_hours_viewed:Q', title='Average Weekly Hours Viewed'),
        tooltip=[
            alt.Tooltip('month_label:N', title='Month'),
            alt.Tooltip('weekly_hours_viewed:Q', format=',.0f', title='Avg Weekly Volume')
        ]
    ).properties(height=350)
    
    st.altair_chart(get_dark_theme_chart(season_chart), width="stretch")
    st.write(f"Average weekly hours by month. With about 5 years of data, one big release can lift a month's average.")

# -----------------------------------------------------------------------------
# 10. MANAGEMENT INSIGHTS & RECOMMENDATIONS (Glow HTML Symmetrical Layout - image_7b0788.png)
# -----------------------------------------------------------------------------
st.markdown("<div class='section-title'>Management Insights & Strategic Playbook</div>", unsafe_allow_html=True)

# Segment specific recommendation copying
if focused_category is not None:
    rec_one = f"Use the <strong>{focused_category}</strong> forecast as a direction, not an exact target. Its average error is {safe_percent(best_overall_mape)}."
    rec_two = "Check the release schedule before acting on the forecast, because the models do not know about upcoming titles."
    rec_three = f"Plan for a range around the forecast weekly average of {format_number(forecast_8w_avg)} hours."
    rec_four = "Use the total forecast for capacity planning, since it is more accurate than any single category."
else:
    tv_share = df.loc[df["Format"] == "TV", "weekly_hours_viewed"].sum() / df["weekly_hours_viewed"].sum()
    peak_month = weekly.groupby("month")["weekly_hours_viewed"].mean().idxmax()
    peak_month_name = pd.Timestamp(2000, int(peak_month), 1).strftime("%B")
    rec_one = f"Plan most capacity around TV, which makes up {tv_share:.0%} of Top 10 viewing hours."
    rec_two = f"Prepare for higher demand around New Year. {peak_month_name} has the highest average weekly hours."
    rec_three = "Check the release schedule before acting on the forecast, because the models do not know about upcoming titles."
    rec_four = "Use category forecasts as a direction only, since their errors are higher than the total."

# Unified HTML Flex Row to guarantee absolute symmetrical matching height (Fixes image_7b0788.png)
st.markdown(
    f"""
    <div class="insights-flex-container">
        <!-- Card 1: Key Analytics Readout -->
        <div class="insight-card">
            <strong>Key Analytics Readout: {selected_category}</strong>
            <ul style="margin-top: 10px;">
                <li>The forecast covers the next <strong>8 weeks</strong>.</li>
                <li>Average backtest error: <strong>{safe_percent(best_overall_mape)}</strong> MAPE.</li>
                <li>The model with the lowest backtest error for this view is <strong>{best_overall_model}</strong>.</li>
                <li>The forecast weekly average is <strong style="color:#E50914;">{executive_forecast_direction:+.1%}</strong> compared with the average of all past weeks.</li>
                <li>The data covers Top 10 titles only, not everything watched on Netflix.</li>
            </ul>
        </div>
        <!-- Card 2: Strategic Playbook Directives -->
        <div class="insight-card">
            <strong>Strategic Playbook Directives</strong>
            <ol style="margin-top: 10px;">
                <li>{rec_one}</li>
                <li>{rec_two}</li>
                <li>{rec_three}</li>
                <li>{rec_four}</li>
                <li>Rerun the notebook when new weekly data arrives, and compare the forecast with what happened.</li>
            </ol>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)