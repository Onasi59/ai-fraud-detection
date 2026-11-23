import pandas as pd

df = pd.read_csv("data/nibss_fraud_dataset.csv", low_memory=False)

df["timestamp"] = pd.to_datetime(df["timestamp"])

features = [
    "amount",
    "channel",
    "merchant_category",
    "bank",
    "location",
    "age_group",
    "hour",
    "day_of_week",
    "month",
    "is_weekend",
    "is_peak_hour",
    "tx_count_24h",
    "amount_sum_24h",
    "amount_mean_7d",
    "amount_std_7d",
    "channel_diversity",
    "location_diversity",
    "amount_vs_mean_ratio",
    "online_channel_ratio",
    "hour_sin",
    "hour_cos",
    "day_sin",
    "day_cos",
    "month_sin",
    "month_cos",
    "amount_log",
    "amount_rounded",
    "velocity_score",
    "merchant_risk_score",
    "composite_risk",
]

df = df.sort_values("timestamp")

split_index = int(len(df) * 0.8)

train_df = df.iloc[:split_index]
test_df = df.iloc[split_index:]

X_train = train_df[features]
y_train = train_df["is_fraud"]

X_test = test_df[features]
y_test = test_df["is_fraud"]

print("Training data:", X_train.shape)
print("Testing data:", X_test.shape)

print("\nTraining fraud distribution:")
print(y_train.value_counts())

print("\nTesting fraud distribution:")
print(y_test.value_counts())

print("\nTraining period:")
print(train_df["timestamp"].min(), "to", train_df["timestamp"].max())

print("\nTesting period:")
print(test_df["timestamp"].min(), "to", test_df["timestamp"].max())