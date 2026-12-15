"""Retrain full Netifier: TF-IDF char_wb 3-5 + Logistic Regression.
Sumber: github ahmadizzan/netifier data/processed/train.csv + test.csv
Output: model_toxic_full.pkl, metrics_full.json, toxic_model_js.json, toxic_keywords.json
Jalankan dari ~/workspace/project-nlp dengan venv python.
"""
import json, os, re
import numpy as np
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

URLS = [
    "https://raw.githubusercontent.com/ahmadizzan/netifier/master/data/processed/train.csv",
    "https://raw.githubusercontent.com/ahmadizzan/netifier/master/data/processed/test.csv",
]
frames = []
for u in URLS:
    df = pd.read_csv(u)
    print(u, df.shape, list(df.columns))
    frames.append(df)
df = pd.concat(frames, ignore_index=True)
print("gabung:", df.shape)

# Kolom asli: original_text, text, pornografi, sara, radikalisme, pencemaran_nama_baik
label_cols = [c for c in ["pornografi", "sara", "radikalisme", "pencemaran_nama_baik"] if c in df.columns]
print("label_cols:", label_cols)
for c in label_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
df["label"] = (df[label_cols].sum(axis=1) > 0).astype(int)
df["category"] = df.apply(lambda r: ";".join([c for c in label_cols if r[c] == 1]) or "non_toxic", axis=1)
df["text"] = df["text"].astype(str).str.strip()
n0 = len(df)
df = df[df["text"].str.len() >= 3].copy()
print(f"buang teks kosong/<3: {n0-len(df)}")
n1 = len(df)
df["_text_lower"] = df["text"].str.lower()
df = df.drop_duplicates(subset=["_text_lower"]).drop(columns=["_text_lower"]).copy()
print(f"buang duplikat case-insensitive: {n1-len(df)}")
print(f"setelah cleaning: {len(df)} (toxic {(df.label==1).sum()}, non-toxic {(df.label==0).sum()})")
df.to_csv("netifier_full_clean.csv", index=False)

# Buang outlier >2000 karakter seperti baseline
n2 = len(df)
df2 = df[df["text"].str.len() <= 2000].reset_index(drop=True)
print(f"buang outlier >2000 karakter: {n2-len(df2)} -> dipakai {len(df2)}")

train, test = train_test_split(df2, test_size=0.2, random_state=42, stratify=df2["label"])
pipe = Pipeline([
    ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000)),
    ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
])
pipe.fit(train["text"], train["label"])
pred = pipe.predict(test["text"])
proba = pipe.predict_proba(test["text"])[:, 1]
metrics = {
    "n_total_clean": int(len(df)),
    "n_used": int(len(df2)),
    "n_outlier_removed": int(n2 - len(df2)),
    "label_dist_used": {"toxic": int((df2.label == 1).sum()), "non_toxic": int((df2.label == 0).sum())},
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
joblib.dump(pipe, "model_toxic_full.pkl")
with open("metrics_full.json", "w") as f:
    json.dump(metrics, f, indent=2)

# Uji 5 contoh
examples = [
    ("kamu bodoh banget tolol", 1),
    ("dasar bangsat jangan sok pintar", 1),
    ("kontol memek bangsat anjing", 1),
    ("terima kasih infonya sangat membantu", 0),
    ("selamat pagi semuanya", 0),
]
results = []
for t, exp in examples:
    p = float(pipe.predict_proba([t])[0][1])
    lab = int(p >= 0.5)
    results.append({"text": t, "expected": exp, "pred": lab, "proba_toxic": round(p, 4)})
    print(f"{'TOXIC' if lab else 'aman'} ({p:.2f}) exp={exp} — {t}")
with open("test_examples_full.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# Export JS: top 800 fitur by |coef|
tfidf = pipe.named_steps["tfidf"]
clf = pipe.named_steps["clf"]
vocab = np.array(tfidf.get_feature_names_out())
coef = clf.coef_[0]
idf = tfidf.idf_
idx = np.argsort(np.abs(coef))[::-1][:800]
idx = np.sort(idx)  # keep stable order by vocab index for determinism; coef/idf aligned
js = {
    "vocab": vocab[idx].tolist(),
    "coef": [float(x) for x in coef[idx]],
    "idf": [float(x) for x in idf[idx]],
    "intercept": float(clf.intercept_[0]),
    "n_features_total": int(len(vocab)),
    "note": "Top 800 char_wb 3-5 features by |coef| from full Netifier model. Score = sigmoid(intercept + sum(tf*idf*coef)) with tf = count/len(text chars ngrams) approx; JS test script uses raw count * idf, L2-normalised like sklearn TF-IDF.",
}
with open("toxic_model_js.json", "w") as f:
    json.dump(js, f, ensure_ascii=False)
print(f"toxic_model_js.json: {len(js['vocab'])} fitur, intercept {js['intercept']:.4f}")

# 100 kata toxic paling kuat (word-level): hitung dari data toxic vs non-toxic
from collections import Counter
def words(s):
    return re.findall(r"[a-z]+", str(s).lower())
toxic_words = Counter()
clean_words = Counter()
for _, r in df2.iterrows():
    c = Counter(words(r["text"]))
    if r["label"] == 1:
        toxic_words.update(c)
    else:
        clean_words.update(c)
scored = []
for w, ct in toxic_words.items():
    if len(w) < 3 or ct < 5:
        continue
    cc = clean_words.get(w, 0)
    score = ct / (cc + 1)
    scored.append((w, ct, cc, round(float(score), 3)))
scored.sort(key=lambda x: (x[3], x[1]), reverse=True)
keywords = [{"word": w, "toxic_count": ct, "clean_count": cc, "ratio": s} for w, ct, cc, s in scored[:100]]
with open("toxic_keywords.json", "w") as f:
    json.dump(keywords, f, indent=2, ensure_ascii=False)
print("toxic_keywords top 10:", keywords[:10])
print("SELESAI train_full")
