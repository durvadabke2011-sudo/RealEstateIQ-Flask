import os, pickle, numpy as np
from flask import Flask, render_template, request, redirect, url_for, session
from utils import format_inr, amount_label, calculate_emi, buy_vs_rent_analysis, save_prediction, load_history, clear_history, INDIAN_CITIES, FURNISHING_OPTIONS, PROPERTY_TYPES
from firebase_config import save_to_firebase

app = Flask(__name__)
app.secret_key = "re_secret_2024"

# ── Load models ──────────────────────────────────────────────────────────────
def load(name):
    p = os.path.join(os.path.dirname(__file__), "model", name)
    return pickle.load(open(p, "rb")) if os.path.exists(p) else None

price_bundle = load("price_model.pkl")
rent_bundle  = load("rent_model.pkl")

# ── Predict helper ────────────────────────────────────────────────────────────
def run_predict(bundle, row):
    for col in bundle["cat_cols"]:
        row[col] = int(bundle["encoders"][col].transform([str(row[col])])[0])
    X = np.array([[row[f] for f in bundle["features"]]])
    return max(float(bundle["model"].predict(X)[0]), 0)

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html", models_ready=bool(price_bundle and rent_bundle))

@app.route("/predict", methods=["GET", "POST"])
def predict():
    ctx = dict(cities=INDIAN_CITIES, furnishings=FURNISHING_OPTIONS, property_types=PROPERTY_TYPES)
    if request.method == "GET":
        return render_template("predict.html", **ctx)

    f  = request.form
    pt = f.get("pred_type", "price")

    try:
        base = dict(area=float(f["area"]), bedrooms=int(f["bedrooms"]),
                    bathrooms=int(f["bathrooms"]), location=f["location"],
                    furnishing=f["furnishing"], property_type=f["property_type"],
                    parking=int(f["parking"]))
    except (KeyError, ValueError) as e:
        return render_template("predict.html", error=f"Invalid input: {e}", **ctx)

    if pt == "price":
        bundle = price_bundle
        inp    = base
        pred   = run_predict(bundle, inp.copy())
        save_prediction("Price", inp, pred)
        save_to_firebase("price_predictions", {**inp, "predicted_price": pred})
        session["result"] = dict(pred_type="Price", predicted=pred,
            predicted_fmt=format_inr(pred, show_lakh_crore=True),
            label=amount_label(pred),
            price_per_sqft=f"₹{pred/base['area']:,.0f} / sq ft",
            r2_score=round(bundle["metrics"]["r2"], 4), inputs=inp)
    else:
        bundle = rent_bundle
        inp    = {**base, "floor": int(f.get("floor", 0)), "age": int(f.get("age", 0))}
        pred   = run_predict(bundle, inp.copy())
        save_prediction("Rent", inp, pred)
        save_to_firebase("rent_predictions", {**inp, "predicted_rent": pred})
        session["result"] = dict(pred_type="Rent", predicted=pred,
            predicted_fmt=format_inr(pred),
            label=f"₹{pred:,.0f} / month",
            annual_rent=format_inr(pred * 12, show_lakh_crore=True),
            rent_per_sqft=f"₹{pred/base['area']:,.2f} / sq ft",
            r2_score=round(bundle["metrics"]["r2"], 4), inputs=inp)

    return redirect(url_for("result"))

@app.route("/result")
def result():
    return render_template("result.html", result=session.get("result")) if session.get("result") else redirect(url_for("predict"))

@app.route("/emi", methods=["GET", "POST"])
def emi():
    res = None
    if request.method == "POST":
        try:
            p, r, t = float(request.form["principal"]), float(request.form["annual_rate"]), int(request.form["tenure_years"])
            res = calculate_emi(p, r, t)
            res.update(monthly_emi_fmt=format_inr(res["monthly_emi"]),
                       total_payment_fmt=format_inr(res["total_payment"], show_lakh_crore=True),
                       total_interest_fmt=format_inr(res["total_interest"], show_lakh_crore=True),
                       principal_fmt=format_inr(p, show_lakh_crore=True))
            R, N, bal, m = r/(1200) if r else 0, t*12, p, res["monthly_emi"]
            res["schedule"] = [{"month": i, "emi": format_inr(m),
                "principal": format_inr(m - bal*R), "interest": format_inr(bal*R),
                "balance": format_inr(max((bal := bal-(m-bal*R)), 0))}
                for i in range(1, min(13, N+1))]
        except Exception as e:
            res = {"error": str(e)}
    return render_template("emi.html", emi_result=res)

@app.route("/buyvrent", methods=["GET", "POST"])
def buyvrent():
    res = None
    if request.method == "POST":
        try:
            price, rent, area = float(request.form["price"]), float(request.form["rent"]), float(request.form["area"])
            res = buy_vs_rent_analysis(price, rent, area)
            res.update(price_fmt=format_inr(price, show_lakh_crore=True),
                       rent_fmt=format_inr(rent),
                       annual_rent_fmt=format_inr(res["annual_rent"], show_lakh_crore=True))
        except Exception:
            res = {"error": "Please enter valid numbers."}
    return render_template("buyvrent.html", analysis=res)

@app.route("/history")
def history():
    df = load_history()
    return render_template("history.html", records=df.to_dict("records") if not df.empty else [])

@app.route("/clear_history", methods=["POST"])
def clear_history_route():
    clear_history()
    return redirect(url_for("history"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)