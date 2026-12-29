# Model Card: Pre-Delivery Shipment Delay Prediction

## Overview
- **Task:** Binary classification of late delivery risk at order placement time
- **Target:** `is_late_delivery` (`actual_shipping_days > scheduled_shipping_days`)
- **Split:** Strict chronological holdout (oldest 80% train -> newest 20% test)
- **Models Compared:** Logistic Regression, Random Forest, XGBoost (Champion selected by ROC-AUC)

## Zero Target Leakage Controls
Runtime assertion excludes all post-order fields:
`actual_delivery_date`, `actual_shipping_days`, `delay_days`, `delivery_status`, `late_delivery_risk_source`, `review_score`, `ship_date`, `is_late_delivery`, `is_on_time`.

## Key Finding: Cross-Source Temporal Shift
Training spans DataCo (2015–2017, ~57% late rate) plus early Olist, whereas the newest 20% chronological holdout skews heavily toward Olist 2018 (~8%–10% late rate). High precision with conservative recall under default 0.50 threshold is an authentic artifact of this regime shift — **not** hidden behind artificial random shuffling! In production, train separate source-specific calibrated models with threshold tuning.
