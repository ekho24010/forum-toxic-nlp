# Forum Toxic NLP

Forum deteksi toxic comment berbahasa Indonesia — aplikasi Android (Capacitor) dengan model TF-IDF + Logistic Regression, bot auto-komen, dan database Supabase.

## Hasil model

- Dataset: Netifier (SEACrowd/netifier) — 6.916 baris setelah pembersihan (toxic 3.837, non-toxic 3.079)
- Model penuh: akurasi **0,80**, F1-macro **0,80**, AUC-ROC **0,88** (latih 5.532 / uji 1.384)
- Baseline 1.000 baris: akurasi 0,78, F1-macro 0,78, AUC-ROC 0,85
- Model JS di `app/www/toxic_model_js.json` (800 fitur teratas) — dipakai langsung di browser/aplikasi

## Isi repo

- `app/www/index.html` — aplikasi forum (single-file, deteksi toxic di JS, bot auto-komen)
- `app/www/logo-f.svg` — logo huruf F sambung
- `app/www/toxic_model_js.json` — model JS (TF-IDF char 3-5 + Logistic Regression)
- `app/www/bot_comments.json` — 200 komentar bot simulasi (dari SEACrowd/id_abusive_news_comment, bukan data latih)
- `app/www/config.example.js` — contoh config, salin jadi `config.js` dan isi anon key Supabase
- `app/capacitor.config.json`, `app/package.json`, `app/BUILD-NOTES.md` — build APK Android
- `sql/forum_supabase_schema.sql` — skema tabel `forum_posts` dan `forum_comments` + RLS (jalankan di Supabase SQL Editor)
- `model/train_full.py`, `model/train_baseline.py`, `model/metrics_full.json`, `model/metrics.json` — training
- `model/bot.py` — prototipe bot Telegram (`/toxic <teks>`, butuh token dari @BotFather)
- `data/toxic_1000_netifier.csv` — 1.000 baris seimbang untuk baseline

## Cara pakai

1. Buat project Supabase, jalankan `sql/forum_supabase_schema.sql` di SQL Editor.
2. Di `app/www/`, salin `config.example.js` jadi `config.js` dan isi `SUPABASE_URL` serta anon key (publishable key) project Supabase kamu. Jangan pakai service_role / secret key di aplikasi klien.
3. Build APK: `npm install`, `npx cap sync android`, lalu `gradle clean assembleDebug` di `app/android/` (lihat `app/BUILD-NOTES.md`).

## Aturan aplikasi

- Toxic tidak di-blur — hanya tampil label TOXIC dan skor toxic-nya.
- Bot hanya berkomentar, tidak membuat post. Bot membalas setiap post baru, 1 komentar per post, dan memilih komentar yang paling sesuai dengan isi post.
- Hapus / pulihkan item toxic hanya dari menu Admin.
