import io
import os

import joblib
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, ValidationError
from datetime import datetime
from database import SessionLocal
from models.transaction import Transaction
from services.feature_engineering import build_features

router = APIRouter()

model = joblib.load("fraud_model.pkl")

REQUIRED_COLUMNS = [
    "customer_id",
    "amount",
    "channel",
    "merchant_category",
    "bank",
    "location",
    "age_group",
    "timestamp",
]
MAX_BATCH_ROWS = 500


class TransactionInput(BaseModel):
    customer_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    channel: str = Field(min_length=1)
    merchant_category: str = Field(min_length=1)
    bank: str = Field(min_length=1)
    location: str = Field(min_length=1)
    age_group: str = Field(min_length=1)
    timestamp: str = Field(min_length=1)


def analyze_transaction(db, transaction: TransactionInput):
    current_timestamp = datetime.fromisoformat(transaction.timestamp)

    features = build_features(
        db=db,
        customer_id=transaction.customer_id,
        amount=transaction.amount,
        channel=transaction.channel,
        merchant_category=transaction.merchant_category,
        bank=transaction.bank,
        location=transaction.location,
        age_group=transaction.age_group,
        current_timestamp=current_timestamp,
    )

    features_df = pd.DataFrame([features])
    probability = float(model.predict_proba(features_df)[0][1])
    prediction = "FRAUD" if probability >= 0.12 else "LEGITIMATE"

    if probability >= 0.7:
        risk_level = "HIGH"
    elif probability >= 0.12:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    new_transaction = Transaction(
        customer_id=transaction.customer_id,
        amount=transaction.amount,
        channel=transaction.channel,
        merchant_category=transaction.merchant_category,
        bank=transaction.bank,
        location=transaction.location,
        age_group=transaction.age_group,
        timestamp=current_timestamp,
        fraud_probability=probability,
        prediction=prediction,
        risk_level=risk_level,
    )

    db.add(new_transaction)
    db.flush()

    return {
        "transaction_id": new_transaction.id,
        "fraud_probability": round(probability, 4),
        "prediction": prediction,
        "risk_level": risk_level,
    }


@router.post("/predict")
def predict(transaction: TransactionInput):
    db = SessionLocal()

    try:
        result = analyze_transaction(db, transaction)
        db.commit()

        return {
            "message": "Transaction analyzed successfully",
            **result,
        }
    except ValueError as error:
        db.rollback()
        raise HTTPException(status_code=422, detail="Invalid transaction time") from error
    finally:
        db.close()


def normalize_batch_row(row):
    normalized = {}

    for column in REQUIRED_COLUMNS:
        value = row[column]

        if pd.isna(value) or (isinstance(value, str) and not value.strip()):
            raise ValueError(f"Missing required value: {column}")

        normalized[column] = value

    normalized["customer_id"] = str(normalized["customer_id"]).strip()
    normalized["channel"] = str(normalized["channel"]).strip()
    normalized["merchant_category"] = str(normalized["merchant_category"]).strip()
    normalized["bank"] = str(normalized["bank"]).strip()
    normalized["location"] = str(normalized["location"]).strip()
    normalized["age_group"] = str(normalized["age_group"]).strip()
    normalized["amount"] = float(normalized["amount"])

    timestamp = pd.to_datetime(normalized["timestamp"], errors="raise")
    normalized["timestamp"] = timestamp.to_pydatetime().isoformat()

    return TransactionInput(**normalized)


@router.post("/batch-predict")
async def batch_predict(file: UploadFile = File(...)):
    filename = file.filename or ""
    extension = os.path.splitext(filename.lower())[1]

    if extension not in {".csv", ".xlsx"}:
        raise HTTPException(
            status_code=400,
            detail="Upload a CSV or Excel (.xlsx) file.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    try:
        file_buffer = io.BytesIO(content)
        dataframe = (
            pd.read_csv(file_buffer)
            if extension == ".csv"
            else pd.read_excel(file_buffer)
        )
    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file could not be read.",
        ) from error

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in dataframe.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {', '.join(missing_columns)}",
        )

    if dataframe.empty:
        raise HTTPException(status_code=400, detail="The uploaded file has no rows.")

    if len(dataframe) > MAX_BATCH_ROWS:
        raise HTTPException(
            status_code=400,
            detail=f"Upload no more than {MAX_BATCH_ROWS} rows at a time.",
        )

    db = SessionLocal()

    try:
        results = []

        for index, row in dataframe.iterrows():
            try:
                transaction = normalize_batch_row(row)
                results.append(analyze_transaction(db, transaction))
            except (ValueError, ValidationError) as error:
                raise HTTPException(
                    status_code=400,
                    detail=f"Row {index + 2}: {error}",
                ) from error

        db.commit()

        results_dataframe = dataframe.copy()
        results_dataframe["transaction_id"] = [
            result["transaction_id"] for result in results
        ]
        results_dataframe["fraud_probability"] = [
            result["fraud_probability"] for result in results
        ]
        results_dataframe["prediction"] = [
            result["prediction"] for result in results
        ]
        results_dataframe["risk_level"] = [
            result["risk_level"] for result in results
        ]

        output = io.StringIO()
        results_dataframe.to_csv(output, index=False)

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=fraud-analysis-results.csv"
            },
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the uploaded file.",
        ) from error
    finally:
        db.close()
