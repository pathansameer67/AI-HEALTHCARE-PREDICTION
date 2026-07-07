import pandas as pd

print("DIABETES DATASET")
df = pd.read_csv("dataset/diabetes.csv")
print(df.columns.tolist())

print("\nHEART DATASET")
df = pd.read_csv("dataset/heart.csv")
print(df.columns.tolist())

print("\nKIDNEY DATASET")
df = pd.read_csv("dataset/kidney.csv")
print(df.columns.tolist())