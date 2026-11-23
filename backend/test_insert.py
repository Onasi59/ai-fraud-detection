from datetime import datetime

from database import SessionLocal
from models.transaction import Transaction


db = SessionLocal()

transaction = Transaction(
    customer_id="CUST001",
    amount=500000,
    channel="Mobile",
    merchant_category="Electronics",
    bank="GTBank",
    location="Lagos",
    age_group="26-35",
    timestamp=datetime.fromisoformat("2026-09-15T14:30:00")
)

db.add(transaction)
db.commit()
db.refresh(transaction)

print(f"Transaction saved with ID: {transaction.id}")

db.close()