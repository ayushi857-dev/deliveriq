"""
Train, compare and explain delivery-time models.

Pipeline: clean -> feature engineering -> ColumnTransformer -> model
Models compared: Linear Regression (baseline), Random Forest, LightGBM, tuned LightGBM.
Outputs (in models/): best_model.joblib, metrics.json, feature_importance.csv,
                      test_predictions.csv
Run:  python src/train.py
"""
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap
from lightgbm import LGBMRegressor
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from features import CATEGORICAL, FEATURES, NUMERIC, TARGET, build_features, clean

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)
SEED = 42


def make_preprocessor(scale: bool) -> ColumnTransformer:
    num = StandardScaler() if scale else "passthrough"
    return ColumnTransformer([
        ("num", num, NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
    ], verbose_feature_names_out=False)


def evaluate(y_true, y_pred) -> dict:
    return {
        "MAE": round(float(mean_absolute_error(y_true, y_pred)), 3),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 3),
        "R2": round(float(r2_score(y_true, y_pred)), 4),
        "Within_5min_%": round(float((np.abs(y_true - y_pred) <= 5).mean() * 100), 2),
    }


def main():
    raw = pd.read_csv(ROOT / "data" / "raw" / "food_delivery.csv")
    df = build_features(clean(raw))
    df.to_csv(ROOT / "data" / "processed" / "cleaned_food_delivery.csv", index=False)
    print(f"Clean rows: {len(df):,}")

    X, y = df[FEATURES], df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED)
    cv = KFold(5, shuffle=True, random_state=SEED)

    candidates = {
        "Linear Regression": Pipeline([("prep", make_preprocessor(True)), ("model", LinearRegression())]),
        "Random Forest": Pipeline([("prep", make_preprocessor(False)),
                                   ("model", RandomForestRegressor(n_estimators=120, min_samples_leaf=3, max_features=0.5,
                                                                   n_jobs=-1, random_state=SEED))]),
        "LightGBM": Pipeline([("prep", make_preprocessor(False)),
                              ("model", LGBMRegressor(random_state=SEED, verbose=-1, n_jobs=2))]),
    }

    results, fitted = {}, {}
    for name, pipe in candidates.items():
        t0 = time.time()
        cv_mae = -cross_val_score(pipe, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error").mean()
        pipe.fit(X_train, y_train)
        m = evaluate(y_test.values, pipe.predict(X_test))
        m.update(CV_MAE=round(float(cv_mae), 3), train_sec=round(time.time() - t0, 1))
        results[name], fitted[name] = m, pipe
        print(f"{name:<20} {m}")

    # Hyperparameter tuning for LightGBM
    t0 = time.time()
    search = RandomizedSearchCV(
        Pipeline([("prep", make_preprocessor(False)), ("model", LGBMRegressor(random_state=SEED, verbose=-1, n_jobs=2))]),
        {
            "model__n_estimators": [300, 500, 800],
            "model__learning_rate": [0.02, 0.03, 0.05, 0.08],
            "model__num_leaves": [15, 31, 63],
            "model__min_child_samples": [10, 20, 40],
            "model__subsample": [0.7, 0.85, 1.0],
            "model__subsample_freq": [1],
            "model__colsample_bytree": [0.7, 0.85, 1.0],
            "model__reg_lambda": [0, 1, 5],
        },
        n_iter=12, cv=3, scoring="neg_mean_absolute_error", random_state=SEED, n_jobs=1,
    )
    search.fit(X_train, y_train)
    best = search.best_estimator_
    m = evaluate(y_test.values, best.predict(X_test))
    m.update(CV_MAE=round(float(-search.best_score_), 3), train_sec=round(time.time() - t0, 1))
    results["LightGBM (tuned)"], fitted["LightGBM (tuned)"] = m, best
    print(f"{'LightGBM (tuned)':<20} {m}")

    best_name = min(results, key=lambda k: results[k]["MAE"])
    final = fitted[best_name]
    print(f"\nBest model: {best_name}")

    # SHAP global importance, aggregated back to original feature names
    prep, model = final.named_steps["prep"], final.named_steps["model"]
    sample = X_test.sample(min(1500, len(X_test)), random_state=SEED)
    Xt = prep.transform(sample)
    sv = shap.TreeExplainer(model).shap_values(Xt)
    names = prep.get_feature_names_out()
    agg = {}
    for i, n in enumerate(names):
        base = next((c for c in CATEGORICAL if n.startswith(c + "_")), n)
        agg[base] = agg.get(base, 0) + np.abs(sv[:, i]).mean()
    imp = pd.Series(agg).sort_values(ascending=False).rename("mean_abs_shap")
    imp.to_csv(MODELS / "feature_importance.csv", index_label="feature")

    preds = X_test.copy()
    preds["actual"] = y_test.values
    preds["predicted"] = final.predict(X_test).round(2)
    preds.to_csv(MODELS / "test_predictions.csv", index=False)

    joblib.dump(final, MODELS / "best_model.joblib")
    json.dump({
        "best_model": best_name,
        "best_params": {k.replace("model__", ""): v for k, v in search.best_params_.items()},
        "results": results,
        "n_train": len(X_train), "n_test": len(X_test),
        "features": FEATURES,
    }, open(MODELS / "metrics.json", "w"), indent=2)
    print("Saved model + metrics to models/")


if __name__ == "__main__":
    main()
