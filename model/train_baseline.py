"""Baseline TF-IDF (char_wb 3-5) + Logistic Regression untuk toxic comment Netifier.
Jalankan: ~/workspace/project-nlp/venv/bin/python train_baseline.py
Output: model_toxic.pkl, metrics.json (dicetak juga ke console).
"""
import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
import joblib

df = pd.read_csv("toxic_1000_netifier.csv")
# Buang outlier artikel 12.699 karakter agar tidak mendominasi TF-IDF
df = df[df["text"].str.len() <= 2000].reset_index(drop=True)
print(f"Data dipakai: {len(df)} baris (label 1: {(df.label==1).sum()}, label 0: {(df.label==0).sum()})")

train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["label"])
pipe = Pipeline([
    ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000)),
    ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
])
pipe.fit(train["text"], train["label"])
pred = pipe.predict(test["text"])
proba = pipe.predict_proba(test["text"])[:, 1]

metrics = {
    "n_train": int(len(train)),
    "n_test": int(len(test)),
    "accuracy": round(float(accuracy_score(test["label"], pred)), 4),
    "f1_macro": round(float(f1_score(test["label"], pred, average="macro")), 4),
    "precision_macro": round(float(precision_score(test["label"], pred, average="macro", zero_division=0)), 4),
    "recall_macro": round(float(recall_score(test["label"], pred, average="macro", zero_division=0)), 4),
    "auc_roc": round(float(roc_auc_score(test["label"], proba)), 4),
    "confusion_matrix": confusion_matrix(test["label"], pred).tolist(),
}
print(json.dumps(metrics, indent=2))
print(classification_report(test["label"], pred, target_names=["non-toxic", "toxic"]))
joblib.dump(pipe, "model_toxic.pkl")
with open("metrics.json", "w") as f:
    json.dump(metrics, f, indent=2)
print("Tersimpan: model_toxic.pkl, metrics.json")

# Uji cepat 4 kalimat
for t in ["kamu bodoh banget tolol", "terima kasih infonya sangat membantu",
          "dasar bangsat jangan sok pintar", "selamat pagi semuanya"]:
    p = pipe.predict([t])[0]
    print(f"{'TOXIC' if p else 'aman'} ({pipe.predict_proba([t])[0][1]:.2f}) — {t}")
