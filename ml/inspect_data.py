import pandas as pd

df = pd.read_csv("data/nibss_fraud_dataset.csv")

print("Dataset shape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())

print("\nFraud distribution:")
print(df["is_fraud"].value_counts())