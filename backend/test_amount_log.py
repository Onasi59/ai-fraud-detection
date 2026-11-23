from services.feature_engineering import get_amount_log


amount = 500000

result = get_amount_log(amount)

print(f"Amount: ₦{amount:,.2f}")
print(f"Amount log: {result:.6f}")