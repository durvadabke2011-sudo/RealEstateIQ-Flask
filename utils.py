"""
utils.py — Utility functions for Indian Real Estate Prediction System.
Logic is IDENTICAL to the original Streamlit project.
"""

import sqlite3
import os
import pandas as pd
from datetime import datetime

# ─────────────────────────────────────────────
# INR Formatting
# ─────────────────────────────────────────────
def format_inr(amount: float, show_lakh_crore: bool = False) -> str:
    """Format number in Indian numbering system with ₹ symbol."""
    amount = round(amount)

    def _indian_format(n: int) -> str:
        s = str(abs(n))
        if len(s) <= 3:
            return s
        result = s[-3:]
        s = s[:-3]
        while s:
            result = s[-2:] + "," + result
            s = s[:-2]
        return result

    formatted = f"₹{_indian_format(int(amount))}"
    if show_lakh_crore:
        if amount >= 1_00_00_000:
            formatted += f" ({amount / 1_00_00_000:.2f} Cr)"
        elif amount >= 1_00_000:
            formatted += f" ({amount / 1_00_000:.2f} L)"
    return formatted


def to_lakhs(amount: float) -> str:
    return f"₹{amount / 1_00_000:.2f} Lakhs"


def to_crores(amount: float) -> str:
    return f"₹{amount / 1_00_00_000:.2f} Crores"


def amount_label(amount: float) -> str:
    if amount >= 1_00_00_000:
        return to_crores(amount)
    elif amount >= 1_00_000:
        return to_lakhs(amount)
    return format_inr(amount)


# ─────────────────────────────────────────────
# EMI Calculator
# ─────────────────────────────────────────────
def calculate_emi(principal: float, annual_rate: float, tenure_years: int) -> dict:
    """EMI = [P × R × (1+R)^N] / [(1+R)^N – 1]"""
    if annual_rate == 0:
        monthly_emi  = principal / (tenure_years * 12)
        total_payment = principal
        total_interest = 0.0
    else:
        R = annual_rate / (12 * 100)
        N = tenure_years * 12
        emi = (principal * R * (1 + R) ** N) / ((1 + R) ** N - 1)
        monthly_emi   = emi
        total_payment = emi * N
        total_interest = total_payment - principal

    return {
        "monthly_emi":    round(monthly_emi),
        "total_payment":  round(total_payment),
        "total_interest": round(total_interest),
    }


# ─────────────────────────────────────────────
# Buy vs Rent Analysis
# ─────────────────────────────────────────────
def buy_vs_rent_analysis(price: float, rent: float, area: float) -> dict:
    price_per_sqft = price / area if area > 0 else 0
    rent_per_sqft  = rent  / area if area > 0 else 0
    annual_rent    = rent * 12
    rental_yield   = (annual_rent / price * 100) if price > 0 else 0

    suggestion = "Better to Rent 🏠" if rental_yield > 3.0 else "Better to Buy 🏡"
    reason = (
        f"Rental yield is {rental_yield:.2f}% (>3%), renting offers better cash flexibility."
        if rental_yield > 3.0
        else f"Rental yield is only {rental_yield:.2f}% (<3%), buying builds long-term equity."
    )

    return {
        "price_per_sqft": round(price_per_sqft, 2),
        "rent_per_sqft":  round(rent_per_sqft, 2),
        "annual_rent":    round(annual_rent),
        "rental_yield":   round(rental_yield, 2),
        "suggestion":     suggestion,
        "reason":         reason,
    }


# ─────────────────────────────────────────────
# SQLite History
# ─────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "history.db")


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_type  TEXT,
            inputs           TEXT,
            predicted_value  REAL,
            timestamp        TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_prediction(prediction_type: str, inputs: dict, predicted_value: float):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO prediction_history (prediction_type, inputs, predicted_value, timestamp) "
        "VALUES (?,?,?,?)",
        (prediction_type, str(inputs), predicted_value,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def load_history() -> pd.DataFrame:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT * FROM prediction_history ORDER BY id DESC", conn
    )
    conn.close()
    return df


def clear_history():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM prediction_history")
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat",
    "Lucknow", "Kanpur", "Nagpur", "Indore", "Thane",
    "Bhopal", "Visakhapatnam", "Patna", "Vadodara", "Ghaziabad",
    "Noida", "Gurugram", "Faridabad", "Meerut", "Coimbatore",
    "Kochi", "Chandigarh", "Agra", "Varanasi", "Nashik",
]

FURNISHING_OPTIONS = ["Furnished", "Semi-Furnished", "Unfurnished"]

PROPERTY_TYPES = [
    "Apartment", "Villa", "Independent House",
    "Builder Floor", "Studio Apartment", "Penthouse",
    "Row House", "Farmhouse",
]
