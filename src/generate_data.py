"""
Generate a realistic synthetic food-delivery dataset.

The schema mirrors the popular public "Food Delivery Dataset" (Indian cities),
so you can drop in your own cleaned CSV later with the same columns.

Run:  python src/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N = 12_000
ROOT = Path(__file__).resolve().parents[1]

CITIES = {
    # city: (lat, lon, city_type)
    "Mumbai": (19.0760, 72.8777, "Metropolitian"),
    "Delhi": (28.6139, 77.2090, "Metropolitian"),
    "Bengaluru": (12.9716, 77.5946, "Metropolitian"),
    "Chennai": (13.0827, 80.2707, "Metropolitian"),
    "Hyderabad": (17.3850, 78.4867, "Metropolitian"),
    "Pune": (18.5204, 73.8567, "Urban"),
    "Jaipur": (26.9124, 75.7873, "Urban"),
    "Lucknow": (26.8467, 80.9462, "Urban"),
    "Indore": (22.7196, 75.8577, "Semi-Urban"),
    "Surat": (21.1702, 72.8311, "Semi-Urban"),
}
WEATHER = ["Sunny", "Cloudy", "Windy", "Fog", "Stormy", "Sandstorms"]
WEATHER_P = [0.28, 0.22, 0.16, 0.14, 0.12, 0.08]
WEATHER_DELAY = {"Sunny": 0, "Cloudy": 1.5, "Windy": 2.5, "Fog": 5, "Stormy": 6.5, "Sandstorms": 5.5}
TRAFFIC_DELAY = {"Low": 0, "Medium": 4, "High": 7, "Jam": 12}
VEHICLE_SPEED = {"motorcycle": 1.0, "scooter": 1.08, "electric_scooter": 1.12, "bicycle": 1.45}
ORDER_PREP = {"Snack": 7, "Drinks": 6, "Meal": 12, "Buffet": 15}


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def traffic_for_hour(h):
    if h in (12, 13, 19, 20, 21):
        return RNG.choice(["Medium", "High", "Jam"], p=[0.2, 0.35, 0.45])
    if h in (11, 14, 18, 22):
        return RNG.choice(["Low", "Medium", "High", "Jam"], p=[0.15, 0.45, 0.3, 0.1])
    return RNG.choice(["Low", "Medium", "High"], p=[0.65, 0.28, 0.07])


def main():
    city_names = list(CITIES)
    city = RNG.choice(city_names, size=N, p=[.16, .15, .14, .1, .1, .09, .07, .07, .06, .06])
    base = np.array([CITIES[c][:2] for c in city])
    rest_lat = base[:, 0] + RNG.normal(0, 0.06, N)
    rest_lon = base[:, 1] + RNG.normal(0, 0.06, N)
    dist_target = RNG.gamma(2.2, 2.6, N).clip(0.5, 22)  # km
    angle = RNG.uniform(0, 2 * np.pi, N)
    drop_lat = rest_lat + (dist_target / 111) * np.cos(angle)
    drop_lon = rest_lon + (dist_target / (111 * np.cos(np.radians(rest_lat)))) * np.sin(angle)

    hours = RNG.choice(np.arange(8, 24), size=N,
                       p=np.array([2, 3, 4, 8, 10, 7, 4, 3, 4, 6, 10, 12, 11, 8, 5, 3]) / 100)
    minutes = RNG.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55], size=N)
    dates = pd.to_datetime("2026-02-11") + pd.to_timedelta(RNG.integers(0, 50, N), unit="D")
    order_dt = dates + pd.to_timedelta(hours, unit="h") + pd.to_timedelta(minutes, unit="m")
    pickup_dt = order_dt + pd.to_timedelta(RNG.choice([5, 10, 15], N), unit="m")

    weather = RNG.choice(WEATHER, size=N, p=WEATHER_P)
    traffic = np.array([traffic_for_hour(h) for h in hours])
    vehicle = RNG.choice(list(VEHICLE_SPEED), size=N, p=[0.58, 0.33, 0.07, 0.02])
    order_type = RNG.choice(list(ORDER_PREP), size=N)
    age = RNG.integers(20, 40, N)
    rating = np.round(np.clip(RNG.normal(4.6, 0.32, N), 2.5, 5.0), 1)
    vcond = RNG.choice([0, 1, 2, 3], size=N, p=[0.25, 0.3, 0.3, 0.15])
    multi = RNG.choice([0, 1, 2, 3], size=N, p=[0.31, 0.62, 0.05, 0.02])
    festival = RNG.choice(["No", "Yes"], size=N, p=[0.97, 0.03])
    city_type = np.array([CITIES[c][2] for c in city])

    km = haversine(rest_lat, rest_lon, drop_lat, drop_lon)
    speed_factor = np.array([VEHICLE_SPEED[v] for v in vehicle])
    t = (
        -5
        + np.array([ORDER_PREP[o] for o in order_type]) * 0.35
        + km * 1.35 * speed_factor * np.array([{"Low": 0.85, "Medium": 1.0, "High": 1.2, "Jam": 1.45}[x] for x in traffic])
        + np.where(np.isin(weather, ["Stormy", "Fog", "Sandstorms"]) & (vehicle == "bicycle"), 6, 0)
        + np.where(rating < 4.0, (4.0 - rating) * 9, 0)
        + np.where((hours >= 22) & (km > 10), 4, 0)
        + np.array([TRAFFIC_DELAY[x] for x in traffic])
        + np.array([WEATHER_DELAY[w] for w in weather])
        + multi * 4.2
        + (festival == "Yes") * 11
        + (city_type == "Metropolitian") * 2.5
        + (city_type == "Semi-Urban") * 4.5
        + (5.0 - rating) * 6.5
        + np.maximum(age - 30, 0) * 0.35
        + (3 - vcond) * 1.1
        + RNG.normal(0, 2.6, N)
    )
    t = np.clip(np.round(t), 10, 60).astype(int)

    df = pd.DataFrame({
        "ID": [f"0x{RNG.integers(0x1000, 0xffff):04x}{i:05d}" for i in range(N)],
        "Delivery_person_ID": [f"{c[:3].upper()}RES{RNG.integers(1, 20):02d}DEL{RNG.integers(1, 4):02d}" for c in city],
        "Delivery_person_Age": age,
        "Delivery_person_Ratings": rating,
        "Restaurant_latitude": rest_lat.round(6),
        "Restaurant_longitude": rest_lon.round(6),
        "Delivery_location_latitude": drop_lat.round(6),
        "Delivery_location_longitude": drop_lon.round(6),
        "Order_Date": order_dt.strftime("%d-%m-%Y"),
        "Time_Orderd": order_dt.strftime("%H:%M:%S"),
        "Time_Order_picked": pickup_dt.strftime("%H:%M:%S"),
        "Weather_conditions": weather,
        "Road_traffic_density": traffic,
        "Vehicle_condition": vcond,
        "Type_of_order": order_type,
        "Type_of_vehicle": vehicle,
        "multiple_deliveries": multi,
        "Festival": festival,
        "City": city,
        "City_type": city_type,
        "Time_taken(min)": t,
    })
    out = ROOT / "data" / "raw" / "food_delivery.csv"
    df.to_csv(out, index=False)
    print(f"Saved {len(df):,} rows -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
