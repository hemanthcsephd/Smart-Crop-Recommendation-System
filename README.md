# 🌾 Smart Crop Recommendation System

A full-stack AI web application that recommends the most suitable crop to grow based on soil nutrients and climate conditions — powered by a **Random Forest Classifier** and a modern **Bootstrap 5** UI with dark mode.

---

## 📸 Features

| Feature | Detail |
|---------|--------|
| Algorithm | Random Forest Classifier (100 trees) |
| Dataset | `sample_crop_data.csv` (110 rows, 22 crops) |
| Input | N, P, K, Temperature, Humidity, pH, Rainfall |
| Output | Top-3 crop recommendations with confidence % |
| UI | Bootstrap 5, dark mode, animations, mobile-ready |
| API | REST JSON endpoint (`POST /predict`) |

---

## 📂 Project Structure

```
Smart_Crop_Recommendation_System/
├── app.py                     # Flask backend + REST API
├── crop_recommendation.py     # Standalone ML script (CLI)
├── sample_crop_data.csv       # Training dataset
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── templates/
│   └── index.html             # Jinja2 HTML template (Bootstrap 5)
│
└── static/
    ├── css/
    │   └── style.css          # Custom styles + dark mode variables
    └── js/
        └── main.js            # Slider sync, dark mode, fetch API
```

> After first run, three cache files are created:
> `crop_model.pkl`, `label_encoder.pkl`, `model_meta.json`

---

## 🧪 Input Features

| Feature | Description | Range |
|---------|-------------|-------|
| N | Nitrogen content (kg/ha) | 0 – 140 |
| P | Phosphorus content (kg/ha) | 0 – 145 |
| K | Potassium content (kg/ha) | 0 – 210 |
| temperature | Average temperature (°C) | 8 – 44 |
| humidity | Relative humidity (%) | 14 – 100 |
| ph | Soil pH | 3.5 – 10 |
| rainfall | Annual rainfall (mm) | 20 – 300 |

---

## 🌱 Supported Crops (22 classes)

apple, banana, blackgram, chickpea, coconut, coffee, cotton,
grapes, jute, kidneybeans, lentil, maize, mango, mothbeans,
mungbean, muskmelon, orange, papaya, pigeonpeas, pomegranate,
rice, watermelon

---

## 🚀 Getting Started

### 1. Clone / open the project folder

```bash
cd Smart_Crop_Recommendation_System
```

### 2. Create a virtual environment (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Flask development server

```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🖥️ Using the Web UI

1. Use the **sliders** or **number inputs** to enter soil/climate data.
2. Click a **Quick Preset** button (Rice, Maize, Banana…) to auto-fill values.
3. Click **Recommend Crop** — results appear instantly without a page reload.
4. The **Top 3 Recommendations** panel shows confidence bars for each crop.
5. The **Feature Importance** panel shows which input had the most impact.
6. Toggle **dark mode** with the moon icon in the top-right corner.

---

## 🌐 REST API

### POST `/predict`

**Request body** (JSON):
```json
{
  "N": 90, "P": 42, "K": 43,
  "temperature": 20.87,
  "humidity": 82.0,
  "ph": 6.5,
  "rainfall": 202.93
}
```

**Response** (JSON):
```json
{
  "top3": [
    { "crop": "rice",   "confidence": 100.0, "emoji": "🌾" },
    { "crop": "jute",   "confidence": 0.0,   "emoji": "🌿" },
    { "crop": "banana", "confidence": 0.0,   "emoji": "🍌" }
  ],
  "tip": "Grows best in flooded paddies with high humidity and warm temperatures.",
  "features": {
    "N": 0.082, "P": 0.071, "K": 0.113,
    "temperature": 0.189, "humidity": 0.178,
    "ph": 0.124, "rainfall": 0.243
  }
}
```

### GET `/stats`

Returns model metadata (accuracy, sample count, class list, feature importance).

### POST `/retrain`

Forces a model retrain from the CSV file. Useful after updating the dataset.

---

## ☁️ Deployment

### Option A — Render.com (Free tier, recommended)

1. Push the project to a **GitHub repository**.
2. Go to [render.com](https://render.com) → **New Web Service** → connect the repo.
3. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment:** Python 3.11
4. Click **Deploy** — live URL is provided automatically.

---

### Option B — Railway.app

1. Push to GitHub, then connect at [railway.app](https://railway.app).
2. Railway auto-detects Flask; just add:
   - **Start Command:** `gunicorn app:app`
3. Add `Procfile` (optional but explicit):
   ```
   web: gunicorn app:app
   ```

---

### Option C — Docker

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t cropsense .
docker run -p 5000:5000 cropsense
```

---

### Option D — Heroku

1. Add a `Procfile`:
   ```
   web: gunicorn app:app
   ```
2. Deploy:
   ```bash
   heroku create cropsense-ai
   git push heroku main
   heroku open
   ```

---

### Option E — Local production with Gunicorn (Linux/macOS)

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

---

## ⚙️ Environment Variables (optional)

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5000` | Port to listen on |
| `FLASK_ENV` | `production` | Set `development` for debug mode |

---

## 📦 Dependencies

```
flask>=3.0.0          # Web framework
pandas>=1.3.0         # Data loading & manipulation
numpy>=1.21.0         # Numerical operations
scikit-learn>=1.0.0   # RandomForestClassifier
joblib>=1.1.0         # Model serialisation
gunicorn>=21.2.0      # Production WSGI server
```

---

## 🔧 How the ML Pipeline Works

1. **Load** — `sample_crop_data.csv` is read with `pandas`.
2. **Encode** — Crop labels are integer-encoded with `LabelEncoder`.
3. **Split** — 80 % train / 20 % test (stratified, seed 42).
4. **Train** — `RandomForestClassifier(n_estimators=100)` is fitted.
5. **Cache** — Model + encoder serialised with `joblib`; loaded on subsequent starts.
6. **Predict** — Input JSON → `predict_proba()` → top-3 crops ranked by confidence.
