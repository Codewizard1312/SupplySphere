# Model Card: Lead-Time Estimation & Operational Cost Forecasting

## Lead-Time Estimation
- **Task:** Regression predicting actual supplier lead time (days) for purchase orders
- **Models Compared:** Ridge Regression, Random Forest Regressor, XGBoost Regressor
- **Data:** Synthetic completed POs (`SYN_OPS`, `seed = 42`)
- **Metric:** MAE (days), RMSE (days), R²

## Operational Cost Forecasting
- **Task:** 3-month ahead monthly warehouse + freight operating cost forecast
- **Model:** Holt Linear Exponential Smoothing (`statsmodels`)
- **Data:** Synthetic monthly warehouse + freight expenses (`SYN_OPS`)
- **Disclaimer:** Forecasts reflect simulated stationary cost dynamics, not audited corporate accounting figures.
