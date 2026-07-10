# Netflix Weekly Viewing Forecasting Project

## Overview

You are acting as a senior Data Scientist.

This project is part of a university Forecasting and Predictive Analytics course.

Your objective is NOT simply to build a machine learning model.

Instead, perform an end-to-end forecasting project that solves a real business problem and produces business insights suitable for executive management.

The implementation should be professional, reproducible, and well-documented.

---

# Business Background

Netflix invests billions of dollars annually in producing and licensing movies and TV shows.

Viewer demand changes continuously over time.

Management needs an accurate forecasting framework to predict future viewing demand so they can:

- allocate production budgets
- optimize marketing campaigns
- improve content acquisition decisions
- reduce financial risk
- support strategic planning

---

# Business Problem

Netflix currently relies heavily on historical viewing performance.

However, management cannot accurately anticipate future viewing demand.

Without accurate forecasting:

- content investments may be inefficient
- marketing resources may be misallocated
- licensing decisions become reactive
- future planning becomes uncertain

---

# Project Objective

Develop a predictive analytics framework capable of forecasting future Netflix weekly viewing demand.

The framework must:

- analyze historical viewing trends
- compare multiple forecasting models
- evaluate forecasting accuracy
- forecast future viewing demand
- generate business insights
- provide actionable recommendations

---

# Dataset

The dataset has already been provided.

Before any analysis:

1. Inspect the dataset.
2. Identify every variable.
3. Explain each variable.
4. Determine the target variable.
5. Determine whether preprocessing is required.

---

# Required Tasks

## Part 1 — Data Understanding

Perform:

- dataset overview
- number of rows
- number of columns
- variable descriptions
- missing value analysis
- duplicate analysis
- datatype inspection
- descriptive statistics

Output suitable tables.

---

## Part 2 — Data Cleaning

Perform:

- missing value handling
- duplicate removal
- datatype conversion
- date parsing
- invalid value detection
- outlier detection

Explain every transformation.

---

## Part 3 — Exploratory Data Analysis

Produce meaningful business analysis.

Include:

### Dataset Overview

- observations
- variables
- time span

### Trend Analysis

Historical viewing trend.

### Distribution Analysis

Distribution of weekly viewing hours.

### Top Performing Content

Highest viewed titles.

### Category Analysis

Movies vs TV Shows.

### Language Analysis

English vs Non-English.

### Seasonal Pattern

Monthly or weekly trends.

### Correlation Analysis

Where appropriate.

For every visualization:

- explain what is observed
- explain business implication

Do NOT simply generate charts.

Interpret them.

---

## Part 4 — Feature Engineering

Create features if required.

Possible examples:

- lag_1
- lag_2
- lag_4
- rolling_mean
- rolling_std
- month
- quarter
- week_number
- moving average

Only generate features that improve forecasting.

Explain why each feature is created.

---

## Part 5 — Forecasting Models

Build multiple forecasting models.

Suggested models:

1. Linear Regression

2. Random Forest Regressor

3. XGBoost Regressor

4. Prophet OR ARIMA

Use time-aware train-test splitting.

Never randomly shuffle the data.

---

## Part 6 — Model Evaluation

Evaluate every model using:

- RMSE
- MAE
- MAPE

Create a comparison table.

Select the best model.

Explain why.

---

## Part 7 — Forecast

Using the best model:

Forecast the next 4–8 weeks.

Produce:

- prediction table
- forecast visualization
- confidence interval (if supported)

Interpret the forecast.

---

## Part 8 — Business Insights

Produce executive-level insights.

Examples:

- Is demand increasing?
- Is engagement slowing?
- Are there seasonal peaks?
- Which categories perform best?
- What are potential risks?

Every insight must be supported by data.

---

## Part 9 — Management Recommendations

Generate recommendations suitable for Netflix executives.

Examples:

- content investment
- release timing
- marketing allocation
- licensing strategy
- resource planning

Recommendations must directly relate to the forecast.

---

# Coding Standards

Use:

- pandas
- numpy
- matplotlib
- plotly (optional)
- scikit-learn
- xgboost
- prophet (if available)
- statsmodels

Follow PEP8.

Write modular code.

Use functions where appropriate.

Comment important steps.

---

# Deliverables

Generate:

1. Cleaned dataset

2. Python notebook

3. Forecast plots

4. Evaluation tables

5. CSV of forecasted values

6. Markdown explanation for every section

7. Business insights

8. Management recommendations

---

# Important

Do NOT fabricate insights.

Only conclude based on the data.

Always explain why a particular preprocessing step, feature engineering step, or forecasting model is chosen.

Think like a data scientist preparing a report for executive management.
