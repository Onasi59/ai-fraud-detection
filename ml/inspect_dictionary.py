import pandas as pd

df = pd.read_csv("data/data_dictionary.csv")

print(df.to_string(index=False))