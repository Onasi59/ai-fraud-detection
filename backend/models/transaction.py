from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(String, index=True)
    amount = Column(Float, nullable=False)
    channel = Column(String, nullable=False)
    merchant_category = Column(String, nullable=False)
    bank = Column(String, nullable=False)
    location = Column(String, nullable=False)
    age_group = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)

    fraud_probability = Column(Float, nullable=True)
    prediction = Column(String, nullable=True)
    risk_level = Column(String, nullable=True)