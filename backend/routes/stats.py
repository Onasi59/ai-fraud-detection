from fastapi import APIRouter
from sqlalchemy import func

from database import SessionLocal
from models.transaction import Transaction

router = APIRouter()


@router.get("/stats")
def get_stats():
    db = SessionLocal()

    try:
        total_transactions = (
            db.query(func.count(Transaction.id))
            .scalar()
        )

        fraud_transactions = (
            db.query(func.count(Transaction.id))
            .filter(Transaction.prediction == "FRAUD")
            .scalar()
        )

        legitimate_transactions = (
            db.query(func.count(Transaction.id))
            .filter(Transaction.prediction == "LEGITIMATE")
            .scalar()
        )

        high_risk = (
            db.query(func.count(Transaction.id))
            .filter(Transaction.risk_level == "HIGH")
            .scalar()
        )

        medium_risk = (
            db.query(func.count(Transaction.id))
            .filter(Transaction.risk_level == "MEDIUM")
            .scalar()
        )

        low_risk = (
            db.query(func.count(Transaction.id))
            .filter(Transaction.risk_level == "LOW")
            .scalar()
        )

        return {
            "total_transactions": total_transactions,
            "fraud_transactions": fraud_transactions,
            "legitimate_transactions": legitimate_transactions,
            "high_risk": high_risk,
            "medium_risk": medium_risk,
            "low_risk": low_risk,
        }

    finally:
        db.close()