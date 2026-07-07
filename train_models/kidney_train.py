import pandas as pd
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

# ==========================
# LOAD DATA
# ==========================

df = pd.read_csv("dataset/kidney.csv")

print("Original Shape:", df.shape)

# ==========================
# DROP ID COLUMN
# ==========================

df.drop("id", axis=1, inplace=True)

# ==========================
# HANDLE MISSING VALUES
# ==========================

for col in df.columns:

    if df[col].dtype == "object":

        df[col] = df[col].fillna(
            df[col].mode()[0]
        )

    else:

        df[col] = df[col].fillna(
            df[col].median()
        )

# ==========================
# ENCODE FEATURES
# ==========================

feature_encoders = {}

for col in df.columns:

    if col != "classification":

        if df[col].dtype == "object":

            encoder = LabelEncoder()

            df[col] = encoder.fit_transform(
                df[col].astype(str)
            )

            feature_encoders[col] = encoder

# ==========================
# ENCODE TARGET
# ==========================

target_encoder = LabelEncoder()

df["classification"] = target_encoder.fit_transform(
    df["classification"].astype(str)
)

print("Classes Found:", sorted(df["classification"].unique()))

# ==========================
# FEATURES & TARGET
# ==========================

X = df.drop("classification", axis=1)
y = df["classification"]

# ==========================
# TRAIN TEST SPLIT
# ==========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ==========================
# MODEL
# ==========================

model = RandomForestClassifier(
    n_estimators=500,
    max_depth=10,
    random_state=42
)

# ==========================
# TRAIN MODEL
# ==========================

model.fit(X_train, y_train)

# ==========================
# PREDICTIONS
# ==========================

pred = model.predict(X_test)

# ==========================
# EVALUATION
# ==========================

accuracy = accuracy_score(
    y_test,
    pred
)

precision = precision_score(
    y_test,
    pred,
    average="weighted",
    zero_division=0
)

recall = recall_score(
    y_test,
    pred,
    average="weighted",
    zero_division=0
)

f1 = f1_score(
    y_test,
    pred,
    average="weighted",
    zero_division=0
)

print("\n==============================")
print(" KIDNEY DISEASE MODEL RESULTS")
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

# ==========================
# SAVE MODEL
# ==========================

joblib.dump(
    model,
    "models/kidney_model.pkl"
)

joblib.dump(
    feature_encoders,
    "models/kidney_feature_encoders.pkl"
)

joblib.dump(
    target_encoder,
    "models/kidney_target_encoder.pkl"
)

print("\nKidney Model Saved Successfully")