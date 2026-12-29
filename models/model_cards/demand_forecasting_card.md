# Model Card: Demand Forecasting Pipeline

## Overview
- **Task:** Weekly unit demand forecasting (30-, 60-, and 90-day horizons with 95% intervals)
- **Data:** Real historical orders (`DATACO` and `OLIST` modeled **separately**)
- **Validation:** Strict chronological holdout (`validation_weeks = 12`)
- **Models Compared:** Seasonal Naive, Moving Average (4W), Holt-Winters Exponential Smoothing, SARIMA, XGBoost (lag + calendar features)
- **Selection Metric:** Lowest chronological holdout WAPE

## Limitations & Data Characteristics
- **DataCo tail regime:** The final months of the published DataCo dataset drop sharply into single-category low-volume orders; low validation RMSE in that tail reflects a flat low-volume regime rather than universal multi-SKU predictability.
- **Olist history length:** ~2 years of Brazilian e-commerce activity limits multi-year seasonal parameter fitting for SARIMA.
