"""
Smart Crop Recommendation System — Flask Backend
================================================
Trains a RandomForest model on startup (or loads a cached one),
then exposes a REST API consumed by the modern Bootstrap frontend.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score

# ── App setup ────────────────────────────────────────────────────────────────
app = Flask(__name__)

DATA_FILE  = "sample_crop_data.csv"
MODEL_FILE = "crop_model.pkl"
ENC_FILE   = "label_encoder.pkl"
META_FILE  = "model_meta.json"

FEATURE_COLS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

CROP_EMOJI = {
    "rice": "🌾", "maize": "🌽", "chickpea": "🫘", "kidneybeans": "🫘",
    "pigeonpeas": "🫘", "mothbeans": "🫘", "mungbean": "🫘", "blackgram": "🫘",
    "lentil": "🫘", "pomegranate": "🍎", "banana": "🍌", "mango": "🥭",
    "grapes": "🍇", "watermelon": "🍉", "muskmelon": "🍈", "apple": "🍎",
    "orange": "🍊", "papaya": "🍈", "coconut": "🥥", "cotton": "🌿",
    "jute": "🌿", "coffee": "☕",
}

CROP_TIPS = {
    "rice":        "Grows best in flooded paddies with high humidity and warm temperatures.",
    "maize":       "Requires well-drained soil and moderate rainfall.",
    "chickpea":    "Thrives in semi-arid regions with cool growing seasons.",
    "kidneybeans": "Prefers well-drained loamy soil with moderate moisture.",
    "pigeonpeas":  "Drought-tolerant; ideal for semi-arid tropical climates.",
    "mothbeans":   "Extremely drought-resistant; great for arid zones.",
    "mungbean":    "Grows well in sandy loam soils with moderate water.",
    "blackgram":   "Prefers warm humid conditions with good drainage.",
    "lentil":      "Grows in cool, dry climates with well-drained soil.",
    "pomegranate": "Suits semi-arid climate; tolerates drought once established.",
    "banana":      "Needs tropical heat, high humidity, and well-drained fertile soil.",
    "mango":       "Prefers hot dry season for flowering and wet season for growth.",
    "grapes":      "Thrives in warm days and cool nights with well-drained soil.",
    "watermelon":  "Loves hot weather and ample sunlight with sandy loam soil.",
    "muskmelon":   "Similar to watermelon; prefers warm dry conditions.",
    "apple":       "Needs a cold dormancy period with well-drained loamy soil.",
    "orange":      "Grows well in subtropical climates with ample sunshine.",
    "papaya":      "Tropical fruit; needs warm weather and good drainage.",
    "coconut":     "Coastal tropical crop; loves sandy soil and high humidity.",
    "cotton":      "Requires hot dry climate with moderate water supply.",
    "jute":        "Needs warm humid climate with sandy loam soil.",
    "coffee":      "Grows in tropical highlands with moderate rainfall and shade.",
}

# ── Model management ─────────────────────────────────────────────────────────
def train_and_save():
    """Train the model, persist it, and return (model, encoder, meta dict)."""
    df = pd.read_csv(DATA_FILE)
    X  = df[FEATURE_COLS]
    y  = df["label"]

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)

    acc = accuracy_score(y_test, clf.predict(X_test))

    fi = dict(zip(FEATURE_COLS, clf.feature_importances_.tolist()))
    meta = {
        "accuracy": round(float(acc) * 100, 2),
        "n_samples": int(len(df)),
        "n_classes": int(len(le.classes_)),
        "classes": le.classes_.tolist(),
        "feature_importance": fi,
    }

    joblib.dump(clf, MODEL_FILE)
    joblib.dump(le, ENC_FILE)
    with open(META_FILE, "w") as f:
        json.dump(meta, f)

    return clf, le, meta


def load_or_train():
    if all(os.path.exists(p) for p in (MODEL_FILE, ENC_FILE, META_FILE)):
        clf  = joblib.load(MODEL_FILE)
        le   = joblib.load(ENC_FILE)
        with open(META_FILE) as f:
            meta = json.load(f)
    else:
        clf, le, meta = train_and_save()
    return clf, le, meta


model, label_encoder, model_meta = load_or_train()

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template(
        "index.html",
        accuracy=model_meta["accuracy"],
        n_samples=model_meta["n_samples"],
        n_classes=model_meta["n_classes"],
        classes=model_meta["classes"],
    )


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True)

    try:
        values = {col: float(data[col]) for col in FEATURE_COLS}
    except (KeyError, ValueError) as e:
        return jsonify({"error": f"Invalid input: {e}"}), 400

    sample = pd.DataFrame([values])
    proba  = model.predict_proba(sample)[0]

    top3_idx   = np.argsort(proba)[::-1][:3]
    top3       = [
        {
            "crop":       label_encoder.inverse_transform([i])[0],
            "confidence": round(float(proba[i]) * 100, 1),
            "emoji":      CROP_EMOJI.get(label_encoder.inverse_transform([i])[0], "🌱"),
        }
        for i in top3_idx
    ]

    best_crop = top3[0]["crop"]
    return jsonify({
        "top3":     top3,
        "tip":      CROP_TIPS.get(best_crop, "Ensure proper soil and water management."),
        "features": model_meta["feature_importance"],
    })


@app.route("/stats")
def stats():
    return jsonify(model_meta)


@app.route("/retrain", methods=["POST"])
def retrain():
    global model, label_encoder, model_meta
    model, label_encoder, model_meta = train_and_save()
    return jsonify({"status": "ok", "accuracy": model_meta["accuracy"]})


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
