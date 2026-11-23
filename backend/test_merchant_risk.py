from services.feature_engineering import get_merchant_risk_score


merchant_category = "Electronics"

result = get_merchant_risk_score(merchant_category)

print(f"Merchant category: {merchant_category}")
print(f"Merchant risk score: {result:.4f}")