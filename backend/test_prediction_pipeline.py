import joblib
import pandas as pd
from datetime import datetime

from database import SessionLocal
from services.feature_engineering import build_features


model = joblib.load("fraud_model.pkl")

db = SessionLocal()

features = build_features(
    db=db,
    customer_id="CUST002",
    amount=500000,
    channel="Mobile",
    merchant_category="Electronics",
    bank="GTBank",
    location="Lagos",
    age_group="25-34",
    current_timestamp=datetime.fromisoformat("2026-09-15T14:30:00")
)

df = pd.DataFrame([features])

probability = model.predict_proba(df)[0][1]

print(f"Fraud probability: {probability:.4f}")

db.close()