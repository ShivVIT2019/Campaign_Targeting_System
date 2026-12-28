"""Ground-truth A/B lift evaluation on the held-out test set.

Reproduces the 2.93x figure cited in EVALUATION.md. Run from the project root.
"""
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split

df = pd.read_csv("ml/data/online_shoppers_intention.csv")
X = df.drop(columns=["Revenue"])
y = df["Revenue"].astype(int)
_, X_test, _, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

bundle = joblib.load("backend/model.joblib")
for c in bundle.get("cat_cols", []):
    if c in X_test.columns:
        X_test[c] = X_test[c].astype(str)

probs = bundle["model"].predict_proba(X_test)[:, 1]
ml_mask = probs >= 0.50
ml_contacted = int(ml_mask.sum())
ml_buyers = int(y_test.values[ml_mask].sum())

rng = np.random.RandomState(42)
rand_idx = rng.choice(len(X_test), size=ml_contacted, replace=False)
rand_buyers = int(y_test.values[rand_idx].sum())

ml_prec = ml_buyers / ml_contacted
rand_prec = rand_buyers / ml_contacted
lift = ml_prec / rand_prec

print(f"Held-out test rows: {len(X_test)}")
print(f"ML:     {ml_buyers}/{ml_contacted} = {ml_prec:.4f}")
print(f"Random: {rand_buyers}/{ml_contacted} = {rand_prec:.4f}")
print(f"Lift:   {lift:.2f}x")
