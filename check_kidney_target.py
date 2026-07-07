import joblib

target = joblib.load(
    "models/kidney_target_encoder.pkl"
)

print(target.classes_)