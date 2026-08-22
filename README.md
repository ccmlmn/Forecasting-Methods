# Netflix Weekly Viewing Forecasting

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-Dashboard-E50914?logo=streamlit&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-Models-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="statsmodels" src="https://img.shields.io/badge/statsmodels-ARIMA-4B8BBE">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green">
</p>

An end-to-end demand forecasting study on Netflix's global weekly Top 10 engagement data. The project takes 255 weeks of viewing history (Jul 2021 – May 2026), engineers autoregressive features, benchmarks four forecasting models against a chronological holdout, and ships the winning model's 8-week projection through an interactive Streamlit dashboard built for non-technical stakeholders.

---

## Table of Contents

- [Business Problem](#business-problem)
- [Key Results](#key-results)
- [Project Structure](#project-structure)
- [Quickstart](#quickstart)
- [Dataset](#dataset)
- [Methodology](#methodology)
- [Dashboard](#dashboard)
- [Outputs](#outputs)
- [Business Insights](#business-insights)
- [Limitations & Roadmap](#limitations--roadmap)
- [Tech Stack](#tech-stack)
- [Author](#author)
- [License](#license)

---

## Business Problem

Streaming demand is volatile and content-driven: a single tentpole release can move aggregate weekly viewing hours by hundreds of millions. Planning teams need a reliable short-horizon view of platform demand to answer three operational questions:

1. **How many viewing hours should we expect over the next 8 weeks?** — drives streaming capacity and infrastructure provisioning.
2. **Which content segments are trending up or down?** — drives licensing and production budget allocation.
3. **How much do we trust the number?** — every forecast is published alongside its holdout error, so decisions carry a known confidence envelope.

This project answers all three with a reproducible pipeline and a self-serve dashboard.

## Key Results

Chronological holdout of the **last 8 weeks**, trained on the preceding 243 weeks. Models are ranked by MAPE.

| Rank | Model | RMSE | MAE | MAPE |
|:----:|-------|-----:|----:|-----:|
| 1 | **Linear Regression** | **35,039,084** | **27,020,816** | **4.86%** |
| 2 | XGBoost | 44,181,119 | 39,725,188 | 7.13% |
| 3 | Random Forest | 53,256,970 | 40,761,825 | 7.28% |
| 4 | ARIMA (auto) | 156,285,350 | 145,079,679 | 27.13% |

**Headline forecast** — 8 weeks from `2026-05-24` to `2026-07-12`:

| Metric | Value |
|--------|------:|
| Total projected hours | ~4.69B |
| Projected weekly average | ~586.3M |
| Selected model | Linear Regression (4.86% MAPE) |
| Horizon | 8 weeks (recursive) |

**Per-category model selection** — the best model differs by segment, so each category is fit and scored independently rather than inheriting the global winner:

| Category | Best Model | MAPE |
|----------|------------|-----:|
| Films (English) | Random Forest | 7.05% |
| TV (English) | Linear Regression | 9.42% |
| TV (Non-English) | Linear Regression | 12.35% |
| Films (Non-English) | Random Forest | 17.64% |

> Aggregate demand is markedly easier to predict than any single segment — pooling across categories cancels out release-schedule noise. Non-English Films, the smallest and most release-dependent segment, is the hardest to forecast.

## Project Structure

```
Forecasting Methods/
├── Netflix_Forecasting_Project.ipynb   # End-to-end analysis: cleaning → EDA → modelling → forecast
├── app.py                              # Streamlit dashboard (reads the exported CSVs)
├── requirements.txt                    # Python dependencies
├── Data/
│   ├── 2026-05-25_global_weekly.csv        # Raw source data (input)
│   ├── cleaned_dataset.csv                 # Cleaned dataset (notebook output)
│   ├── evaluation_tables.csv               # Model leaderboard (notebook output)
│   ├── forecasted_values.csv               # 8-week global forecast (notebook output)
│   ├── powerbi_category_forecasts.csv      # Long-format history + forecast per category
│   └── category_forecast_summary.csv       # Best model and MAPE per category
└── README.md
```

Generated figures (`historical_trend.png`, `acf_pacf_plots.png`, `forecast_plots.png`, `category_forecast_4panel.png`) are written by the notebook at runtime and intentionally excluded from version control.

## Quickstart

**Prerequisites:** Python 3.11+

```bash
# 1. Clone
git clone https://github.com/ccmlmn/Forecasting-Methods.git
cd Forecasting-Methods

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate         # Windows
# source venv/bin/activate      # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

**Reproduce the analysis** — run every cell top to bottom; this regenerates all CSVs in `Data/` and the PNG figures:

```bash
jupyter notebook Netflix_Forecasting_Project.ipynb
```

**Launch the dashboard:**

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. It reads the exported CSVs from `Data/` and falls back to representative synthetic data if a file is missing, so the dashboard renders even before the notebook has been run.

## Dataset

Netflix global weekly Top 10 engagement data — one row per title, per category, per week.

| Property | Value |
|----------|-------|
| Coverage | 2021-07-04 → 2026-05-17 (255 weeks) |
| Rows | 10,200 |
| Grain | title × category × week |
| Categories | Films (English), Films (Non-English), TV (English), TV (Non-English) |
| Target | `weekly_hours_viewed`, aggregated to a weekly platform total |

**Schema**

| Column | Type | Description |
|--------|------|-------------|
| `week` | date | Week-ending date of the reporting period |
| `category` | string | Content segment (format × language) |
| `weekly_rank` | int | Rank 1–10 within its category that week |
| `show_title` | string | Title name |
| `season_title` | string | Season label; `None` for films |
| `weekly_hours_viewed` | int | **Target** — hours viewed during the week |
| `runtime` | float | Title runtime in hours |
| `weekly_views` | float | Views (hours viewed ÷ runtime) |
| `cumulative_weeks_in_top_10` | int | Cumulative weeks the title has charted |

## Methodology

The notebook follows a nine-part structure mirroring a standard forecasting engagement.

### 1–2. Data Understanding & Cleaning
Missing-value, duplicate, and dtype audits. `week` is cast to datetime and `season_title` nulls are filled with `None` (films have no season). Outliers are detected by the IQR rule but **deliberately retained** — extreme weeks are genuine blockbuster releases, not data errors, and removing them would bias the model against exactly the weeks that matter most for capacity planning.

### 3. Exploratory Data Analysis
Historical trend, demand distribution, format split (TV vs. Films), language split (English vs. Non-English), and month-of-year seasonality — each paired with an explicit business implication.

### 4. Feature Engineering
Six features capture autoregressive momentum and seasonality:

| Feature | Rationale |
|---------|-----------|
| `lag_1`, `lag_2`, `lag_4` | Viewing habits are strongly autoregressive; week-over-week and month-ago carryover |
| `rolling_mean_4` | 4-week momentum, smoothing single-release volatility |
| `month` | Annual seasonality (holiday and summer windows) |
| `week_num` | ISO week number, for finer intra-year cycles |

### 4.5. Stationarity Testing
Augmented Dickey-Fuller test plus ACF/PACF plots, to establish whether differencing is required before ARIMA fitting and to justify the lag structure chosen above.

### 5–6. Modelling & Evaluation
- **Split:** chronological — the final 8 weeks are held out. No random shuffling, which would leak future information into training.
- **Models:** Linear Regression, Random Forest, XGBoost, and `auto_arima` wrapped in a scikit-learn–compatible interface for a like-for-like comparison.
- **Metrics:** RMSE (penalises large misses), MAE (interpretable in hours), MAPE (scale-free, used for final selection).

### 7. Forecasting
The lowest-MAPE model is refit on the **full** series, then projected 8 weeks ahead **recursively**: each prediction is appended to the history and used to construct the lag and rolling features for the next step. The same routine runs per category to produce segment-level projections.

### 8–9. Insights & Recommendations
Findings are translated into content-investment, scheduling, and capacity-planning recommendations.

## Dashboard

A Netflix-themed Streamlit console (`app.py`) that turns the model outputs into a self-serve tool:

- **Executive summary** — selected model, holdout MAPE, and projected vs. historical demand delta as headline KPIs.
- **Category focus control** — a sidebar selector that reactively re-filters every KPI, chart, and recommendation on the page.
- **Forecast tabs** — history vs. forecast (visually joined at the handoff week), isolated forecast horizon, the model leaderboard, and a per-category view.
- **EDA tabs** — demand distribution, portfolio scale by format/segment, and month-of-year seasonality.
- **Strategic playbook** — recommendations that adapt to the active segment.
- **Graceful degradation** — every loader falls back to representative synthetic data, so the dashboard is demo-ready on any machine.

Charts are built with Altair on a custom dark theme, with high-sensitivity hover layers for point-level inspection.

## Outputs

| File | Contents | Consumer |
|------|----------|----------|
| `Data/cleaned_dataset.csv` | Analysis-ready dataset | Notebook, dashboard |
| `Data/evaluation_tables.csv` | RMSE / MAE / MAPE per model | Dashboard leaderboard |
| `Data/forecasted_values.csv` | 8-week global forecast | Dashboard, planning |
| `Data/powerbi_category_forecasts.csv` | Long-format history + forecast, tagged `Historical` / `Forecast` | Power BI, dashboard |
| `Data/category_forecast_summary.csv` | Best model, train/test/forecast weeks, MAPE per category | Dashboard, model governance |

The Power BI export is deliberately long-format with a `data_type` discriminator, so it drops straight into a BI tool without reshaping.

## Business Insights

- **Demand is content-driven, not calendar-driven.** The historical series is volatile with sharp peaks around major releases. Scheduling tentpole titles into historically soft weeks smooths the valleys and flattens infrastructure peak-to-average ratios.
- **Aggregate demand is highly predictable (~4.9% MAPE); segments are not (7–18%).** Forecast at the platform level for capacity, and treat per-category numbers as directional rather than precise.
- **Simple beats complex on this series.** Linear Regression on lag features outperforms both tree ensembles and ARIMA — with 243 training weeks, high-variance learners overfit release-driven spikes, and univariate ARIMA cannot use the engineered momentum features at all.
- **English-language content dominates aggregate hours**, but Non-English viewership is substantial enough to justify continued localized investment.
- **Month-of-year seasonality is real and actionable** — align premieres and marketing spend with high-engagement windows, or use them deliberately to lift soft months.

## Limitations & Roadmap

Known constraints, stated explicitly so the results are read correctly:

- **Top 10 coverage only.** The source data captures charting titles, not full-catalogue viewing, so totals represent Top 10 demand rather than total platform hours.
- **Recursive forecasting compounds error.** Predictions feed the lag features of subsequent steps, so accuracy degrades across the 8-week horizon; the reported MAPE is a single holdout figure, not a per-step guarantee.
- **No prediction intervals.** Point forecasts only — the models do not currently quantify uncertainty around each week.
- **The ARIMA comparison is univariate.** The wrapper fits on the target series alone and ignores the engineered features, so its weaker score reflects the information available to it, not a tuned ceiling.
- **Single holdout window.** Evaluation uses one chronological split rather than rolling-origin cross-validation.

Planned improvements:

- [ ] Rolling-origin (walk-forward) cross-validation for more robust model selection
- [ ] Bootstrapped prediction intervals on every forecast week
- [ ] SARIMA / Prophet benchmarks with explicit seasonal terms
- [ ] Release-calendar and holiday regressors as exogenous features
- [ ] Scheduled retraining so the dashboard refreshes as new weeks land

## Tech Stack

| Layer | Tools |
|-------|-------|
| Language | Python 3.11 |
| Data | pandas, NumPy |
| Modelling | scikit-learn, XGBoost, statsmodels, pmdarima |
| Visualisation | Matplotlib (notebook), Altair (dashboard) |
| Application | Streamlit |
| BI handoff | Power BI (via CSV export) |

## Author

**ccmlmn** — [GitHub](https://github.com/ccmlmn)

Built as a data science mini-project covering the full forecasting lifecycle: data understanding, cleaning, EDA, feature engineering, model benchmarking, forecasting, and stakeholder delivery.

## License

Distributed under the MIT License.
