# 🏠 Indian Real Estate Prediction System
### Flask + ML + Firebase | Full-Stack Web Application

A complete Machine Learning-powered real estate web application built with **Python + Flask**, converted from Streamlit. Covers property price prediction, rent estimation, EMI calculation, and Buy vs Rent analysis — all in **₹ Indian Rupee format**.

---

## 📁 Project Structure

```
real_estate_flask/
├── app.py                   # Flask backend — all routes & ML prediction logic
├── utils.py                 # INR formatter, EMI calculator, SQLite history
├── firebase_config.py       # Firebase Admin SDK integration
├── train_model.py           # ML training pipeline (run once)
├── train_model.ipynb        # Same training pipeline as Jupyter Notebook
├── requirements.txt         # Python dependencies
├── .gitignore
│
├── model/
│   ├── price_model.pkl      # Trained price prediction model (auto-generated)
│   └── rent_model.pkl       # Trained rent prediction model (auto-generated)
│
├── data/
│   ├── price_data.csv       # Synthetic price dataset — 5,000 rows (auto-generated)
│   ├── rent_data.csv        # Synthetic rent dataset — 5,000 rows (auto-generated)
│   └── history.db           # SQLite prediction history (auto-generated)
│
├── templates/
│   ├── index.html           # Home / landing page
│   ├── predict.html         # Price + Rent prediction form (tab-based)
│   ├── result.html          # Prediction output page
│   ├── emi.html             # EMI calculator page
│   ├── buyvrent.html        # Buy vs Rent analysis page
│   └── history.html         # Prediction history table
│
└── static/
    ├── css/style.css        # Premium dark glassmorphism UI
    └── js/script.js         # Tab switching, loader, form validation
```

---

## ⚙️ Setup & Installation

