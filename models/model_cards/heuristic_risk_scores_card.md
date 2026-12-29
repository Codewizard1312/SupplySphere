# Heuristic Score Card: Supplier Risk & Inventory Stockout Risk

## Supplier Risk Index (0–100)
Explicitly **heuristic**, NOT an externally validated supervised default model.
Configurable weights in `config/settings.yaml`:
- Delivery reliability: `28%`
- Product quality (defect rate): `20%`
- Lead-time variability (CV): `16%`
- Supplier concentration & single-source flag: `12%`
- Cost variability (CV): `12%`
- Disruption exposure: `12%`

Risk Tiers: `Low` (<25), `Moderate` (25–49.9), `High` (50–74.9), `Critical` (>=75).

## Inventory Stockout Probability
Parametric normal CDF estimate `P(D_LT > OnHand)` combining demand variance and lead-time variance. Assumes approximately stationary demand within the planning window. Replenishment recommendations are advisory only.
