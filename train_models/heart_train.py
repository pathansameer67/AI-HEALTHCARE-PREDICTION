import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# ======================
# LOAD DATA
# ======================

df = pd.read_csv("dataset/heart.csv")

print("Original Shape:", df.shape)

# ======================
# DROP ID
# ======================

df.drop("id", axis=1, inplace=True)

# ======================
# HANDLE MISSING VALUES
# ======================

for col in df.columns:

    if df[col].dtype == "object":

        df[col] = df[col].fillna(
            df[col].mode()[0]
        )

    else:

        df[col] = df[col].fillna(
            df[col].median()
        )

# ======================
# SAVE ENCODERS
# ======================

encoders = {}

for col in df.columns:

    if df[col].dtype == "object":

        encoder = LabelEncoder()

        df[col] = encoder.fit_transform(
            df[col].astype(str)
        )

        encoders[col] = encoder

# ======================
# TARGET
# ======================

df["num"] = np.where(
    df["num"] > 0,
    1,
    0
)

# ======================
# FEATURES
# ======================

X = df.drop("num", axis=1)
y = df["num"]

# ======================
# SPLIT
# ======================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ======================
# MODEL
# ======================

model = RandomForestClassifier(
    n_estimators=500,
    max_depth=10,
    random_state=42
)

# ======================
# TRAIN
# ======================

model.fit(X_train, y_train)

# ======================
# PREDICT
# ======================

pred = model.predict(X_test)

# ======================
# METRICS
# ======================

accuracy = accuracy_score(y_test, pred)
precision = precision_score(y_test, pred)
recall = recall_score(y_test, pred)
f1 = f1_score(y_test, pred)

print("\n==============================")
print(" HEART DISEASE MODEL RESULTS")
print("==============================")

print("Accuracy :", round(accuracy * 100, 2), "%")
print("Precision:", round(precision * 100, 2), "%")
print("Recall   :", round(recall * 100, 2), "%")
print("F1 Score :", round(f1 * 100, 2), "%")

# ======================
# SAVE MODEL
# ======================

joblib.dump(
    model,
    "models/heart_model.pkl"
)

joblib.dump(
    encoders,
    "models/heart_encoders.pkl"
)

print("\nHeart Model Saved Successfully")
print("Encoders Saved Successfully")