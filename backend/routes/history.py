from fastapi import APIRouter

from database import SessionLocal
from models.transaction import Transaction

router = APIRouter()


@router.get("/transactions")
def get_transactions():
    db = SessionLocal()

    try:
        transactions = (
            db.query(Transaction)
            .order_by(Transaction.id.desc())
            .limit(20)
            .all()
        )

        return [
            {
                "id": transaction.id,
                "customer_id": transaction.customer_id,
                "amount": transaction.amount,
                "channel": transaction.channel,
                "merchant_category": transaction.merchant_category,
                "bank": transaction.bank,
                "location": transaction.location,
                "age_group": transaction.age_group,
                "timestamp": transaction.timestamp,
                "fraud_probability": transaction.fraud_probability,
                "prediction": transaction.prediction,
                "risk_level": transaction.risk_level,
            }
            for transaction in transactions
        ]

    finally:
        db.close()