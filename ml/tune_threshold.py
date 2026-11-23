import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, f1_score


print("Loading dataset...")

df = pd.read_csv("data/nibss_fraud_dataset.csv", low_memory=False)

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")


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


split_index = int(len(df) * 0.8)

train_df = df.iloc[:split_index]
test_df = df.iloc[split_index:]

X_train = train_df[features]
y_train = train_df["is_fraud"]

X_test = test_df[features]
y_test = test_df["is_fraud"]


categorical_features = [
    "channel",
    "merchant_category",
    "bank",
    "location",
    "age_group",
]


preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)


model = RandomForestClassifier(
    n_estimators=100,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)


pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


print("Training Random Forest...")

pipeline.fit(X_train, y_train)

print("Model training complete.")


print("\nGenerating fraud probabilities...")

y_prob = pipeline.predict_proba(X_test)[:, 1]


thresholds = [
    0.05,
    0.06,
    0.07,
    0.08,
    0.09,
    0.10,
    0.11,
    0.12,
    0.13,
    0.14,
    0.15
]


print("\n===== THRESHOLD ANALYSIS =====")

for threshold in thresholds:

    y_pred = (y_prob >= threshold).astype(int)

    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    print(
        f"Threshold: {threshold:.2f} | "
        f"Precision: {precision:.2f} | "
        f"Recall: {recall:.2f} | "
        f"F1: {f1:.2f}"
    )