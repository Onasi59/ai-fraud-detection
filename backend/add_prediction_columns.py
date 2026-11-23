from sqlalchemy import text
from database import engine


with engine.connect() as connection:
    connection.execute(
        text("""
            ALTER TABLE transactions
            ADD COLUMN IF NOT EXISTS fraud_probability FLOAT,
            ADD COLUMN IF NOT EXISTS prediction VARCHAR,
            ADD COLUMN IF NOT EXISTS risk_level VARCHAR
        """)
    )

    connection.commit()

print("Prediction columns added successfully.")