from datetime import datetime

from database import SessionLocal
from services.feature_engineering import (
    get_transaction_count_24h,
    get_amount_sum_24h,
    get_amount_mean_7d,
    get_amount_std_7d,
    get_channel_diversity,
    get_location_diversity,
    get_amount_vs_mean_ratio,
    get_online_channel_ratio,
    get_tx_count_total,
    get_amount_mean_total,
    get_amount_std_total
)


db = SessionLocal()

timestamp = datetime.fromisoformat("2026-09-15T14:30:00")


count = get_transaction_count_24h(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

amount_sum = get_amount_sum_24h(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

mean_7d = get_amount_mean_7d(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

std_7d = get_amount_std_7d(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

channel_diversity = get_channel_diversity(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

location_diversity = get_location_diversity(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

amount_vs_mean_ratio = get_amount_vs_mean_ratio(
    db=db,
    customer_id="CUST002",
    current_amount=500000,
    current_timestamp=timestamp
)

online_channel_ratio = get_online_channel_ratio(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

tx_count_total = get_tx_count_total(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

amount_mean_total = get_amount_mean_total(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)

amount_std_total = get_amount_std_total(
    db=db,
    customer_id="CUST002",
    current_timestamp=timestamp
)


print(f"Transactions in previous 24 hours: {count}")
print(f"Amount transacted in previous 24 hours: ₦{amount_sum:,.2f}")
print(f"Average transaction amount over previous 7 days: ₦{mean_7d:,.2f}")
print(f"Transaction amount standard deviation over previous 7 days: ₦{std_7d:,.2f}")
print(f"Channel diversity over previous 7 days: {channel_diversity}")
print(f"Location diversity over previous 7 days: {location_diversity}")
print(f"Current amount vs 7-day average: {amount_vs_mean_ratio:.2f}x")
print(f"Online channel ratio over previous 7 days: {online_channel_ratio:.2f}")

print(f"Total transaction count: {tx_count_total}")
print(f"Historical average transaction amount: ₦{amount_mean_total:,.2f}")
print(f"Historical transaction amount standard deviation: ₦{amount_std_total:,.2f}")


db.close()