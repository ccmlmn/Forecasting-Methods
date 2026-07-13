from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"


st.set_page_config(
    page_title="Netflix Weekly Viewing Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
        :root {
            --bg-main: #f8fafc;
            --text-strong: #0f172a;
            --text-muted: #475569;
            --accent: #dc2626;
            --accent-soft: #fee2e2;
        }
        html, body, [class*="css"] {
            font-family: "Segoe UI", "Inter", sans-serif;
        }
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(220, 38, 38, 0.08), transparent 28%),
                radial-gradient(circle at top right, rgba(17, 24, 39, 0.08), transparent 24%),
                linear-gradient(180deg, #ffffff 0%, var(--bg-main) 100%);
        }
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .hero {
            background: linear-gradient(135deg, #111827 0%, #1f2937 50%, #0f172a 100%);
            color: white;
            padding: 1.6rem 1.9rem;
            border-radius: 1.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 14px 36px rgba(15, 23, 42, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        .hero h1, .hero p {
            margin: 0;
        }
        .hero p {
            margin-top: 0.35rem;
            color: #d1d5db;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.9rem;
            margin: 0.4rem 0 1rem 0;
        }
        .summary-card {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #e2e8f0;
            border-radius: 1rem;
            padding: 1rem 1rem 0.9rem 1rem;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.05);
        }
        .summary-card .label {
            color: var(--text-muted);
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }
        .summary-card .value {
            color: var(--text-strong);
            font-size: 1.25rem;
            font-weight: 800;
            line-height: 1.25;
        }
        .summary-card .detail {
            margin-top: 0.35rem;
            color: var(--text-muted);
            font-size: 0.92rem;
        }
        .metric-card {
            background: linear-gradient(135deg, #ffffff 0%, #fff7f7 100%);
            border: 1px solid #fecaca;
            padding: 1rem 1rem 0.75rem 1rem;
            border-radius: 1rem;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
            color: var(--text-strong);
        }
        .metric-card p,
        .metric-card li,
        .metric-card strong,
        .insight-box p,
        .insight-box li,
        .insight-box strong {
            color: var(--text-strong);
        }
        .section-title {
            font-size: 1.15rem;
            font-weight: 700;
            margin-top: 1rem;
            margin-bottom: 0.25rem;
            color: var(--text-strong);
        }
        .insight-box {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 4px solid var(--accent);
            border-radius: 1rem;
            padding: 1rem 1rem 0.85rem 1rem;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.04);
            color: var(--text-strong);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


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
    return f"{value:.1%}"


def plot_series(ax, x, y, label, color, linestyle="-", linewidth=2.2):
    ax.plot(x, y, label=label, color=color, linestyle=linestyle, linewidth=linewidth)


df = load_base_data()
weekly = build_weekly_demand(df)
forecast_df = load_csv("forecasted_values.csv")
forecast_df["week"] = pd.to_datetime(forecast_df["week"])
eval_df = load_csv("evaluation_tables.csv")
category_dashboard_df = load_csv("powerbi_category_forecasts.csv")
category_dashboard_df["week"] = pd.to_datetime(category_dashboard_df["week"])
category_summary_df = load_csv("category_forecast_summary.csv")

df["Format"] = df["category"].apply(lambda value: "TV" if "TV" in value else "Films")

best_overall_model = eval_df.loc[eval_df["MAPE"].idxmin(), "Model"]
best_overall_mape = float(eval_df["MAPE"].min())
best_overall_rmse = float(eval_df.loc[eval_df["MAPE"].idxmin(), "RMSE"])
best_overall_mae = float(eval_df.loc[eval_df["MAPE"].idxmin(), "MAE"])

forecast_8w_total = float(forecast_df["forecast_hours_viewed"].sum())
forecast_8w_avg = float(forecast_df["forecast_hours_viewed"].mean())
historical_avg_weekly = float(weekly["weekly_hours_viewed"].mean())
latest_history_week = weekly["week"].max()

st.markdown(
    """
    <div class="hero">
        <h1>Netflix Weekly Viewing Dashboard</h1>
        <p>Executive view of historical demand, 8-week forecasts, model performance, EDA findings, and management guidance.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    f"Historical data spans {weekly['week'].min().date()} to {latest_history_week.date()}. Forecast horizon: next 8 weeks."
)

st.sidebar.header("Dashboard Controls")
top_categories = sorted(df["category"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Category focus", options=["All categories"] + top_categories)
focused_category = None if selected_category == "All categories" else selected_category
st.sidebar.markdown(
    """
    **Executive framing**
    - Use the overview to see whether demand is expected to rise or soften.
    - Use the evaluation table to judge model quality.
    - Use category views to see which content clusters are most resilient.
    """
)

if focused_category is not None:
    st.sidebar.success(f"Category focus active: {focused_category}")

if focused_category is not None:
    st.info(
        f"Sidebar focus applied: the category-level view below defaults to {focused_category}, so the selected segment is now visible without extra clicks."
    )

executive_forecast_direction = forecast_8w_avg / historical_avg_weekly - 1
best_category_row = category_summary_df.sort_values("best_mape").iloc[0]
top_two_models = eval_df.sort_values("MAPE").head(2)

st.markdown("<div class='section-title'>Executive Summary</div>", unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="summary-grid">
        <div class="summary-card">
            <div class="label">Forecast horizon</div>
            <div class="value">8 weeks</div>
            <div class="detail">Short-term planning window used for demand, capacity, and content timing.</div>
        </div>
        <div class="summary-card">
            <div class="label">Best overall model</div>
            <div class="value">{best_overall_model}</div>
            <div class="detail">Lowest holdout MAPE at {safe_percent(best_overall_mape)}.</div>
        </div>
        <div class="summary-card">
            <div class="label">Demand outlook</div>
            <div class="value">{executive_forecast_direction:+.1%}</div>
            <div class="detail">Forecast average vs. historical weekly average.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("8-week forecast total", format_number(forecast_8w_total))
col2.metric("Forecast weekly average", format_number(forecast_8w_avg))
col3.metric("Historical weekly average", format_number(historical_avg_weekly))
col4.metric("Best category model", f"{best_category_row['category']}: {best_category_row['best_model']}")

st.markdown(
    f"""
    <div class="metric-card">
        <strong>Boardroom readout:</strong> The aggregate forecast indicates demand is expected to shift by {executive_forecast_direction:+.1%} relative to the historical weekly average. Linear Regression is the strongest aggregate model, while the best category-level fit is {best_category_row['best_model']} for {best_category_row['category']}. The next action for management is to use the 8-week horizon to align content releases, promotional spend, and capacity planning.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div class='section-title'>Forecast & Model Performance</div>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs([
    "Overall history + forecast",
    "Forecast only",
    "Model evaluation",
    "Category-level view",
])

with tab1:
    fig, ax = plt.subplots(figsize=(12, 5))
    plot_series(ax, weekly["week"], weekly["weekly_hours_viewed"], "Historical", "#111827")
    plot_series(ax, forecast_df["week"], forecast_df["forecast_hours_viewed"], "Forecast", "#dc2626", linestyle="--")
    ax.set_title("Overall weekly hours viewed: history and 8-week forecast")
    ax.set_xlabel("Week")
    ax.set_ylabel("Hours viewed")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig, clear_figure=True)
    st.info(
        f"Linear Regression is the best overall model. It achieved the lowest error on the holdout window, with RMSE {format_number(best_overall_rmse)}, MAE {format_number(best_overall_mae)}, and MAPE {safe_percent(best_overall_mape)}."
    )

with tab2:
    fig, ax = plt.subplots(figsize=(12, 5))
    plot_series(ax, forecast_df["week"], forecast_df["forecast_hours_viewed"], "8-week forecast", "#dc2626", linestyle="--")
    ax.set_title("8-week overall forecast")
    ax.set_xlabel("Week")
    ax.set_ylabel("Forecast hours viewed")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig, clear_figure=True)
    st.write(
        "The forecast is intended for near-term planning, such as content promotion timing, platform capacity planning, and license allocation."
    )

with tab3:
    st.dataframe(
        eval_df.sort_values("MAPE").style.format(
            {
                "RMSE": "{:,.0f}",
                "MAE": "{:,.0f}",
                "MAPE": "{:.2%}",
            }
        ),
        use_container_width=True,
        height=260,
    )
    st.write("Model takeaway: lower MAPE was prioritized because management wants a relative-error view of forecast quality.")

with tab4:
    available_categories = sorted(category_dashboard_df["category"].dropna().unique().tolist())
    category_index = available_categories.index(focused_category) if focused_category in available_categories else 0
    category_choice = st.selectbox("Choose a category", options=available_categories, index=category_index)
    category_view = category_dashboard_df[category_dashboard_df["category"] == category_choice].sort_values("week")
    category_history = category_view[category_view["data_type"] == "Historical"]
    category_forecast = category_view[category_view["data_type"] == "Forecast"]

    fig, ax = plt.subplots(figsize=(12, 5))
    if not category_history.empty:
        plot_series(ax, category_history["week"], category_history["weekly_hours_viewed"], "Historical", "#111827")
    if not category_forecast.empty:
        plot_series(ax, category_forecast["week"], category_forecast["weekly_hours_viewed"], "Forecast", "#dc2626", linestyle="--")
    ax.set_title(f"{category_choice}: historical and forecast weekly hours viewed")
    ax.set_xlabel("Week")
    ax.set_ylabel("Hours viewed")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig, clear_figure=True)

    category_best_row = category_summary_df[category_summary_df["category"] == category_choice].iloc[0]
    st.success(
        f"Best model for {category_choice}: {category_best_row['best_model']} | Best MAPE: {category_best_row['best_mape']:.2%} | Forecast horizon: {int(category_best_row['forecast_weeks'])} weeks"
    )

    if selected_category != "All categories":
        st.info(
            f"Sidebar focus applied: the executive lens is currently centered on {selected_category}. This is useful if leadership wants to inspect one segment before making spend or release decisions."
        )

st.markdown("<div class='section-title'>EDA</div>", unsafe_allow_html=True)
eda1, eda2, eda3 = st.tabs([
    "Distribution of weekly hours viewed",
    "Total hours viewed by category",
    "Average weekly viewing hours by month",
])

with eda1:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.hist(weekly["weekly_hours_viewed"], bins=20, edgecolor="black", color="#2563eb", alpha=0.8)
    ax.set_title("Distribution of weekly hours viewed")
    ax.set_xlabel("Weekly hours viewed")
    ax.set_ylabel("Frequency")
    ax.grid(axis="y", alpha=0.2)
    st.pyplot(fig, clear_figure=True)
    st.write(
        "Most weeks cluster around the central demand band, with a right tail of very large content-driven spikes."
    )

with eda2:
    category_totals = df.groupby("Format", as_index=False)["weekly_hours_viewed"].sum().sort_values("weekly_hours_viewed", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(category_totals["Format"], category_totals["weekly_hours_viewed"], color=["#1d4ed8", "#f97316"])
    ax.set_title("Total hours viewed by category format")
    ax.set_xlabel("Format")
    ax.set_ylabel("Hours viewed")
    ax.grid(axis="y", alpha=0.2)
    st.pyplot(fig, clear_figure=True)
    st.write(
        "Films and TV both contribute substantial viewing volume. This supports a balanced content portfolio rather than an all-or-nothing allocation strategy."
    )

with eda3:
    monthly_avg = weekly.groupby(weekly["week"].dt.month, as_index=False)["weekly_hours_viewed"].mean()
    monthly_avg.columns = ["month", "weekly_hours_viewed"]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(monthly_avg["month"], monthly_avg["weekly_hours_viewed"], color="#16a34a")
    ax.set_title("Average weekly viewing hours by month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Average weekly hours viewed")
    ax.set_xticks(range(1, 13))
    ax.grid(axis="y", alpha=0.2)
    st.pyplot(fig, clear_figure=True)
    st.write(
        "Monthly demand is seasonal, so major releases and campaigns should be timed into stronger months or used to support weaker ones."
    )

st.markdown("<div class='section-title'>Management Insights & Recommendations</div>", unsafe_allow_html=True)
insight1, insight2 = st.columns([1.15, 0.85])

with insight1:
    st.markdown(
        f"""
        <div class="insight-box">
        <strong>What the dashboard says</strong>

        - The planning horizon is 8 weeks, which is short enough for action and long enough to guide operating decisions.
        - Linear Regression is the best overall model for aggregate weekly demand.
        - Random Forest is the best fit for the film categories, while Linear Regression is best for TV categories.
        - Demand remains cyclical and content-driven, so timing matters as much as volume.
        - The top two aggregate models are {top_two_models.iloc[0]['Model']} and {top_two_models.iloc[1]['Model']}.
        </div>
        """
    )

with insight2:
    st.markdown(
        """
        <div class="insight-box">
        <strong>Management recommendations</strong>

        1. Prioritize English-language content because it drives the largest share of viewing hours.
        2. Use the 8-week forecast to time marketing and capacity planning before demand peaks.
        3. Stagger tentpole releases instead of clustering them in the same period.
        4. Maintain investment in high-growth non-English titles, but keep the core spend centered on high-volume formats.
        5. Use the category-level forecast to spot segments that need more promotion or licensing support.
        6. Review the category summary table before committing promotional budget, because the best model differs by content segment.
        </div>
        """
    )

st.markdown(
    """
    <div class="metric-card">
        <strong>Executive note:</strong> The dashboard is designed for management review. It highlights the forecast horizon, model choice, error profile, and business implications in one place so planning decisions can be made quickly.
    </div>
    """,
    unsafe_allow_html=True,
)
