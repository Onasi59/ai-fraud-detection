from services.time_features import get_time_features
from datetime import timedelta

from sqlalchemy.orm import Session

from models.transaction import Transaction


def get_transaction_count_24h(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(hours=24)

    count = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .count()
    )

    return count


def get_amount_sum_24h(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(hours=24)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    total = sum(transaction.amount for transaction in transactions)

    return total


def get_amount_mean_7d(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(days=7)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    if not transactions:
        return 0.0

    total = sum(transaction.amount for transaction in transactions)

    return total / len(transactions)


def get_amount_std_7d(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(days=7)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    amounts = [transaction.amount for transaction in transactions]

    if len(amounts) < 2:
        return 0.0

    import statistics

    return statistics.stdev(amounts)

def get_channel_diversity(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(days=7)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    channels = {transaction.channel for transaction in transactions}

    return len(channels)


def get_location_diversity(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(days=7)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    locations = {transaction.location for transaction in transactions}

    return len(locations)
def get_amount_vs_mean_ratio(
    db: Session,
    customer_id: str,
    current_amount: float,
    current_timestamp
):
    mean_amount = get_amount_mean_7d(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    if mean_amount == 0:
        return 0.0

    return current_amount / mean_amount

def get_online_channel_ratio(
    db: Session,
    customer_id: str,
    current_timestamp
):
    start_time = current_timestamp - timedelta(days=7)

    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp >= start_time,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    if not transactions:
        return 0.0

    online_channels = {"Mobile", "Web", "IB", "ECOM"}

    online_count = sum(
        1 for transaction in transactions
        if transaction.channel in online_channels
    )

    return online_count / len(transactions)

def get_tx_count_total(
    db: Session,
    customer_id: str,
    current_timestamp
):
    count = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp < current_timestamp
        )
        .count()
    )

    return count


def get_amount_mean_total(
    db: Session,
    customer_id: str,
    current_timestamp
):
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    if not transactions:
        return 0.0

    total = sum(transaction.amount for transaction in transactions)

    return total / len(transactions)


def get_amount_std_total(
    db: Session,
    customer_id: str,
    current_timestamp
):
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.customer_id == customer_id,
            Transaction.timestamp < current_timestamp
        )
        .all()
    )

    amounts = [transaction.amount for transaction in transactions]

    if len(amounts) < 2:
        return 0.0

    import statistics

    return statistics.stdev(amounts)

import math


def get_amount_log(amount: float):
    return math.log1p(amount)


def get_amount_rounded(amount: float):
    return int(amount % 1000 == 0)

def get_velocity_score(
    tx_count_24h: float,
    amount_sum_24h: float,
    amount_mean_total: float
):
    return (
        tx_count_24h * amount_sum_24h
    ) / (amount_mean_total + 1)

MERCHANT_RISK_SCORES = {
    "ATM_Withdrawal": 0.1323,
    "Airtime": 0.4904,
    "Bill_Payment": 0.8296,
    "Education": 0.2313,
    "Electronics": 0.3696,
    "Entertainment": 0.8774,
    "Fashion": 0.5424,
    "Fuel": 0.2027,
    "Grocery": 0.2150,
    "Medical": 0.1213,
    "Restaurant": 0.6085,
    "Retail": 0.1809,
    "Transfer": 0.2945,
    "Transport": 0.4402,
}

def get_merchant_risk_score(merchant_category):
    return MERCHANT_RISK_SCORES.get(merchant_category, 0.0)

def get_composite_risk(
    merchant_risk_score,
    amount_vs_mean_ratio,
    velocity_score,
    tx_count_24h
):
    high_frequency_indicator = int(tx_count_24h > 5)

    return (
        (0.3 * merchant_risk_score)
        + (0.03 * amount_vs_mean_ratio)
        + (0.002 * velocity_score)
        + (0.2 * high_frequency_indicator)
    )


def build_features(
    db,
    customer_id,
    amount,
    channel,
    merchant_category,
    bank,
    location,
    age_group,
    current_timestamp
):
    hour = current_timestamp.hour
    day_of_week = current_timestamp.weekday()
    month = current_timestamp.month

    is_weekend = int(day_of_week >= 5)
    is_peak_hour = int(8 <= hour <= 17)
    time_features = get_time_features(
        hour=hour,
        day_of_week=day_of_week,
        month=month
    )

    tx_count_24h = get_transaction_count_24h(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    amount_sum_24h = get_amount_sum_24h(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    amount_mean_7d = get_amount_mean_7d(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    amount_std_7d = get_amount_std_7d(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    channel_diversity = get_channel_diversity(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    location_diversity = get_location_diversity(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )
    amount_vs_mean_ratio = get_amount_vs_mean_ratio(
        db=db,
        customer_id=customer_id,
        current_amount=amount,
        current_timestamp=current_timestamp
    )

    online_channel_ratio = get_online_channel_ratio(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    amount_log = get_amount_log(amount)

    amount_rounded = get_amount_rounded(amount)

    amount_mean_total = get_amount_mean_total(
        db=db,
        customer_id=customer_id,
        current_timestamp=current_timestamp
    )

    velocity_score = get_velocity_score(
        tx_count_24h=tx_count_24h,
        amount_sum_24h=amount_sum_24h,
        amount_mean_total=amount_mean_total
    )

    merchant_risk_score = get_merchant_risk_score(
        merchant_category
    )
    composite_risk = get_composite_risk(
        merchant_risk_score=merchant_risk_score,
        amount_vs_mean_ratio=amount_vs_mean_ratio,
        velocity_score=velocity_score,
        tx_count_24h=tx_count_24h
    )
    return {
        "amount": amount,
        "channel": channel,
        "merchant_category": merchant_category,
        "bank": bank,
        "location": location,
        "age_group": age_group,
        "hour": hour,
        "day_of_week": day_of_week,
        "month": month,
        "is_weekend": is_weekend,
        "is_peak_hour": is_peak_hour,
        "tx_count_24h": tx_count_24h,
        "amount_sum_24h": amount_sum_24h,
        "amount_mean_7d": amount_mean_7d,
        "amount_std_7d": amount_std_7d,
        "channel_diversity": channel_diversity,
        "location_diversity": location_diversity,
        "amount_vs_mean_ratio": amount_vs_mean_ratio,
        "online_channel_ratio": online_channel_ratio,
        "hour_sin": time_features["hour_sin"],
        "hour_cos": time_features["hour_cos"],
        "day_sin": time_features["day_sin"],
        "day_cos": time_features["day_cos"],
        "month_sin": time_features["month_sin"],
        "month_cos": time_features["month_cos"],
        "amount_log": amount_log,
        "amount_rounded": amount_rounded,
        "velocity_score": velocity_score,
        "merchant_risk_score": merchant_risk_score,
        "composite_risk": composite_risk
    }