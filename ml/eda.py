import pandas as pd

df = pd.read_csv("data/nibss_fraud_dataset.csv", low_memory=False)

fraud_df = df[df["is_fraud"] == 1]

print("===== FRAUD OVERVIEW =====")
print(f"Total transactions: {len(df):,}")
print(f"Fraudulent transactions: {len(fraud_df):,}")
print(f"Fraud rate: {df['is_fraud'].mean() * 100:.2f}%")

print("\n===== FRAUD BY CHANNEL =====")
print(fraud_df["channel"].value_counts())

print("\n===== FRAUD BY BANK =====")
print(fraud_df["bank"].value_counts())

print("\n===== FRAUD BY MERCHANT CATEGORY =====")
print(fraud_df["merchant_category"].value_counts())

print("\n===== FRAUD BY LOCATION =====")
print(fraud_df["location"].value_counts().head(15))

print("\n===== FRAUD BY HOUR =====")
print(fraud_df["hour"].value_counts().sort_index())

print("\n===== FRAUD TECHNIQUES =====")
print(fraud_df["fraud_technique"].value_counts())

print("\n===== TRANSACTION AMOUNT =====")
print(f"Average fraud amount: ₦{fraud_df['amount'].mean():,.2f}")
print(f"Highest fraud amount: ₦{fraud_df['amount'].max():,.2f}")
print(f"Lowest fraud amount: ₦{fraud_df['amount'].min():,.2f}")