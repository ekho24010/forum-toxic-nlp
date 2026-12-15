"""Verifikasi toxic_model_js.json vs model pickle.
Replikasi sklearn TfidfVectorizer analyzer=char_wb, ngram 3-5:
- tiap kata dipad ' ' + kata + ' ', ambil substring 3-5
- tf = count, kalikan idf, lalu L2-normalisasi
- skor = sigmoid(intercept + dot(tfidf_norm, coef))
Hanya memakai 800 fitur top; jadi skor JS diharapkan searah (bukan identik) dengan pickle.
"""
import json, math, os
import joblib

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

with open("toxic_model_js.json") as f:
    js = json.load(f)
vocab = js["vocab"]; coef = js["coef"]; idf = js["idf"]; intercept = js["intercept"]
idx = {v: i for i, v in enumerate(vocab)}

def char_wb_ngrams(text):
    out = []
    for word in str(text).lower().split():
        padded = " " + word + " "
        for n in (3, 4, 5):
            for i in range(len(padded) - n + 1):
                out.append(padded[i:i+n])
    return out

def js_score(text):
    counts = {}
    for g in char_wb_ngrams(text):
        if g in idx:
            counts[idx[g]] = counts.get(idx[g], 0) + 1
    if not counts:
        return 0.0, 1 / (1 + math.exp(-intercept))
    vec = {i: c * idf[i] for i, c in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values()))
    s = intercept + sum((v / norm) * coef[i] for i, v in vec.items())
    return s, 1 / (1 + math.exp(-s))

pipe = joblib.load("model_toxic_full.pkl")
examples = [
    ("kamu bodoh banget tolol", 1),
    ("dasar bangsat jangan sok pintar", 1),
    ("kontol memek bangsat anjing", 1),
    ("terima kasih infonya sangat membantu", 0),
    ("selamat pagi semuanya", 0),
]
rows = []
agree = 0
for t, exp in examples:
    p_pickle = float(pipe.predict_proba([t])[0][1])
    s_js, p_js = js_score(t)
    lab_p = int(p_pickle >= 0.5); lab_j = int(p_js >= 0.5)
    ok = lab_p == lab_j
    agree += ok
    rows.append({"text": t, "expected": exp, "pickle_proba": round(p_pickle, 4), "pickle_pred": lab_p,
                 "js_proba": round(p_js, 4), "js_pred": lab_j, "agree": bool(ok)})
    print(f"pickle {'TOXIC' if lab_p else 'aman'} ({p_pickle:.2f}) | JS {'TOXIC' if lab_j else 'aman'} ({p_js:.2f}) | sama={ok} — {t}")
print(f"Kesepakatan arah prediksi JS vs pickle: {agree}/5")
with open("test_js_model.json", "w") as f:
    json.dump({"agreement": f"{agree}/5", "rows": rows}, f, indent=2, ensure_ascii=False)
