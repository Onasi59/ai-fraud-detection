import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    average_precision_score
)


THRESHOLD = 0.12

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


print("Training final Random Forest...")

pipeline.fit(X_train, y_train)

joblib.dump(pipeline, "fraud_model.pkl")

print("Model saved as fraud_model.pkl")

print("Model training complete.")

print("\nEvaluating model...")

y_prob = pipeline.predict_proba(X_test)[:, 1]

# Apply our selected threshold
y_pred = (y_prob >= THRESHOLD).astype(int)


print(f"\n===== FINAL THRESHOLD: {THRESHOLD} =====")

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(y_test, y_pred))

print("===== CONFUSION MATRIX =====")
print(confusion_matrix(y_test, y_pred))

print("\n===== ROC-AUC =====")
print(roc_auc_score(y_test, y_prob))

print("\n===== PR-AUC =====")
print(average_precision_score(y_test, y_prob))