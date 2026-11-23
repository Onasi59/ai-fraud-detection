import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/nibss_fraud_dataset.csv", low_memory=False)

legitimate = df[df["is_fraud"] == 0]["amount"]
fraud = df[df["is_fraud"] == 1]["amount"]

plt.boxplot(
    [legitimate, fraud],
    tick_labels=["Legitimate", "Fraud"]
)

plt.yscale("log")

plt.title("Transaction Amount: Legitimate vs Fraud")
plt.ylabel("Transaction Amount (₦) - Log Scale")

plt.tight_layout()
plt.show()