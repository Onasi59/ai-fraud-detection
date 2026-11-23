from services.feature_engineering import get_velocity_score


tx_count_24h = 2
amount_sum_24h = 300000
amount_mean_total = 116666.67

result = get_velocity_score(
    tx_count_24h=tx_count_24h,
    amount_sum_24h=amount_sum_24h,
    amount_mean_total=amount_mean_total
)

print(f"Velocity score: {result:.4f}")