### 1. Extract the project
```bash
unzip real_estate_flask.zip
cd real_estate_flask
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Train the ML models *(run once)*
```bash
python train_model.py
```
> This generates `data/price_data.csv`, `data/rent_data.csv`, `model/price_model.pkl`, and `model/rent_model.pkl` using your local scikit-learn version — preventing pickle compatibility errors.

**OR use the Jupyter Notebook version:**
```bash
jupyter notebook train_model.ipynb
# Then: Kernel → Restart & Run All
```

### 5. Start the Flask app
```bash
python app.py
```
Open your browser at **http://localhost:5000**

---

## 🌟 Features

### 💰 1. Property Price Prediction
- **Inputs:** Area, Bedrooms, Bathrooms, Location (30 cities), Parking, Furnishing, Property Type
- **Output:** Estimated price in ₹ with Lakhs/Crores display
- **Shows:** Price per sq ft, Model R² score

### 🏘 2. Monthly Rent Prediction
- **Inputs:** All price inputs + Floor number + Property Age
- **Output:** Monthly rent in ₹ + Annual rent
- **Shows:** Rent per sq ft, Model R² score

### 🧮 3. EMI Calculator
- **Formula:** `EMI = [P × R × (1+R)^N] / [(1+R)^N – 1]`
- **Output:** Monthly EMI, Total Payment, Total Interest
- **Includes:** 12-month amortization table

### ⚖️ 4. Buy vs Rent Analysis
- **Computes:** Price/sqft, Rent/sqft, Rental Yield %
- **Recommends:** Better to Buy or Better to Rent
- **Logic:** Rental yield > 3% → Rent | < 3% → Buy

### 📋 5. Prediction History
- Stores all predictions in **SQLite** (`data/history.db`)
- Displays history table with timestamps
- Clear history button

---

## 🗺️ Flask Routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Home / landing page |
| `/predict` | GET | Show prediction form |
| `/predict` | POST | Run ML model → redirect to result |
| `/result` | GET | Show prediction output |
| `/emi` | GET / POST | EMI calculator |
| `/buyvrent` | GET / POST | Buy vs Rent analysis |
| `/history` | GET | Prediction history table |
| `/clear_history` | POST | Delete all history records |

---

## 🔥 Firebase Setup (Optional)

Firebase is **optional** — the app works fully without it. When configured, every prediction is also saved to Firestore in the cloud.

### Step-by-step:

1. Go to [https://console.firebase.google.com](https://console.firebase.google.com)
2. Click **"Add project"** → enter a name → Create
3. In the left panel: **Project Settings → Service Accounts**
4. Click **"Generate new private key"** → confirm → a JSON file downloads
5. Rename the downloaded file to `serviceAccountKey.json`
6. Place it in the **project root** (same folder as `app.py`)
7. Install the Firebase SDK (already in requirements.txt):
   ```bash
   pip install firebase-admin
   ```
8. Run the app — Firebase connects automatically on startup

> ⚠️ **Never commit `serviceAccountKey.json` to GitHub.** It is already in `.gitignore`.

### Firestore Collections Created

| Collection | Stores |
|---|---|
| `price_predictions` | Input fields + predicted price + timestamp |
| `rent_predictions` | Input fields + predicted rent + timestamp |

---

## 🤖 Machine Learning

### Models Trained
| Model | Used For |
|---|---|
| Linear Regression | Baseline |
| Random Forest | Ensemble |
| **Gradient Boosting** | **Best performer (auto-selected)** |

The best model by R² score is automatically selected and saved.

### Features Used

**Price model:** `area`, `bedrooms`, `bathrooms`, `location`, `furnishing`, `property_type`, `parking`

**Rent model:** `area`, `bedrooms`, `bathrooms`, `location`, `furnishing`, `property_type`, `parking`, `floor`, `age`

### Typical Performance
| Target | Model | R² Score |
|---|---|---|
| Price | Gradient Boosting | ~0.89 |
| Rent | Gradient Boosting | ~0.84 |

---

## 🏙️ Supported Cities (30)

Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Kolkata, Pune, Ahmedabad, Jaipur, Surat, Lucknow, Kanpur, Nagpur, Indore, Thane, Bhopal, Visakhapatnam, Patna, Vadodara, Ghaziabad, Noida, Gurugram, Faridabad, Meerut, Coimbatore, Kochi, Chandigarh, Agra, Varanasi, Nashik

---

## 💰 INR Format Examples

| Raw Value | Formatted |
|---|---|
| 550000 | ₹5,50,000 (5.50 L) |
| 2550000 | ₹25,50,000 (25.50 L) |
| 15000000 | ₹1,50,00,000 (1.50 Cr) |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Flask (Python) |
| Frontend | HTML5, CSS3, JavaScript |
| ML Models | scikit-learn |
| Data Processing | pandas, numpy |
| Local Storage | SQLite (via Python sqlite3) |
| Cloud Storage | Firebase Firestore (optional) |
| Serialisation | pickle |
| Fonts | Google Fonts (Playfair Display + DM Sans) |

---

## 🐛 Troubleshooting

### `ModuleNotFoundError: No module named 'flask'`
Make sure your virtual environment is activated:
```bash
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

### Models not found / `⚠️ Models not loaded`
Run the training script first:
```bash
python train_model.py
```

### `NotImplementedError` on model load
The `.pkl` files were built on a different scikit-learn version. Fix: delete old `.pkl` files and retrain:
```bash
python train_model.py
```

### Port 5000 already in use
```bash
# Run on a different port
python app.py --port 5001

# OR edit the last line in app.py:
app.run(debug=True, port=5001)
```

### Firebase not connecting
- Make sure `serviceAccountKey.json` is in the project root
- Make sure `firebase-admin` is installed: `pip install firebase-admin`
- The app works fine without Firebase — it just skips cloud saving

---

## 📄 License

This project is for educational and academic demonstration purposes (TYIT Mini Project).

## 🚀 Live Project
👉 Click here to view: https://realestateiq.onrender.com 
