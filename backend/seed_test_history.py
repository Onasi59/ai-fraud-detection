from datetime import datetime

from database import SessionLocal
from models.transaction import Transaction


db = SessionLocal()

transactions = [
    Transaction(
        customer_id="CUST002",
        amount=100000,
        channel="Mobile",
        merchant_category="Retail",
        bank="GTBank",
        location="Lagos",
        age_group="26-35",
        timestamp=datetime.fromisoformat("2026-09-15T10:00:00")
    ),
    Transaction(
        customer_id="CUST002",
        amount=200000,
        channel="POS",
        merchant_category="Grocery",
        bank="GTBank",
        location="Lagos",
        age_group="26-35",
        timestamp=datetime.fromisoformat("2026-09-14T16:00:00")
    ),
    Transaction(
        customer_id="CUST002",
        amount=50000,
        channel="Web",
        merchant_category="Entertainment",
        bank="GTBank",
        location="Abuja",
        age_group="26-35",
        timestamp=datetime.fromisoformat("2026-09-12T12:00:00")
    )
]

db.add_all(transactions)
db.commit()

print("Test transaction history inserted successfully.")

db.close()