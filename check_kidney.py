import pandas as pd

df = pd.read_csv("dataset/kidney.csv")

print(df.head())
print("\n")
print(df.isnull().sum())