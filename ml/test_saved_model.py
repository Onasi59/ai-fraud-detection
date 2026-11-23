import joblib
import pandas as pd


print("Loading saved model...")

model = joblib.load("fraud_model.pkl")

print("Model loaded successfully.")


transaction = pd.DataFrame([{
    "amount": 500000,
    "channel": "Mobile",
    "merchant_category": "Electronics",
    "bank": "GTBank",
    "location": "Lagos",
    "age_group": "25-34",
    "hour": 2,
    "day_of_week": 2,
    "month": 8,
    "is_weekend": 0,
    "is_peak_hour": 0,
    "tx_count_24h": 8,
    "amount_sum_24h": 1500000,
    "amount_mean_7d": 120000,
    "amount_std_7d": 50000,
    "channel_diversity": 3,
    "location_diversity": 2,
    "amount_vs_mean_ratio": 4.17,
    "online_channel_ratio": 0.8,
    "hour_sin": 0.5,
    "hour_cos": 0.86,
    "day_sin": 0.97,
    "day_cos": -0.22,
    "month_sin": -0.87,
    "month_cos": -0.5,
    "amount_log": 13.12,
    "amount_rounded": 1,
    "velocity_score": 100,
    "merchant_risk_score": 0.7,
    "composite_risk": 0.8
}])


fraud_probability = model.predict_proba(transaction)[0][1]

threshold = 0.12

prediction = int(fraud_probability >= threshold)


print("\n===== FRAUD PREDICTION =====")
print(f"Fraud probability: {fraud_probability:.4f}")
print(f"Threshold: {threshold}")
print(f"Prediction: {'FRAUD' if prediction == 1 else 'LEGITIMATE'}")