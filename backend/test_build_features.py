from datetime import datetime

from database import SessionLocal
from services.feature_engineering import build_features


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

for name, value in features.items():
    print(f"{name}: {value}")

print(f"\nTotal features: {len(features)}")

db.close()