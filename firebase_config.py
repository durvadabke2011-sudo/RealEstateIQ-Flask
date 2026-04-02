import os

try:
    import firebase_admin
    from firebase_admin import credentials, firestore

    cred_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")

    if not firebase_admin._apps:
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    print("[Firebase] Connected!")

except ModuleNotFoundError:
    print("[Firebase] Install firebase-admin: pip install firebase-admin")
    db = None

except Exception as e:
    print(f"[Firebase] Failed: {e}")
    db = None


def save_to_firebase(collection, data):
    if db is None:
        return
    try:
        db.collection(collection).add(data)
    except Exception as e:
        print(f"[Firebase] Save failed: {e}")