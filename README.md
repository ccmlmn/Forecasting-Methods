# Netflix Weekly Viewing Forecasting

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-Dashboard-E50914?logo=streamlit&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-Models-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="statsmodels" src="https://img.shields.io/badge/statsmodels-ARIMA-4B8BBE">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green">
</p>

Short-horizon demand forecasting on Netflix's global weekly Top 10 data. 255 weeks of history (Jul 2021 – May 2026), seven models compared over 12 separate 8-week backtests, and an 8-week forecast served through a Streamlit dashboard.

![Streamlit dashboard](images/dashboard.png)

## Table of Contents

- [Business Problem](#business-problem)
- [Results](#results)
- [Quickstart](#quickstart)
- [Structure](#structure)
- [Dataset](#dataset)
- [Method](#method)
- [Key Takeaways](#key-takeaways)
- [Limitations](#limitations)
- [Tech Stack](#tech-stack)

## Business Problem

Streaming demand is volatile and content-driven: a single tentpole release can move aggregate weekly viewing hours by hundreds of millions. Planning teams need a reliable short-horizon view of platform demand to answer three operational questions:

1. **How many viewing hours should we expect over the next 8 weeks?** — drives streaming capacity and infrastructure provisioning.
2. **Which content segments are trending up or down?** — drives licensing and production budget allocation.
3. **How much do we trust the number?** — every forecast is published alongside its average backtest error.

## Results

Each model predicts 8 weeks ahead using past data only. This is repeated over 12 separate 8-week periods (the last 96 weeks), and the errors are averaged. Ranked by MAPE.

| Model              |            RMSE |             MAE |       MAPE |
| ------------------ | --------------: | --------------: | ---------: |
| **Seasonal Naive** | **122,371,600** |  **97,050,000** | **13.92%** |
| Random Forest      |     121,085,300 |      99,832,630 |     14.73% |
| Linear Regression  |     119,576,400 |      99,215,480 |     15.19% |
| Holt-Winters       |     127,481,000 |     107,121,600 |     15.73% |
| XGBoost            |     131,098,500 |     107,437,700 |     16.23% |
| ARIMA (auto)       |     146,560,400 |     125,538,300 |     18.21% |
| Naive              |     151,919,000 |     132,216,700 |     19.37% |

The top models are close: Seasonal Naive has the lowest MAPE and MAE, while Linear Regression has the lowest RMSE.

![Weekly hours viewed with the 8-week forecast](images/forecast.png)

**Forecast** (`2026-05-24` → `2026-07-12`): ~5.76B total hours, ~720.4M weekly average, using Seasonal Naive.

> Seasonal Naive repeats the same weeks from last year, including last year's hits. The forecast peak of 952M hours (week of 2026-06-28) copies the week *Squid Game* Season 3 was released. Without a similar release this year, that peak is probably too high.

Per-category winners: Films EN — Random Forest (25.33%), TV EN — ARIMA (27.04%), TV Non-EN — Linear Regression (28.28%), Films Non-EN — XGBoost (33.80%).

## Quickstart

Built and tested on Python 3.11.

```bash
git clone https://github.com/ccmlmn/Forecasting-Methods.git
cd Forecasting-Methods

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

Run the analysis (regenerates the CSVs in `Data/` and the PNG figures, about 2–3 minutes):

```bash
jupyter notebook Netflix_Forecasting_Project.ipynb
```

Launch the dashboard at `http://localhost:8501`:

```bash
streamlit run app.py
```

The CSVs are included in the repo, so the dashboard runs straight away. If one is missing, it shows a message instead of a forecast.

## Structure

```
├── Netflix_Forecasting_Project.ipynb   # Cleaning → EDA → modelling → forecast
├── app.py                              # Streamlit dashboard
├── requirements.txt
├── images/                             # Screenshots used in this README
├── *.png                               # Figures written by the notebook (gitignored)
└── Data/
    ├── 2026-05-25_global_weekly.csv        # Raw input
    ├── cleaned_dataset.csv
    ├── evaluation_tables.csv               # Model leaderboard
    ├── forecasted_values.csv               # 8-week global forecast
    ├── powerbi_category_forecasts.csv      # Long-format history + forecast
    └── category_forecast_summary.csv       # Best model + MAPE per category
```

## Dataset

One row per title, per category, per week. 10,200 rows covering 2021-07-04 → 2026-05-17, across four categories (Films/TV × English/Non-English). Target is `weekly_hours_viewed`, aggregated to a weekly platform total.

Link: [Kaggle Netflix Dataset](https://www.kaggle.com/datasets/risakashiwabara/netfllix-weekly-views-data)

## Method

- **Univariate models** (Naive, Seasonal Naive, Holt-Winters, `auto_arima`) use only past weekly totals.
- **ML models** (Linear Regression, Random Forest, XGBoost) use `lag_1`, `lag_2`, `lag_4`, `rolling_mean_4`, `month` and `week_num`. All lag and rolling features use past weeks only. They forecast recursively: each prediction feeds the lags for the next week.
- **Backtest:** 12 non-overlapping 8-week periods in time order, no shuffling. Models are refit before each period on the data available at that point.
- **Selection:** lowest average MAPE. The winner is refit on the full series and used for the 8-week forecast. The same routine runs per category.
- **Seasonality:** decomposition with a 52-week period shows a yearly pattern, mainly a New Year peak.
- Outliers are kept: extreme weeks are real blockbuster releases, not errors.

## Key Takeaways

- A simple baseline is hard to beat: repeating last year has a lower average MAPE than every trained model here.
- Total demand (~14% MAPE) is easier to predict than any single category (25–34%). Treat category numbers as directional.
- Demand has a clear New Year peak. Outside it, large movements mostly follow major releases, which none of these models can see in advance.
- An earlier version reported 4.86% MAPE. That figure was too low because the rolling mean included the week being predicted. This has been fixed.

## Limitations

- Top 10 coverage only, not full-catalogue viewing.
- Top 10 rankings stop following hours viewed from 18 June 2023, when views data first appears. The titles counted before and after that date may not be fully comparable.
- No release calendar, so upcoming hits are not included.
- Point forecasts only — no prediction intervals.
- The winner is chosen and scored on the same backtest, so its error may be slightly optimistic.

## Tech Stack

Python 3.11 · pandas · NumPy · scikit-learn · XGBoost · statsmodels · pmdarima · Matplotlib · Altair · Streamlit
