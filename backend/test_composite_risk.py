from services.feature_engineering import get_composite_risk


merchant_risk_score = 0.2150
amount_vs_mean_ratio = 0.189369
velocity_score = 0.189369
tx_count_24h = 1

result = get_composite_risk(
    merchant_risk_score,
    amount_vs_mean_ratio,
    velocity_score,
    tx_count_24h
)

print(f"Composite risk: {result:.6f}")