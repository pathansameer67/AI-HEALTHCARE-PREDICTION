import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# =========================
# LOAD DATASET
# =========================

df = pd.read_csv("dataset/diabetes.csv")

# =========================
# DATA CLEANING
# Replace invalid 0 values
# =========================

zero_columns = [
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI"
]

for col in zero_columns:
    df[col] = df[col].replace(
        0,
        df[col].median()
    )

# =========================
# FEATURES & TARGET
# =========================

X = df.drop("Outcome", axis=1)
y = df["Outcome"]

# =========================
# TRAIN TEST SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# =========================
# FEATURE SCALING
# =========================

scaler = StandardScaler()

X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# =========================
# MODEL
# =========================

model = RandomForestClassifier(
    n_estimators=500,
    max_depth=10,
    min_samples_split=5,
    random_state=42
)

# =========================
# TRAIN
# =========================

model.fit(X_train, y_train)

# =========================
# PREDICT
# =========================

predictions = model.predict(X_test)

# =========================
# METRICS
# =========================

accuracy = accuracy_score(
    y_test,
    predictions
)

precision = precision_score(
    y_test,
    predictions
)

recall = recall_score(
    y_test,
    predictions
)

f1 = f1_score(
    y_test,
    predictions
)

print("\n==============================")
print(" DIABETES MODEL RESULTS")
print("==============================")

print(
    "Accuracy :",
    round(accuracy * 100, 2),
    "%"
)

print(
    "Precision:",
    round(precision * 100, 2),
    "%"
)

print(
    "Recall   :",
    round(recall * 100, 2),
    "%"
)

print(
    "F1 Score :",
    round(f1 * 100, 2),
    "%"
)

# =========================
# SAVE MODEL
# =========================

joblib.dump(
    model,
    "models/diabetes_model.pkl"
)

joblib.dump(
    scaler,
    "models/diabetes_scaler.pkl"
)

print("\nModel Saved Successfully")