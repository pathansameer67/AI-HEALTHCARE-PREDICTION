import joblib

encoders = joblib.load(
    "models/heart_encoders.pkl"
)

print(encoders.keys())