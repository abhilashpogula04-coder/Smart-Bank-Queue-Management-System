import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent / "wait_time_model.joblib"

def _build_training_data():
    # Synthetic training data only; do not use real customer personal data.
    rng = np.random.default_rng(42)
    service_code = rng.integers(0, 6, 1200)
    queue_position = rng.integers(1, 35, 1200)
    busy_level = rng.integers(1, 11, 1200)
    priority = rng.integers(0, 3, 1200)
    base = np.array([7, 6, 12, 5, 10, 8])[service_code]
    wait = base + queue_position * 4 + busy_level * 1.5 - priority * 2
    wait += rng.normal(0, 3, 1200)
    X = np.column_stack([service_code, queue_position, busy_level, priority])
    return X, np.maximum(wait, 2)

def train_model():
    X, y = _build_training_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=120, random_state=42)
    model.fit(X_train, y_train)
    mae = mean_absolute_error(y_test, model.predict(X_test))
    joblib.dump(model, MODEL_PATH)
    return model, mae

def load_model():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    model, _ = train_model()
    return model

def estimate_wait_minutes(service, position):
    services = ["Cash Deposit", "Cash Withdrawal", "Account Opening",
                "Passbook Update", "Loan Enquiry", "Other"]
    service_code = services.index(service) if service in services else 5
    # Default busy level is a synthetic mid-range assumption.
    features = np.array([[service_code, max(int(position), 1), 5, 0]])
    return max(1, round(float(load_model().predict(features)[0])))
