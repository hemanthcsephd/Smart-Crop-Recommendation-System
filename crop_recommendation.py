# ============================================================
#   Smart Crop Recommendation System
#   Algorithm  : Random Forest Classifier
#   Features   : N, P, K, Temperature, Humidity, pH, Rainfall
# ============================================================

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

# ── 1. Load Dataset ─────────────────────────────────────────
print("=" * 55)
print("   Smart Crop Recommendation System")
print("=" * 55)

DATA_FILE = "sample_crop_data.csv"

try:
    df = pd.read_csv(DATA_FILE)
    print(f"\n[OK] Dataset loaded  ({len(df)} rows, {len(df.columns)} columns)")
except FileNotFoundError:
    print(f"\n[ERR] '{DATA_FILE}' not found. Place the CSV in the same folder.")
    raise

# ── 2. Explore the Data ──────────────────────────────────────
print("\n-- Dataset Overview ------------------------------------------")
print(df.head())

print("\n-- Feature Columns -------------------------------------------")
feature_columns = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
print(f"  Input  features : {feature_columns}")
print(f"  Target column   : label")

print("\n-- Crop classes in dataset -----------------------------------")
print(f"  {sorted(df['label'].unique())}")

# ── 3. Prepare Features and Labels ──────────────────────────
X = df[feature_columns]          # Input features  (N, P, K, ...)
y = df["label"]                  # Target labels   (crop names)

# Encode string labels to integers (RandomForest needs numeric y for consistency)
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# ── 4. Split into Train and Test Sets ───────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded,
    test_size=0.2,       # 20 % held out for testing
    random_state=42,     # Reproducible split
    stratify=y_encoded   # Keep class proportions balanced
)

print(f"\n-- Train / Test Split ----------------------------------------")
print(f"  Training samples : {len(X_train)}")
print(f"  Testing  samples : {len(X_test)}")

# ── 5. Train the Random Forest Classifier ───────────────────
print("\n-- Training Random Forest Classifier ...")

model = RandomForestClassifier(
    n_estimators=100,    # Number of decision trees
    max_depth=None,      # Trees grow until leaves are pure
    random_state=42      # Reproducible results
)
model.fit(X_train, y_train)

print("  [OK] Training complete!")

# ── 6. Evaluate the Model ────────────────────────────────────
y_pred = model.predict(X_test)

# Decode numeric predictions back to crop names
y_test_labels = label_encoder.inverse_transform(y_test)
y_pred_labels = label_encoder.inverse_transform(y_pred)

accuracy = accuracy_score(y_test, y_pred)

print("\n-- Model Accuracy --------------------------------------------")
print(f"  Accuracy : {accuracy * 100:.2f} %")

print("\n-- Classification Report -------------------------------------")
print(classification_report(y_test_labels, y_pred_labels, zero_division=0))

# ── 7. Feature Importance ────────────────────────────────────
importances = model.feature_importances_
feat_importance = pd.Series(importances, index=feature_columns).sort_values(ascending=False)

print("-- Feature Importance (most -> least influential) -----------")
for feat, score in feat_importance.items():
    bar = "#" * int(score * 50)
    print(f"  {feat:<13} {score:.4f}  {bar}")

# ── 8. Predict on a Sample Input ────────────────────────────
print("\n-- Sample Crop Prediction ------------------------------------")

sample_input = {
    "N"           : 90,     # Nitrogen   (kg/ha)
    "P"           : 42,     # Phosphorus (kg/ha)
    "K"           : 43,     # Potassium  (kg/ha)
    "temperature" : 20.87,  # Celsius
    "humidity"    : 82.00,  # %
    "ph"          : 6.50,   # soil pH
    "rainfall"    : 202.93  # mm
}

print("\n  Input soil / climate conditions:")
for key, val in sample_input.items():
    print(f"    {key:<13} = {val}")

# Convert to DataFrame so column names are preserved
sample_df = pd.DataFrame([sample_input])

# Predict class and probability
predicted_encoded = model.predict(sample_df)[0]
predicted_crop    = label_encoder.inverse_transform([predicted_encoded])[0]

probabilities     = model.predict_proba(sample_df)[0]
confidence        = probabilities.max() * 100

print(f"\n  [RESULT] Recommended Crop : {predicted_crop.upper()}")
print(f"           Confidence       : {confidence:.1f} %")

# Top-3 alternative crops
top3_indices = np.argsort(probabilities)[::-1][:3]
print("\n  Top 3 recommendations:")
for rank, idx in enumerate(top3_indices, start=1):
    crop_name = label_encoder.inverse_transform([idx])[0]
    print(f"    {rank}. {crop_name:<15} ({probabilities[idx]*100:.1f} %)")

print("\n" + "=" * 55)
print("   Analysis Complete")
print("=" * 55)
