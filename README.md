<div align="center">

# 🛵 DeliverIQ
### AI-powered food delivery time prediction, with explanations for every ETA

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LightGBM](https://img.shields.io/badge/LightGBM-Model-2ED3A0)](https://lightgbm.readthedocs.io/)
[![SHAP](https://img.shields.io/badge/SHAP-Explainable%20AI-FF6B3D)](https://shap.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<a href="https://your-app-link.streamlit.app/" target="_blank">
<img src="https://img.shields.io/badge/🚀_LIVE_DEMO-Open_App-FF6B3D?style=for-the-badge&labelColor=0B0D17" alt="Live Demo">
</a>
&nbsp;
<a href="#-results">
<img src="https://img.shields.io/badge/📊_RESULTS-View_Metrics-5B8CFF?style=for-the-badge&labelColor=0B0D17" alt="Results">
</a>
&nbsp;
<a href="#️-run-locally">
<img src="https://img.shields.io/badge/⚙️_RUN_LOCALLY-Setup_Guide-2ED3A0?style=for-the-badge&labelColor=0B0D17" alt="Run locally">
</a>


<img src="assets/hero.png" alt="DeliverIQ hero" width="100%">

</div>

---

## 🎯 Problem statement

A food delivery app shows an ETA the moment you place an order. If the ETA is **too optimistic**, customers get frustrated and support tickets go up. If it is **too pessimistic**, customers cancel before ordering.

**DeliverIQ** predicts delivery time (in minutes) from order, rider, route and environment data. For every prediction it also explains which factors added time and which saved time.

## ✨ Highlights

| | |
|---|---|
| 🎯 **Accurate** | Tuned LightGBM: **MAE 2.12 min**, **R² 0.93**, **93.8%** of test orders predicted within ±5 min |
| 🧠 **Explainable** | SHAP waterfall for every single prediction, plus global feature importance |
| 🧪 **Feature engineering** | Haversine distance, peak-hour and weekend flags, pickup wait time |
| 🔁 **What-if simulator** | Shows how the ETA changes with distance at each traffic level |
| 📊 **Analytics cockpit** | Interactive filters, heatmaps, geo map, distributions |
| 🎨 **Premium UI** | Animated hero, count-up KPIs, glassmorphism cards, dark theme |

## 🖼️ Screenshots

<table>
<tr>
<td width="50%"><b>⚡ Predict ETA + SHAP explanation</b><br><img src="assets/predict.png"></td>
<td width="50%"><b>🧠 Model Lab</b><br><img src="assets/model_lab.png"></td>
</tr>
<tr>
<td><b>🏠 Overview</b><br><img src="assets/overview.png"></td>
<td><b>🔍 Explore</b><br><img src="assets/explore.png"></td>
</tr>
</table>

## 🏗️ Architecture

```mermaid
flowchart LR
    A[🗂️ Raw orders CSV] --> B[🧹 clean]
    B --> C[🧪 build_features<br/>distance · peak hour · weekend]
    C --> D[🔀 ColumnTransformer<br/>scale + one-hot]
    D --> E[🏋️ 4 models + CV<br/>RandomizedSearch tuning]
    E --> F[💾 best_model.joblib]
    F --> G[🎈 Streamlit app]
    E --> H[🔍 SHAP explainer]
    H --> G
```

## 📊 Results

All models use the same 80/20 train/test split (9,600 / 2,400 orders).

| Model | MAE (min) ↓ | RMSE ↓ | R² ↑ | Within ±5 min ↑ |
|---|---:|---:|---:|---:|
| **LightGBM (tuned)** 🏆 | **2.12** | **2.65** | **0.929** | **93.8%** |
| LightGBM (default) | 2.19 | 2.75 | 0.924 | 93.0% |
| Linear Regression (baseline) | 2.29 | 2.87 | 0.917 | 92.1% |
| Random Forest | 2.77 | 3.58 | 0.871 | 84.8% |

**Top drivers of delivery time (mean |SHAP| in minutes):**
1. 🚦 Road traffic density: **6.7 min**
2. 📍 Distance: **4.6 min**
3. 🌦️ Weather: **3.0 min**
4. 📦 Multiple deliveries on one trip: **1.9 min**
5. ⭐ Rider rating: **1.6 min**

### 💡 Key insights
- **Traffic matters more than distance.** A jam adds around 12 minutes, and every kilometre also takes longer in heavy traffic.
- **Stormy weather with a jam** is the worst case at about **39 min**, compared with about 17 min in the best case.
- **Each extra order on a trip** adds about **4 minutes**.
- **Riders rated below 4.0** are about **6 minutes slower** than riders rated 4.8 and above.
- Tree models beat the linear baseline because they capture **interactions**, such as traffic × distance and bad weather × bicycle.

## 📁 Project structure

```
deliveriq/
├── app/
│   ├── app.py               # Streamlit app (5 tabs)
│   └── styles.py            # Custom CSS, animated SVG hero, KPI component
├── src/
│   ├── generate_data.py     # Builds the dataset
│   ├── features.py          # Cleaning + feature engineering (shared by train & app)
│   └── train.py             # Train, compare, tune, explain, save
├── data/
│   ├── raw/food_delivery.csv
│   └── processed/cleaned_food_delivery.csv
├── models/
│   ├── best_model.joblib    # Full sklearn pipeline
│   ├── metrics.json
│   ├── feature_importance.csv
│   └── test_predictions.csv
├── assets/                  # README screenshots
├── .streamlit/config.toml   # Dark theme
└── requirements.txt
```

## ⚙️ Run locally

```bash
git clone https://github.com/<your-username>/deliveriq.git
cd deliveriq
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Optional: rebuild data & retrain (~1 min). A trained model is already included.
python src/generate_data.py
python src/train.py

streamlit run app/app.py
```

## 🚀 Deploy (free)

1. Push this repo to GitHub.
2. Go to **[share.streamlit.io](https://share.streamlit.io)**, click **New app**, pick the repo, and set the main file path to `app/app.py`.
3. Click **Deploy**, then paste the live URL into the **Live Demo** link at the top of this README.

## 🧾 Dataset

12,000 orders across 10 Indian cities. The data is **synthetic**: `src/generate_data.py` generates it with realistic patterns (traffic peaks, weather delays, rider effects). Its schema mirrors the public Kaggle *Food Delivery Dataset*, so you can replace `data/raw/food_delivery.csv` with real data and run `train.py` without changing any code.

| Column | Description |
|---|---|
| `Delivery_person_Age`, `Delivery_person_Ratings` | Rider profile |
| `Restaurant_*`, `Delivery_location_*` | Coordinates (used for haversine distance) |
| `Order_Date`, `Time_Orderd`, `Time_Order_picked` | Timestamps (hour, weekday, pickup wait) |
| `Weather_conditions`, `Road_traffic_density` | Environment |
| `Type_of_order`, `Type_of_vehicle`, `Vehicle_condition` | Order & vehicle |
| `multiple_deliveries`, `Festival`, `City_type` | Context |
| `Time_taken(min)` | 🎯 Target |

## 🔮 Future scope
- Live traffic and weather APIs for real-time ETAs
- A FastAPI endpoint + Docker image for serving
- Quantile regression for calibrated prediction intervals
- MLflow experiment tracking

## 👩‍💻 Author

**Ayushi Shukla**, AI & ML Intern, Codomax Digital Solutions
Capstone project for the AI & ML Virtual Internship (2026)

⭐ If you found this useful, consider starring the repo!
