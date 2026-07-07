import joblib

encoders = joblib.load(
    "models/kidney_feature_encoders.pkl"
)

print(encoders.keys())