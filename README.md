# Netflix Weekly Viewing Forecasting

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-Dashboard-E50914?logo=streamlit&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-Models-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="statsmodels" src="https://img.shields.io/badge/statsmodels-ARIMA-4B8BBE">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green">
</p>

Short-horizon demand forecasting on Netflix's global weekly Top 10 data. 255 weeks of history (Jul 2021 – May 2026), four models benchmarked on a chronological holdout, and an 8-week forecast served through a Streamlit dashboard.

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
3. **How much do we trust the number?** — every forecast is published alongside its holdout error, so decisions carry a known confidence envelope.

## Results

Holdout: last 8 weeks, trained on the preceding 243. The lag and rolling-mean features consume the first 4 of the 255 weeks, leaving 251 modelling rows (243 train + 8 test). Ranked by MAPE.

| Model | RMSE | MAE | MAPE |
|-------|-----:|----:|-----:|
| **Linear Regression** | **35,039,084** | **27,020,816** | **4.86%** |
| XGBoost | 44,181,119 | 39,725,188 | 7.13% |
| Random Forest | 53,256,970 | 40,761,825 | 7.28% |
| ARIMA (auto) | 156,285,350 | 145,079,679 | 27.13% |

**Forecast** (`2026-05-24` → `2026-07-12`): ~4.69B total hours, ~586.3M weekly average, using Linear Regression.

Per-category winners: Films EN — Random Forest (7.05%), TV EN — Linear Regression (9.42%), TV Non-EN — Linear Regression (12.35%), Films Non-EN — Random Forest (17.64%). Aggregate demand is much easier to predict than any single segment.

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

Run the analysis (regenerates all CSVs in `Data/` and the PNG figures):

```bash
jupyter notebook Netflix_Forecasting_Project.ipynb
```

Launch the dashboard at `http://localhost:8501`:

```bash
streamlit run app.py
```

The dashboard falls back to synthetic data if a CSV is missing, so it runs before the notebook has been executed.

## Structure

```
├── Netflix_Forecasting_Project.ipynb   # Cleaning → EDA → modelling → forecast
├── app.py                              # Streamlit dashboard
├── requirements.txt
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

- **Features:** `lag_1`, `lag_2`, `lag_4`, `rolling_mean_4`, `month`, `week_num`.
- **Split:** chronological — last 8 weeks held out, no shuffling. Rows with incomplete lag/rolling windows are dropped first, so 251 of the 255 weeks are usable.
- **Models:** Linear Regression, Random Forest, XGBoost, `auto_arima`. Selected on MAPE.
- **Forecast:** winning model refit on the full series, projected 8 weeks recursively — each prediction feeds the lags for the next step. Same routine runs per category.
- Outliers are detected but retained: extreme weeks are real blockbuster releases, not errors.

## Key Takeaways

- Demand is content-driven, not calendar-driven — sharp peaks around major releases.
- Aggregate demand is predictable (~4.9% MAPE); segments are not (7–18%). Forecast at platform level for capacity; treat category numbers as directional.
- Simple beats complex — with only 243 training weeks, tree ensembles overfit release spikes and univariate ARIMA can't use the engineered features.

## Limitations

- Top 10 coverage only, not full-catalogue viewing.
- Recursive forecasting compounds error across the horizon; MAPE is a single holdout figure, not a per-step guarantee.
- Point forecasts only — no prediction intervals.
- One chronological split rather than rolling-origin cross-validation.

## Tech Stack

Python 3.11 · pandas · NumPy · scikit-learn · XGBoost · statsmodels · pmdarima · Matplotlib · Altair · Streamlit
<<<<<<< HEAD

## License

MIT — see [LICENSE](LICENSE). Built by [ccmlmn](https://github.com/ccmlmn).
=======
>>>>>>> f053300933a763786f4450cb0fdae850614ee4a8
