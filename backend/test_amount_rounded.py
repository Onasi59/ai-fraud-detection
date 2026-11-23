from services.feature_engineering import get_amount_rounded


amount = 500000

result = get_amount_rounded(amount)

print(f"Amount: ₦{amount:,.2f}")
print(f"Amount rounded flag: {result}")