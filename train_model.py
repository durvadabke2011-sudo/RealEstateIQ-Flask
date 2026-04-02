"""
train_model.py — Generate synthetic Indian real estate data and train ML models.
Run ONCE before starting the Flask app:  python train_model.py

This file is IDENTICAL to the original Streamlit project's train_model.py.
It generates:
    data/price_data.csv
    data/rent_data.csv
    model/price_model.pkl
    model/rent_model.pkl
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# ─── Paths ───────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "model")
os.makedirs(DATA_DIR,  exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# ─── City multipliers ─────────────────────────────────────────────────────────
CITY_PRICE_FACTOR = {
    "Mumbai": 2.5, "Delhi": 1.8, "Bangalore": 1.9, "Hyderabad": 1.4,
    "Chennai": 1.3, "Kolkata": 1.1, "Pune": 1.5, "Ahmedabad": 1.0,
    "Jaipur": 0.85, "Surat": 0.9, "Lucknow": 0.8, "Kanpur": 0.75,
    "Nagpur": 0.85, "Indore": 0.9, "Thane": 1.7, "Bhopal": 0.8,
    "Visakhapatnam": 1.0, "Patna": 0.7, "Vadodara": 0.85, "Ghaziabad": 1.1,
    "Noida": 1.6, "Gurugram": 1.9, "Faridabad": 1.2, "Meerut": 0.75,
    "Coimbatore": 0.9, "Kochi": 1.1, "Chandigarh": 1.2, "Agra": 0.7,
    "Varanasi": 0.7, "Nashik": 0.85,
}
CITY_RENT_FACTOR   = {k: v * 0.4 for k, v in CITY_PRICE_FACTOR.items()}
FURNISH_PRICE_BONUS = {"Furnished": 1.15, "Semi-Furnished": 1.05, "Unfurnished": 1.0}
FURNISH_RENT_BONUS  = {"Furnished": 1.25, "Semi-Furnished": 1.10, "Unfurnished": 1.0}
PROP_TYPE_MULT = {
    "Apartment": 1.0, "Villa": 1.8, "Independent House": 1.5,
    "Builder Floor": 1.1, "Studio Apartment": 0.85, "Penthouse": 2.2,
    "Row House": 1.3, "Farmhouse": 1.6,
}
CITIES     = list(CITY_PRICE_FACTOR.keys())
FURNISHINGS = ["Furnished", "Semi-Furnished", "Unfurnished"]
PROP_TYPES  = list(PROP_TYPE_MULT.keys())


# ─── Data generation ─────────────────────────────────────────────────────────
def generate_price_data(n: int = 5000) -> pd.DataFrame:
    np.random.seed(42)
    records = []
    for _ in range(n):
        city    = np.random.choice(CITIES)
        furnish = np.random.choice(FURNISHINGS)
        ptype   = np.random.choice(PROP_TYPES)
        bedrooms  = np.random.randint(1, 6)
        bathrooms = np.random.randint(1, min(bedrooms + 2, 6))
        parking   = np.random.randint(0, 4)
        area      = np.random.randint(300, 5000)
        base_price_per_sqft = 4000
        city_f    = CITY_PRICE_FACTOR[city]
        furnish_f = FURNISH_PRICE_BONUS[furnish]
        prop_f    = PROP_TYPE_MULT[ptype]
        price = (
            base_price_per_sqft * area * city_f * furnish_f * prop_f
            + bedrooms  * 3_00_000
            + bathrooms * 1_50_000
            + parking   * 2_00_000
            + np.random.normal(0, 2_00_000)
        )
        price = max(price, 5_00_000)
        records.append({
            "area": area, "bedrooms": bedrooms, "bathrooms": bathrooms,
            "location": city, "furnishing": furnish, "property_type": ptype,
            "parking": parking, "price": round(price),
        })
    return pd.DataFrame(records)


def generate_rent_data(n: int = 5000) -> pd.DataFrame:
    np.random.seed(123)
    records = []
    for _ in range(n):
        city    = np.random.choice(CITIES)
        furnish = np.random.choice(FURNISHINGS)
        ptype   = np.random.choice(PROP_TYPES)
        bedrooms  = np.random.randint(1, 6)
        bathrooms = np.random.randint(1, min(bedrooms + 2, 6))
        parking   = np.random.randint(0, 3)
        area      = np.random.randint(200, 4000)
        floor     = np.random.randint(0, 30)
        age       = np.random.randint(0, 30)
        base_rent_per_sqft = 12
        city_f    = CITY_RENT_FACTOR[city]
        furnish_f = FURNISH_RENT_BONUS[furnish]
        prop_f    = PROP_TYPE_MULT[ptype]
        rent = (
            base_rent_per_sqft * area * city_f * furnish_f * prop_f
            + bedrooms  * 2000
            + bathrooms * 800
            + parking   * 1000
            + floor     * 200
            - age       * 100
            + np.random.normal(0, 1000)
        )
        rent = max(rent, 2000)
        records.append({
            "area": area, "bedrooms": bedrooms, "bathrooms": bathrooms,
            "location": city, "furnishing": furnish, "property_type": ptype,
            "parking": parking, "floor": floor, "age": age, "rent": round(rent),
        })
    return pd.DataFrame(records)


# ─── Encoding helpers ─────────────────────────────────────────────────────────
def encode_df(df: pd.DataFrame, cat_cols: list, encoders: dict = None):
    df = df.copy()
    if encoders is None:
        encoders = {}
    for col in cat_cols:
        if col not in encoders:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
        else:
            le = encoders[col]
            df[col] = le.transform(df[col].astype(str))
    return df, encoders


# ─── Model training ──────────────────────────────────────────────────────────
def evaluate(model, X_test, y_test, name: str) -> dict:
    preds = model.predict(X_test)
    r2    = r2_score(y_test, preds)
    mae   = mean_absolute_error(y_test, preds)
    rmse  = np.sqrt(mean_squared_error(y_test, preds))
    print(f"  [{name}]  R²={r2:.4f}  MAE={mae:,.0f}  RMSE={rmse:,.0f}")
    return {"model": model, "name": name, "r2": r2, "mae": mae, "rmse": rmse}


def train_and_select(X_train, X_test, y_train, y_test, label: str) -> dict:
    candidates = [
        ("LinearRegression",  LinearRegression()),
        ("RandomForest",      RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)),
        ("GradientBoosting",  GradientBoostingRegressor(n_estimators=100, random_state=42)),
    ]
    results = []
    print(f"\n── {label} models ──────────────────────────────────────")
    for name, mdl in candidates:
        mdl.fit(X_train, y_train)
        results.append(evaluate(mdl, X_test, y_test, name))
    best = max(results, key=lambda r: r["r2"])
    print(f"  ✔ Best model: {best['name']}  (R²={best['r2']:.4f})")
    return best


def get_feature_importance(model, feature_names: list) -> dict:
    if hasattr(model, "feature_importances_"):
        imp = model.feature_importances_
    elif hasattr(model, "coef_"):
        imp = np.abs(model.coef_)
    else:
        return {"feature": [], "importance": []}
    paired = sorted(zip(feature_names, imp.tolist()), key=lambda x: x[1], reverse=True)
    return {"feature": [p[0] for p in paired], "importance": [p[1] for p in paired]}


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("=" * 55)
    print("  Indian Real Estate ML Training Pipeline")
    print("=" * 55)

    # ── Price model ──────────────────────────────────────
    print("\n[1/2] Generating price dataset …")
    price_df = generate_price_data(5000)
    price_df.to_csv(os.path.join(DATA_DIR, "price_data.csv"), index=False)
    print(f"      Saved price_data.csv  ({len(price_df)} rows)")

    price_cat      = ["location", "furnishing", "property_type"]
    price_features = ["area", "bedrooms", "bathrooms", "location",
                      "furnishing", "property_type", "parking"]
    enc_df, price_encoders = encode_df(price_df[price_features + ["price"]], price_cat)
    X_p = enc_df[price_features].values
    y_p = enc_df["price"].values
    Xp_train, Xp_test, yp_train, yp_test = train_test_split(X_p, y_p, test_size=0.2, random_state=42)
    best_price  = train_and_select(Xp_train, Xp_test, yp_train, yp_test, "PRICE")
    price_fi    = get_feature_importance(best_price["model"], price_features)
    price_bundle = {
        "model":              best_price["model"],
        "model_name":         best_price["name"],
        "encoders":           price_encoders,
        "features":           price_features,
        "cat_cols":           price_cat,
        "metrics":            {"r2": best_price["r2"], "mae": best_price["mae"], "rmse": best_price["rmse"]},
        "feature_importance": price_fi,
    }
    with open(os.path.join(MODEL_DIR, "price_model.pkl"), "wb") as f:
        pickle.dump(price_bundle, f)
    print("  ✔ Saved model/price_model.pkl")

    # ── Rent model ───────────────────────────────────────
    print("\n[2/2] Generating rent dataset …")
    rent_df = generate_rent_data(5000)
    rent_df.to_csv(os.path.join(DATA_DIR, "rent_data.csv"), index=False)
    print(f"      Saved rent_data.csv  ({len(rent_df)} rows)")

    rent_cat      = ["location", "furnishing", "property_type"]
    rent_features = ["area", "bedrooms", "bathrooms", "location",
                     "furnishing", "property_type", "parking", "floor", "age"]
    enc_rdf, rent_encoders = encode_df(rent_df[rent_features + ["rent"]], rent_cat)
    X_r = enc_rdf[rent_features].values
    y_r = enc_rdf["rent"].values
    Xr_train, Xr_test, yr_train, yr_test = train_test_split(X_r, y_r, test_size=0.2, random_state=42)
    best_rent  = train_and_select(Xr_train, Xr_test, yr_train, yr_test, "RENT")
    rent_fi    = get_feature_importance(best_rent["model"], rent_features)
    rent_bundle = {
        "model":              best_rent["model"],
        "model_name":         best_rent["name"],
        "encoders":           rent_encoders,
        "features":           rent_features,
        "cat_cols":           rent_cat,
        "metrics":            {"r2": best_rent["r2"], "mae": best_rent["mae"], "rmse": best_rent["rmse"]},
        "feature_importance": rent_fi,
    }
    with open(os.path.join(MODEL_DIR, "rent_model.pkl"), "wb") as f:
        pickle.dump(rent_bundle, f)
    print("  ✔ Saved model/rent_model.pkl")

    print("\n" + "=" * 55)
    print("  Training complete! Run: python app.py")
    print("=" * 55)


if __name__ == "__main__":
    main()
