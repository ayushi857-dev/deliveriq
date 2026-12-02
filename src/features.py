"""Feature engineering shared by training and the app (single source of truth)."""
import numpy as np
import pandas as pd

TARGET = "Time_taken(min)"

NUMERIC = [
    "Delivery_person_Age", "Delivery_person_Ratings", "Vehicle_condition",
    "multiple_deliveries", "distance_km", "order_hour", "pickup_wait_min",
    "day_of_week", "is_weekend", "is_peak_hour",
]
CATEGORICAL = [
    "Weather_conditions", "Road_traffic_density", "Type_of_order",
    "Type_of_vehicle", "Festival", "City_type",
]
FEATURES = NUMERIC + CATEGORICAL

PRETTY = {
    "distance_km": "Distance (km)",
    "Delivery_person_Ratings": "Rider rating",
    "Delivery_person_Age": "Rider age",
    "Vehicle_condition": "Vehicle condition",
    "multiple_deliveries": "Multiple deliveries",
    "order_hour": "Order hour",
    "pickup_wait_min": "Pickup wait (min)",
    "day_of_week": "Day of week",
    "is_weekend": "Weekend",
    "is_peak_hour": "Peak hour",
    "Weather_conditions": "Weather",
    "Road_traffic_density": "Traffic",
    "Type_of_order": "Order type",
    "Type_of_vehicle": "Vehicle",
    "Festival": "Festival",
    "City_type": "City type",
}


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(np.asarray(lat2) - np.asarray(lat1))
    dl = np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: strip strings, coerce numerics, drop bad rows."""
    df = df.copy()
    for c in df.select_dtypes("object"):
        df[c] = df[c].astype(str).str.strip().replace({"NaN": np.nan, "nan": np.nan})
    df["Weather_conditions"] = df["Weather_conditions"].str.replace("conditions ", "", regex=False)
    if df[TARGET].dtype == object:
        df[TARGET] = df[TARGET].str.extract(r"(\d+)").astype(float)
    for c in ["Delivery_person_Age", "Delivery_person_Ratings", "multiple_deliveries"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=[TARGET, "Road_traffic_density", "Weather_conditions"])
    df = df[(df["Delivery_person_Ratings"] <= 5) & (df["Delivery_person_Age"] >= 18)]
    return df.reset_index(drop=True)


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add engineered features. Works for a full dataset or a single-row input."""
    df = df.copy()
    df["distance_km"] = haversine(
        df["Restaurant_latitude"].abs(), df["Restaurant_longitude"].abs(),
        df["Delivery_location_latitude"].abs(), df["Delivery_location_longitude"].abs(),
    ).round(2)

    order_dt = pd.to_datetime(df["Order_Date"] + " " + df["Time_Orderd"],
                              format="%d-%m-%Y %H:%M:%S", errors="coerce")
    picked = pd.to_datetime(df["Order_Date"] + " " + df["Time_Order_picked"],
                            format="%d-%m-%Y %H:%M:%S", errors="coerce")
    wait = (picked - order_dt).dt.total_seconds() / 60
    df["pickup_wait_min"] = wait.where(wait >= 0, wait + 1440).fillna(10)
    df["order_hour"] = order_dt.dt.hour.fillna(18).astype(int)
    df["day_of_week"] = order_dt.dt.dayofweek.fillna(3).astype(int)
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["is_peak_hour"] = df["order_hour"].isin([12, 13, 19, 20, 21]).astype(int)
    return df
