# Forum Toxic — Build APK Android (Capacitor)

Terakhir diperbarui: 15 Des 2026. Proyek: `~/workspace/forum-apk/`

## STATUS: bot membalas TERUS-MENERUS + pencocokan komentar PER KALIMAT (15 Des 2026)

- Anon key tetap tertanam di `www/config.js` (tidak diubah, nilainya tidak ditulis di dokumen ini).

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi bot terus-menerus + per kalimat)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.062.881 byte (~3,9 MB)
- **SHA-256:** `2cece24e288a55cc10bdb967ad53104662060e099c10b7b12d34ef9c03bb62d7`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 0d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — **Verification succesful**
- **Izin di APK:** `android.permission.INTERNET` + izin internal Capacitor
- **Isi APK:** 446 file, 9.577.270 byte uncompressed; `assets/public/index.html` 29.723 byte (md5 `d0d13fa48d41b1a2da9426d019f8f088`, sama persis www = Android = APK); `assets/public/config.js` 627 byte (md5 `afa365ec3eafb771f12c1cb4ef98687e`, sama seperti build sebelumnya, key tidak berubah); `assets/public/logo-f.svg`, `toxic_model_js.json`, `bot_comments.json` lengkap; grep di index.html dalam APK: `splitSentences` 3x, `preferredSentence` 6x, `sentenceIdxByPost` 3x, `botRoundRobinIdx` 5x, `allBotPosts` 3x, "Hapus Postingan" 3x, "Hapus Komentar" 2x, `safeRender` 11x, `BOT_REPLIED_STORE` 0x, `hasBotComment` 0x
- **Sintaks JS:** `node --check` lolos untuk script inline dalam APK (25.018 byte) dan `config.js`

## Perilaku bot baru (klarifikasi pengguna 15 Des 2026 08:47 WIB)

- **Bot membalas TERUS-MENERUS, bukan 1x per post.** Selama Auto-komen ON, setiap postingan dibalas bot berulang-ulang tanpa henti. Satu-satunya cara menghentikan bot adalah admin menekan tombol Auto-komen: OFF di Admin — saat OFF, polling berhenti dan tidak ada balasan baru sama sekali. Saat dinyalakan lagi (ON), bot langsung lanjut membalas.
- **Cara kerja (round-robin):** tiap tick polling 5 detik bot membalas SATU postingan, giliran berputar antar post (`botRoundRobinIdx`), supaya Supabase tidak dibanjiri puluhan komentar dalam satu tick. Balasan pertama untuk post baru tetap memakai jeda `botDelay` yang dipilih admin (2/5 detik, via `scheduleBotReply`). Semua balasan tetap lewat antrean berurutan `botQueue`, `safeRender()`, dan `startBotPolling()` di awal `loadAll` dipertahankan.
- **Penghalang 1x per post DIHAPUS:** `hasBotComment()` dan `BOT_REPLIED_STORE` (`forum.bot_replied.v1`) beserta `loadReplied()`/`saveReplied()` dan `unrepliedPosts()` sudah tidak ada di kode (grep 0x di APK). Penggantinya `allBotPosts()` — semua postingan bukan bot adalah target balasan. Tombol "Minta bot komen" kini selalu tampil di tiap post (tidak lagi disembunyikan untuk post yang sudah dibalas bot). Di kartu Bot Admin ada penjelasan mode: "bot membalas setiap postingan terus-menerus selama Auto-komen ON", dan `#botLog` mencatat saat bot dimatikan/dinyalakan.
- **Tiap balasan memakai komentar yang berbeda / relevan:** `pickBotComment` memakai `lastPickByPost` (komentar terakhir per post) sebagai pengecualian, jadi balasan berurutan untuk post yang sama tidak mengulang komentar yang sama bila ada pilihan lain.

## Pencocokan komentar bot PER KALIMAT (permintaan pengguna 15 Des 2026 08:49 WIB)

- Isi post (judul + body) dipecah jadi kalimat-kalimat oleh `splitSentences()` (pisah titik / tanda seru / tanda tanya / baris baru). Tiap kalimat diambil kata kuncinya sendiri (huruf kecil, buang tanda baca, kata minimal 3 huruf, buang stopword Indonesia yang sudah ada).
- Untuk tiap komentar bot di `bot_comments.json`, skor dihitung PER KALIMAT (jumlah kata kunci kalimat itu yang muncul di komentar, bobot kata panjang >=8 huruf = 3, >=5 huruf = 2, sisanya 1, seperti sebelumnya). **Skor total komentar = skor kalimat TERBAIK-nya + 1 poin bonus per kalimat lain yang juga cocok.** Jadi komentar yang cocok KUAT dengan satu kalimat spesifik menang atas komentar yang cuma cocok samar-samar dengan keseluruhan post.
- **Giliran kalimat pada balasan berulang:** karena bot kini membalas terus-menerus, tiap balasan memakai kalimat berikutnya yang belum dibalas (`sentenceIdxByPost`, berputar bila kalimat habis) — balasan ke-1 cocok dengan kalimat 1, balasan ke-2 cocok dengan kalimat 2, dst. Bila kalimat yang sedang jadi giliran tidak punya komentar yang cocok, bot jatuh kembali ke skor global per kalimat. Bila tidak ada kata kunci yang cocok di kalimat mana pun, baru fallback ke komentar berikutnya secara berurutan (`botIndex`) seperti sebelumnya.
- Komentar yang dipilih tetap dicek model toxic seperti biasa dan skornya tetap ditampilkan.

## Hasil uji Node (harness, inline JS asli + Supabase palsu)

- **Per kalimat** (`/tmp/test_bot_sentence.js`): post 2 kalimat — kalimat 1 tentang KPAI/survey, kalimat 2 tentang Jokowi/politik. **ALL PASS** — balasan ke-1 topik KPAI ("pertanyaannya KPAI MELAKUKAN SURVEY NGGAK…"), balasan ke-2 topik Jokowi, balasan berurutan bergantian KPAI -> Jokowi -> KPAI -> Jokowi -> KPAI -> Jokowi (total 6 balasan), kedua topik muncul; OFF: total tetap 6 setelah 3 tick + 3 detik; ON lagi: total naik jadi 7.
- **Terus-menerus / regresi** (`/tmp/test_bot_continuous.js`): **ALL PASS** — 2 post, setelah balasan pertama masing-masing 1 balasan bot, setelah 6 tick polling masing-masing 4 balasan bot (total 8), tidak ada 2 balasan berurutan yang teksnya sama di post yang sama; OFF: total tetap 8; ON lagi: total naik jadi 9.

## Cara uji di tablet

1. Instal APK baru ini (timpa yang lama).
2. Bot terus-menerus: buat post 1 — bot membalas, lalu TERUS membalas lagi tiap beberapa detik selama Auto-komen ON (lihat jumlah komentar bot di post itu terus bertambah). Buat post 2 — bot membalas post 1 dan post 2 bergiliran.
3. Matikan bot: tab Admin → tekan tombol Auto-komen sampai jadi OFF — balasan bot berhenti total (tidak ada komentar bot baru). Nyalakan lagi (ON) — balasan bot lanjut lagi.
4. Per kalimat: buat post 2 kalimat dengan topik berbeda (misal kalimat 1 tentang KPAI/survey, kalimat 2 tentang Jokowi/politik) — balasan pertama harus menyebut topik kalimat 1, balasan berikutnya berganti ke topik kalimat 2, lalu berputar lagi.
5. Hapus Postingan / Hapus Komentar di Admin dan Antrean Admin toxic tetap seperti sebelumnya.

## GitHub

- Aturan pengguna 15 Des 2026 08:27 WIB: repo `ekho24010/forum-toxic-nlp` SELALU di-update dengan kode terbaru setiap ada perubahan, setelah rebuild APK selesai.
- Staging sudah diperbarui di `~/workspace/forum-toxic-nlp/` (`app/www/index.html` + `app/BUILD-NOTES.md` versi baru; `config.js` berisi key asli TIDAK ikut — hanya `config.example.js`). **Push snapshot ke GitHub masih harus dijalankan (oleh parent agent)** — belum di-push dari sesi ini.

# Forum Toxic — Build APK Android (Capacitor)

Terakhir diperbarui: 15 Des 2026. Proyek: `~/workspace/forum-apk/`

## STATUS: perbaikan bot "hanya komen sekali" + menu Hapus Postingan / Hapus Komentar (15 Des 2026)

- Anon key tetap tertanam di `www/config.js` (tidak diubah, nilainya tidak ditulis di dokumen ini).

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi perbaikan bot + menu hapus)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.061.899 byte (~3,9 MB)
- **SHA-256:** `efdd5492bc4bc18a035fce725dcd84a5b2808fdbf18d64287008117f29edf0ea`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 14d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — **Verification succesful**
- **Izin di APK:** `android.permission.INTERNET` + izin internal Capacitor
- **Isi APK:** 446 file, 9.575.186 byte uncompressed; `assets/public/index.html` 27.665 byte (md5 `c67010d8ddeb8f3eaa06a8abb58a294f`, sama persis www = Android = APK); `assets/public/config.js` 627 byte (key tidak berubah); `assets/public/logo-f.svg`, `toxic_model_js.json`, `bot_comments.json` lengkap; grep di index.html dalam APK: "Hapus Postingan" 3x, "Hapus Komentar" 2x, `toggleDelList` 3x, `renderAdminDeleteLists` 3x, `confirmDeletePost` 2x, `confirmDeleteComment` 2x, `botQueue` 5x, `safeRender` 11x, `startBotPolling` 4x, `pollBotReplies` 3x; nama lama "Semua Post — Hapus Post" / "Semua Komentar — Hapus Komentar" 0x
- **Sintaks JS:** `node --check` lolos untuk script inline (23.085 byte) dan `config.js`

## Akar masalah bot "hanya komen sekali" (laporan pengguna 15 Des 2026 08:19 WIB)

- Dicek dulu data nyata Supabase: hanya ada 1 post ("Kenapa korupsi merajalela?", 08:16 WIB) dan 1 komentar bot 3 detik kemudian — balasan pertama memang jalan. APK lama juga diverifikasi berisi kode polling (`setInterval(pollBotReplies, 5000)` ada di dalam APK, md5 www = APK).
- Uji happy path dengan harness Node (inline JS asli + Supabase palsu in-memory): **LOLOS 6/6** — 5 post berurutan masing-masing dibalas bot 1x, lalu reload + post ke-6 juga dibalas, tanpa duplikat. Jadi logika balasannya sendiri tidak salah di jalur normal; model JS juga dicek konsisten (vocab/coef/idf masing-masing 800, tanpa NaN).
- Akar masalah yang ditemukan: **semua pemicu bot digantung pada `render()` yang harus berhasil dulu** — (1) `loadAll`: `render()` → `maybeAutoReplyOnLoad()` → `startBotPolling()`, jadi satu kegagalan render saat muat membuat polling tidak pernah jalan; (2) `checkAndPost`: `render()` → `scheduleBotReply()`, jadi kegagalan render menelan pemicu bot untuk post itu; (3) `pollBotReplies`: refetch → `render()` → hitung post tanpa balasan → loop balasan, jadi kegagalan render menggugurkan satu tick polling sebelum ada balasan. Satu kegagalan tampil saja cukup membuat bot diam setelah balasan pertama.
- Dibuktikan dengan fault injection pada kode lama (harness `/tmp/test_bot5_faults.js`, setter `innerHTML` #posts dibuat melempar setelah 3x): kode lama menghasilkan balasan **[1,0,0]** lalu `loadAll` ikut crash saat reload sehingga polling mati — persis laporan pengguna. Variabel lain diuji dan BUKAN penyebab: insert komentar dengan representasi kosong (`POST` balik `[]`) tetap lolos 4/4 di kode lama.
- Dua kerapuhan lain: `botLog()` menulis ke elemen `#botLog` yang TIDAK ADA di HTML (dihapus saat bersih-bersih v3), jadi semua error bot tidak terlihat pengguna; dan dua balasan bot yang berjalan bersamaan bisa saling menimpa `BOT_REPLIED_STORE` / `BOT_USED_STORE` (read-modify-write).

## Perbaikan bot (revisi ini)

- **`safeRender()`**: semua pemanggil `render()` kini memakai `safeRender()` — kegagalan tampil ditangkap, dicatat ke status bot, dan tidak menggagalkan apa pun.
- **`loadAll`**: `startBotPolling()` dipanggil PALING AWAL, sebelum muat data dan sebelum render, jadi polling jalan apa pun yang terjadi; muat post dan komentar masing-masing dengan try sendiri (gagal satu sisi tidak membuang data sisi lain); tidak ada lagi `alert()` yang memblokir JS saat muat gagal — diganti status bot yang terlihat.
- **`checkAndPost`**: `scheduleBotReply()` dipanggil SEBELUM render, jadi pemicu bot tidak bisa ditelan kegagalan render.
- **`pollBotReplies`**: refetch + render dibungkus try sendiri; loop tetap memproses SEMUA post tanpa balasan dari data di memori walau refetch/render gagal; tiap balasan dibungkus try sendiri supaya satu post yang gagal tidak menghentikan post berikutnya.
- **Antrean bot (`botQueue`)**: semua balasan bot (`botReplyToPost`) kini lewat satu promise chain berurutan — timer 2 detik, polling 5 detik, dan tombol manual tidak lagi berjalan bersamaan. Setelah insert berhasil, komentar diambil ulang dari server (best-effort) supaya state memakai baris asli walau PostgREST tidak mengembalikan representasi insert.
- **Status bot terlihat**: elemen `#botLog` kini ADA di kartu Bot Auto-Komen (Admin) — menampilkan jam + aksi bot terakhir ("Bot membalas post … — total balasan bot: N") dan pesan error terakhir, bukan lagi diam.

## Menu hapus baru di Admin (permintaan pengguna 15 Des 2026 08:26 WIB)

- Di tab Admin, di bawah Antrean Admin, ada kartu baru **"Hapus Postingan & Komentar"** dengan 2 tombol: **Hapus Postingan** dan **Hapus Komentar**. Nama menunya persis itu — tidak ada lagi nama panjang "Semua Post — Hapus Post" / "Semua Komentar — Hapus Komentar".
- **Hapus Postingan**: menekan tombol membuka/menutup daftar SEMUA postingan (terbaru dulu, tiap item judul + penulis + skor toxic) dengan tombol Hapus per postingan. Konfirmasi dulu ("Hapus postingan ini? Komentar di postingan ini ikut terhapus."), lalu DELETE `/rest/v1/forum_posts?id=eq.<id>` bila online (komentar ikut terhapus via cascade server) atau hapus lokal bila offline. Daftar langsung ter-refresh.
- **Hapus Komentar**: menekan tombol membuka/menutup daftar SEMUA komentar (terbaru dulu, tiap item teks + penulis + nama post-nya + skor toxic) dengan tombol Hapus per komentar. Konfirmasi dulu (dengan cuplikan 80 karakter), lalu DELETE `/rest/v1/forum_comments?id=eq.<id>` bila online atau hapus lokal bila offline. Daftar langsung ter-refresh.
- Menu ini hanya ada di Admin, bukan di Forum utama. Antrean Admin toxic dengan Hapus / Pulihkan tetap dipertahankan. Daftar hapus ikut ter-refresh tiap `render()` selama menunya terbuka.

## Hasil uji Node (harness, inline JS asli + Supabase palsu in-memory)

- **Happy path** (`/tmp/test_bot5.js`): **PASS 6/6** — 5 post berurutan masing-masing 1 balasan bot, reload, post ke-6 dibalas, post 1–5 tidak dibalas lagi. Tanpa duplikat.
- **Tanpa fault + uji menu hapus** (`/tmp/test_bot5_faults.js`): **PASS 4/4** balasan bot; daftar Hapus Postingan menampilkan 4 item; setelah Hapus Postingan, post hilang DAN komentarnya ikut hilang (cascade); daftar Hapus Komentar menampilkan 3 item; setelah Hapus Komentar, komentar hilang, post-nya tetap ada.
- **Fault render** (`FAULT_RENDER_AFTER=3`, kode lama menghasilkan [1,0,0] + crash): kode baru **PASS [1,1,1,1]** — bot tetap membalas semua post walau render gagal terus-menerus.
- **Fault representasi kosong** (`FAULT_EMPTY_REPR=1`, insert komentar balik `[]`): kode baru **PASS [1,1,1,1]** + uji menu hapus lolos.

## Cara uji di tablet

1. Instal APK baru ini (timpa yang lama).
2. Bot: buat post 1, tunggu 2–3 detik — bot membalas. Buat post 2 dan post 3 — bot membalas masing-masing. Tutup lalu buka lagi aplikasi, buat post 4 — bot tetap membalas; post lama tidak dibalas 2x. Lihat baris status di kartu Bot Auto-Komen (Admin) bila bot gagal — pesannya tampil di sana.
3. Hapus Postingan: tab Admin → tekan **Hapus Postingan** → daftar semua postingan muncul → Hapus di satu postingan → konfirmasi → postingan dan komentarnya hilang.
4. Hapus Komentar: tab Admin → tekan **Hapus Komentar** → daftar semua komentar muncul → Hapus di satu komentar → konfirmasi → komentar hilang, postingannya tetap ada.
5. Antrean Admin toxic (Hapus / Pulihkan) tetap ada dan tetap jalan.

## GitHub

- Aturan pengguna 15 Des 2026 08:27 WIB: repo `ekho24010/forum-toxic-nlp` SELALU di-update dengan kode terbaru setiap ada perubahan, setelah rebuild APK selesai.
- Staging sudah diperbarui di `~/workspace/forum-toxic-nlp/` (`app/www/index.html` + `app/BUILD-NOTES.md` versi baru). **Push snapshot ke GitHub masih harus dijalankan (oleh parent agent)** — belum di-push dari sesi ini.

## STATUS: hapus Admin + komen bot sesuai isi post (15 Des 2026)

- Anon key tetap tertanam di `www/config.js` (tidak diubah, nilainya tidak ditulis di dokumen ini).

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi hapus Admin + bot relevan)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.060.677 byte (~3,9 MB)
- **SHA-256:** `a6e82b961c67079ed821677f5f93b8f9f3a8561d17cdc9f26bb888f2cb7f2fa8`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 0d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 (JAR) true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — Verification succesful
- **Izin di APK:** `android.permission.INTERNET` + `id.forum.nlp.app.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (internal Capacitor)
- **Isi APK:** 446 file, 9.572.709 byte uncompressed; `assets/public/index.html` 25.188 byte (md5 `96eadcb8cff840fc72c94277e70367e3`, sama persis www = Android = APK); `assets/public/config.js` 627 byte (md5 `afa365ec3eafb771f12c1cb4ef98687e`, sama persis www = APK, key tidak berubah); `assets/public/logo-f.svg` 496 byte; `assets/public/toxic_model_js.json` 38.347 byte; `assets/public/bot_comments.json` 40.203 byte; grep di index.html dalam APK: "Semua Post" 1x, "Semua Komentar" 1x, "Hapus Post" 2x, "Hapus Komentar" 2x, `pickBotComment` 2x, `tokenizeKeywords` 3x, `BOT_USED_STORE` 3x, Auto-komen 5x, `BotSimulasi` 7x

## Fitur baru revisi ini

### Hapus post / komentar di Admin (permintaan 15 Des 2026 08:07 WIB)

- Di Admin, di bawah Antrean Admin yang sudah ada, ada 2 daftar baru:
  - **Semua Post — Hapus Post:** daftar SEMUA post (bukan hanya toxic), terbaru dulu, tiap item tampil judul, penulis, tanggal, skor toxic, dan cuplikan isi, dengan tombol **Hapus Post**.
  - **Semua Komentar — Hapus Komentar:** daftar SEMUA komentar (bukan hanya toxic), terbaru dulu, tiap item tampil teks, penulis, post-nya, tanggal, dan skor toxic, dengan tombol **Hapus Komentar**.
- Menekan Hapus selalu konfirmasi dulu (`confirm()`): hapus post — "Komentar di post ini ikut terhapus"; hapus komentar — cuplikan 80 karakter pertama.
- Hapus post: DELETE `/rest/v1/forum_posts?id=eq.<id>` bila online (komentar ikut terhapus via cascade di server), lalu hapus juga dari state lokal. Hapus komentar: DELETE `/rest/v1/forum_comments?id=eq.<id>` bila online. Mode lokal: hapus dari localStorage. Setelah hapus, daftar langsung ter-refresh (`render()`).
- Perbaikan kecil di `deletePost` / `deleteComment`: perbandingan id kini memakai `String()` di kedua sisi dan id di-`encodeURIComponent` di URL, supaya id UUID vs id lokal tidak gagal dikenali.
- Antrean Admin toxic dengan Hapus / Pulihkan tetap dipertahankan, tidak diganti. Tombol Hapus hanya ada di Admin, bukan di Forum utama.
- Verifikasi hapus di server: DELETE ke id palsu `00000000-0000-0000-0000-000000000000` untuk `forum_posts` dan `forum_comments` balik HTTP 200 `[]` (RLS delete diizinkan, 0 baris terhapus, data asli tidak tersentuh). GET posts sebelum build menunjukkan 1 post asli masih ada.

### Komentar bot sesuai isi post (permintaan 15 Des 2026 08:08 WIB)

- Komentar bot TIDAK LAGI diambil berurutan tanpa melihat isi post. Saat bot membalas sebuah post, fungsi `pickBotComment(judul + body)` memilih komentar bot yang paling relevan:
  - Tokenisasi isi post (huruf kecil, buang tanda baca, kata minimal 3 huruf, buang stopword Indonesia sederhana: yang, dan, di, ke, dari, untuk, dengan, ini, itu, adalah, saya, kamu, dan sejenisnya).
  - Untuk tiap dari 200 komentar di `bot_comments.json`, skor = jumlah kata kunci post yang muncul di komentar itu, dengan bobot kata: panjang >=8 huruf = 3, >=5 huruf = 2, sisanya 1 (kata panjang / jarang lebih berat).
  - Pilih skor tertinggi. Bila skor imbang, pilih yang belum pernah dipakai (dilacak di localStorage `forum.bot_used.v1`); bila komentar terbaik sudah pernah dipakai, pilih skor tertinggi berikutnya yang belum dipakai.
  - Bila semua skor 0 (tidak ada kata yang cocok sama sekali), fallback ke komentar berikutnya secara berurutan (`botIndex`, hanya dipakai sebagai fallback).
- Komentar yang dipilih tetap dicek model toxic seperti biasa, dan skor toxicnya tetap ditampilkan.
- Dipertahankan: bot membalas tiap post baru (polling 5 detik), 1 komentar per post, anti-spam 1x per post, `botIndex` hanya maju saat fallback.
- Uji Node (harness `/tmp/test_pick3.js`, memakai fungsi asli dari `www/index.html` + `bot_comments.json` asli):
  - Post "KPAI melakukan survey tidak jelas, geblek banget" → skor 8, komentar tentang "KPAI MELAKUKAN SURVEY NGGAK…" (relevan).
  - Post "Jokowi dan politik hari ini sangat mengecewakan" → skor 2, komentar yang menyebut Jokowi (relevan).
  - Post "xyzqqq wobble zanzibar" (tidak ada kata cocok) → skor 0, fallback berurutan ke komentar pertama.
  - Post KPAI yang sama diulang setelah komentar terbaik ditandai terpakai → dipilih komentar lain skor 3, bukan mengulang yang sama.

## Cara uji fitur baru

1. Instal APK baru ini (timpa yang lama).
2. Hapus post: buka tab Admin → "Semua Post — Hapus Post" → tekan Hapus Post di satu post → konfirmasi → post itu dan komentarnya hilang dari daftar dan dari Supabase (cek di Table Editor bila perlu).
3. Hapus komentar: di Admin → "Semua Komentar — Hapus Komentar" → tekan Hapus Komentar → konfirmasi → komentar itu hilang, post-nya tetap ada.
4. Bot relevan: buat post tentang KPAI / survey → bot harus membalas dengan komentar yang menyebut KPAI / survey, bukan komentar acak. Buat post tentang topik lain → balasan bot ikut berganti topik. Buat post tanpa kata yang cocok dengan data bot → bot membalas dengan komentar fallback berurutan.
5. Pastikan tombol Hapus Post / Hapus Komentar TIDAK ada di tab Forum utama, hanya di Admin.

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi bot polling + hapus Mode/Admin + logo F)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.059.112 byte (~3,9 MB)
- **SHA-256:** `6c45a188669e24e76f07ee83f2f9aa1921e497758195f903788075ede18d2ef0`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 4d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 (JAR) true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — Verification succesful
- **Izin di APK:** `android.permission.INTERNET` + `id.forum.nlp.app.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (internal Capacitor)
- **Isi APK:** 446 file, 9.567.023 byte uncompressed; `assets/public/index.html` 19.502 byte (md5 `fc531f22522b740362cc369adda7a36d`, sama persis www = Android = APK); `assets/public/logo-f.svg` 496 byte (md5 `54cadd9921555855e5c0e3a1833efd7b`, sama persis www = Android = APK); `assets/public/config.js` 627 byte (md5 sama seperti build sebelumnya, key tidak berubah); `assets/public/toxic_model_js.json` 38.347 byte; `assets/public/bot_comments.json` 40.203 byte; launcher baru di semua mipmap (legacy + round + foreground); grep di index.html dalam APK: `pollBotReplies` 3x, Auto-komen 3x, `BotSimulasi` 6x, `statMode` 0, "Semua post dan komentar yang terdeteksi toxic" 0, `logo-f.svg` 1x

## Bug yang ditemukan (laporan pengguna 15 Des 2026 07:57 WIB: "Setelah bot komen 1 kali komen bot tidak berlanjut")

- Bot hanya membalas 1 post: `maybeAutoReplyOnLoad()` hanya mencari SATU post terbaru tanpa komentar bot (`posts.find(...)`) lalu return, dan tidak ada polling sama sekali di aplikasi (`setInterval` 0x di versi lama). Satu-satunya pemicu lain adalah `scheduleBotReply()` dari `checkAndPost()` — sebuah `setTimeout` 2 detik yang hilang selamanya bila aplikasi di-reload / ditutup sebelum 2 detik itu berlalu, dan tidak pernah dicoba lagi.
- `hasBotComment()` memakai perbandingan ketat `c.post_id===postId` tanpa `String()`, begitu juga filter komentar di `render()`, sehingga id yang tipenya berbeda (misal hasil Supabase vs id lokal) bisa gagal dikenali.
- `botReplyToPost()` menaikkan `botIndex` SEBELUM insert ke Supabase berhasil, jadi insert yang gagal tetap menghabiskan satu komentar bot; dan tidak ada penjaga in-flight, sehingga dua pemicu untuk post yang sama bisa lolos pengecekan sebelum komentar pertama tersimpan.

## Perbaikan bot (revisi ini)

- Polling ringan tiap 5 detik (`startBotPolling()` / `pollBotReplies()`, `setInterval`): setiap 5 detik, bila Auto-komen ON, refresh komentar (dan post) dari Supabase bila online, lalu cari SEMUA post milik pengguna tanpa komentar bot dan balas satu per satu dengan jeda antar balasan. Ini memastikan bot juga membalas post yang dibuat saat aplikasi sempat tertutup / reload.
- `maybeAutoReplyOnLoad()` kini membalas SEMUA post tanpa komentar bot (berurutan, jeda 2 detik antar balasan), bukan hanya yang terbaru.
- `hasBotComment()` dan filter komentar di `render()` kini memakai `String()` di kedua sisi.
- `botReplyToPost()`: penjaga in-flight `botPending` (Set) supaya satu post tidak dibalas dua kali bersamaan; `botIndex` baru naik SETELAH insert berhasil; `post_id` hasil insert dipaksa sama dengan post yang dibalas (`String()`).
- `BOT_REPLIED_STORE` tetap dipakai anti-spam 1x per post, tapi hanya memblokir id post yang sama persis — post baru dengan id berbeda tetap dibalas.
- Uji simulasi Node (harness di `/tmp/test_bot_v3.js`, memakai inline JS asli dari `www/index.html`): **PASS** — 3 post berurutan masing-masing dibalas bot, lalu 1 post manual tanpa `scheduleBotReply` dibalas via polling, total 4 komentar bot, tanpa duplikat, `botIndex` 4. Polling kedua tidak menambah komentar.

## Perubahan lain (permintaan pengguna 15 Des 2026 07:59 dan 08:00 WIB)

- **Hapus kartu statistik Mode:** kartu ke-4 "Supabase / Mode" (id `statMode`) dihapus sepenuhnya, beserta semua referensi `document.getElementById("statMode")` di kode (3x). Statistik tersisa: Total Post, Total Komentar, % Toxic.
- **Hapus paragraf penjelasan Antrean Admin:** paragraf "Semua post dan komentar yang terdeteksi toxic. Teks toxic tetap tampil penuh, hanya diberi label TOXIC dan skor toxicnya. Hapus untuk membuang, Pulihkan untuk menampilkan kembali sebagai aman." dihapus. Kartu item toxic-nya sendiri (misal "Post TOXIC 68%") tetap dipertahankan lengkap dengan tombol Hapus / Pulihkan.
- **Logo huruf F sambung:** dibuat lokal tanpa internet sebagai `www/logo-f.svg` — huruf F cursive dari path Bezier (goresan utama + garis tengah), putih di atas latar gelap #111827. Dipakai di header aplikasi di samping judul "Forum Toxic" (48x48 px). Launcher Android dibuat dari path yang sama dengan PIL: `ic_launcher.png` (latar gelap penuh), `ic_launcher_round.png` (crop lingkaran), dan `ic_launcher_foreground.png` (transparan, artwork di zona aman 66% tengah) untuk semua densitas mipmap 48/72/96/144/192, plus latar adaptive icon diubah putih menjadi #111827. Verifikasi di APK: launcher xxxhdpi 192x192, sudut legacy #111827, 3.401 piksel putih (huruf F) di legacy/round dan 1.231 piksel putih di foreground.

## Cara uji bot yang sudah diperbaiki

1. Instal APK baru ini (timpa yang lama).
2. Buat post 1, tunggu 2-3 detik — bot membalas post 1.
3. Buat post 2, tunggu 2-3 detik — bot membalas post 2 lagi.
4. Buat post 3, tunggu 2-3 detik — bot membalas post 3 lagi.
5. Tutup lalu buka lagi aplikasi, buat post 4 — bot tetap membalas; post lama yang sudah dibalas tidak dibalas dua kali.


## STATUS: anon key SUDAH tertanam (15 Des 2026)

- Anon / publishable key Supabase Forum SUDAH tertanam di aplikasi di `www/config.js` (`window.SUPABASE_ANON_KEY`, 46 karakter, diawali publishable, BUKAN secret key, BUKAN placeholder). Nilai key TIDAK ditulis di dokumen ini.
- Komentar STATUS di `config.js` sudah diperbarui jadi TERISI. Pengguna TIDAK perlu lagi memasukkan anon key di aplikasi — bagian Pengaturan sudah dihapus seluruhnya.
- Uji koneksi dengan key tertanam: GET `/rest/v1/forum_posts` lewat REST langsung HTTP 200 (daftar kosong). APK baru di bawah ini sudah memakai key ini.

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi key tertanam + hapus Pengaturan + Admin)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.089.498 byte (~3,9 MB)
- **SHA-256:** `575d1fd7f9c7e0a912c0a33b8d50b4cf6de9ae80bbcb91686a218d1ae71806d7`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 0d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 (JAR) true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — Verification succesful
- **Izin di APK:** `android.permission.INTERNET` (wajib, forum butuh Supabase) + `id.forum.nlp.app.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (internal Capacitor)
- **Isi APK:** 445 file, 9.596.284 byte uncompressed; `assets/public/index.html` 18.136 byte (md5 `6c58bfa0d15c2fdc835d18f5d39c9a18`, sama persis www = Android = APK); `assets/public/config.js` 627 byte (md5 `afa365ec3eafb771f12c1cb4ef98687e`, sama persis www = Android = APK); `assets/public/toxic_model_js.json` 38.347 byte; `assets/public/bot_comments.json` 40.203 byte; grep di index.html dalam APK: Pengaturan 0, Moderasi 0, "Kamu posting, bot otomatis komen" 0, "Mode lokal" 0, "bot akan otomatis mengomentarinya" 0, placeholder 0, saveKey 0, clearKey 0; Admin 3x, "Antrean Admin" 1x, Auto-komen 3x, BotSimulasi 6x

## Perubahan revisi ini (permintaan pengguna 15 Des 2026 07:36, 07:51 WIB)

- **Anon key tertanam.** Key publishable Forum sudah di `www/config.js` dan dibundel di APK. Pengguna tidak perlu memasukkan key lagi.
- **Pengaturan DIHAPUS sepenuhnya.** Tab, layar, dan fungsi Pengaturan (termasuk kolom isi anon key, `saveKey`/`clearKey`, `anonKey`/`keyStatus`) sudah tidak ada. Navigasi yang tersisa: Forum dan Admin.
- **Bot on/off pindah ke Admin, Moderasi jadi Admin.** Saklar "Auto-komen: ON/OFF" + jeda balasan bot (2/5 detik) + tombol "Muat Ulang Forum" kini ada di bagian Admin. Semua label "Moderasi" diubah jadi "Admin" (tab, judul "Antrean Admin", pesan antrean kosong).
- **Hapus 5 bagian teks.** Yang dihapus: (1) subjudul header "Forum deteksi toxic comment — model TF-IDF + Logistic Regression (Netifier, akurasi 0,80)"; (2) kotak oranye mode lokal beserta logika tampilannya; (3) kotak biru "Kamu posting, bot otomatis komen..."; (4) paragraf penjelasan bot + baris status bot ("sudah membalas: 0 komentar", elemen `botStatus`/`botCount`); (5) fragmen "bot akan otomatis mengomentarinya." (pesan post kosong kini hanya "Belum ada post. Buat post pertama."). Yang dipertahankan: form buat post, daftar post/komentar, label + skor toxic, saklar Auto-komen di Admin, antrean Admin, tombol Hapus / Pulihkan, statistik.

## Hasil akhir (APK debug — siap sideload, 15 Des 2026, revisi auto-komen + tanpa blur)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.089.865 byte (~3,9 MB)
- **SHA-256:** `5545415da92607e17d0664e28a1a083ea2be272f29c2a070b51b2de39b3a1cef`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`
- **SDK:** minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `gradle clean assembleDebug` — **BUILD SUCCESSFUL** (1m 5d), setelah `npx cap sync android`
- **Tanda tangan:** apksigner verify — **Verifies**, v1 (JAR) true, v2 true (v3/v4 false, normal untuk debug signing), 1 signer
- **zipalign:** `zipalign -c -v 4` — Verification succesful
- **Izin di APK:** `android.permission.INTERNET` (wajib, forum butuh Supabase) + `id.forum.nlp.app.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (internal Capacitor)
- **Isi APK:** `assets/public/index.html` 21.051 byte (md5 `29abdf84839b3067ed551f80a25f48e4`, sama persis dengan `www/index.html` = aset Android = APK); `assets/public/toxic_model_js.json` 38.347 byte; `assets/public/bot_comments.json` 40.203 byte; marker di index.html hasil ekstrak APK: `Auto-komen` 5x, `BotSimulasi` 6x, `blur` 0x, logika bot lama (`botInterval`/`toggleBot`/`botStep`) 0x, `setInterval` 0x; 0 JWT / anon key ter-hardcode di `www/` maupun di index.html dalam APK (hanya placeholder input + kunci localStorage `forum.supabase_anon_key.v1`)

## Perubahan revisi ini (permintaan pengguna 15 Des 2026 07:28 dan 07:29 WIB)

- **Bot auto-komen, bukan bot posting sendiri.** Bot lama yang membuat `forum_posts` sendiri tiap 8 detik (bergantian post/komentar) DIHAPUS. Bot sekarang HANYA mengomentari postingan pengguna: saklar "Auto-komen" default ON, saat pengguna berhasil membuat post baru (Supabase maupun Lokal) bot otomatis membalas dalam 2 detik (bisa dipilih 2/5 detik) dengan 1 komentar dari `bot_comments.json` (ambil berurutan, berputar setelah 200 habis, posisi tersimpan di localStorage `forum.bot_index.v1`). Komentar bot: author `BotSimulasi`, badge BOT, dicek model JS yang sama, disimpan ke `forum_comments` dengan `post_id` post pengguna itu. Anti-spam: satu post hanya dibalas bot sekali (dicek dari komentar bot yang sudah ada + daftar `forum.bot_replied.v1` di localStorage). Saat daftar dimuat, bila Auto-komen ON bot juga membalas post terbaru milik pengguna yang belum punya komentar bot. Tiap post tanpa komentar bot punya tombol "Minta bot komen". Status bot jelas: "Bot: Auto-komen ON — akan membalas postinganmu" + log "Bot membalas postingan ...". Panduan di layar utama: "Kamu posting, bot otomatis komen."
- **Tanpa blur untuk yang toxic.** Semua blur DIHAPUS (grep `blur` di `www/index.html` dan di APK = 0, termasuk CSS `.blur`). Teks post dan komentar toxic tetap tampil penuh dan bisa dibaca seperti biasa. Sebagai gantinya tampil label + skor yang jelas: post "TOXIC 87%" atau "Aman 12% toxic", komentar juga begitu (sebelumnya komentar aman hanya "Aman" tanpa skor). Skor juga tampil di antrean Moderasi. Badge TOXIC, antrean Moderasi, dan tombol Hapus / Pulihkan tetap ada.

## Hasil akhir sebelumnya (APK debug, 15 Des 2026, sebelum revisi ini)

- **Ukuran:** 4.089.094 byte (~3,9 MB)
- **SHA-256:** `f64cd057f247fd9696d1fb6d7647b42cc71a8056e12777077e075d3834b9e774`
- **Isi APK:** 444 file; `assets/public/index.html` 18.751 byte (md5 `e6d60efbc7781df735c0d54e0e1be00a`); bot lama membuat post sendiri tiap 8 detik; teks toxic di-blur. Keduanya sudah diganti oleh revisi di atas.

## Model

- Full Netifier (6.916 baris dipakai, toxic 3.837 / non-toxic 3.079, latih 5.532 / uji 1.384): akurasi 0,8035, F1-macro 0,8023, precision-macro 0,8016, recall-macro 0,8046, AUC-ROC 0,8794. File: `~/workspace/project-nlp/model_toxic_full.pkl`, `metrics_full.json`.
- Model JS di aplikasi: `toxic_model_js.json` — 800 fitur top TF-IDF char_wb 3-5, intercept -0,7742, threshold 0,5, sigmoid. Uji Node dengan logika yang sama seperti di `www/index.html`: 4/5 arah prediksi sama dengan pickle (lihat catatan jujur).

## Supabase

- Project Forum: `https://pbpzcpvwlruekdnaqyho.supabase.co`, ref `pbpzcpvwlruekdnaqyho`, konektor `custom.supabase-forum`, health HTTP 200.
- Tabel (dibuat pengguna di SQL Editor, terverifikasi HTTP 200 kosong sebelum build): `forum_posts` dan `forum_comments`, SQL di `~/workspace/project-nlp/forum_supabase_schema.sql`.
- Anon key SUDAH ada di APK di `www/config.js` (`window.SUPABASE_ANON_KEY`), dibaca `getKey()` sebagai default sebelum fallback localStorage `forum.supabase_anon_key.v1`. Dipakai sebagai header `apikey` + `Authorization: Bearer` untuk semua panggilan Supabase. Pengguna tidak perlu memasukkan key lagi; bagian Pengaturan sudah dihapus. Tanpa key (bila config dihapus), aplikasi jalan dalam mode Lokal.

## Fitur aplikasi

- Header + statistik (total post, total komentar, % toxic, mode Supabase/Lokal).
- Buat post (author, judul, isi) dan komentar; tiap teks dicek model JS dulu, tampil label TOXIC/Aman + skor %.
- Post/komentar toxic tampil penuh tanpa blur + badge TOXIC + skor, masuk antrean Admin; tombol Hapus (DELETE via REST) dan Pulihkan (PATCH is_toxic=false).
- Bot Auto-Komen (di Admin): saklar "Auto-komen: ON/OFF" default ON, jeda balasan 2 detik (pilihan 2/5), ambil berurutan dan berputar dari `bot_comments.json` (200 item, 100 toxic / 100 non-toxic, dari SEACrowd/id_abusive_news_comment, bukan Netifier), HANYA sebagai komentar di postingan pengguna dengan author `BotSimulasi` + badge BOT, tiap komentar dicek model dan disimpan ke Supabase. Bot TIDAK PERNAH membuat post sendiri. Tombol "Minta bot komen" di tiap post tanpa komentar bot.
- Tanpa blur: teks toxic tampil penuh, label + skor toxic terlihat di post ("TOXIC 87%" / "Aman 12% toxic"), di tiap komentar, dan di antrean Admin.
- Semua teks Bahasa Indonesia, mobile-first, tombol >=44px.

## Cara pakai

1. Instal APK di tablet/HP, izinkan "Install unknown apps".
2. Buka aplikasi — anon key sudah tertanam, forum langsung terhubung ke Supabase, tidak perlu isi apa pun.
3. Buat 1 post, tunggu 2-3 detik, bot harus muncul sebagai komentar di post itu (author BotSimulasi, badge BOT).
4. Buat post / komentar lain, perhatikan label dan skor toxic yang tampil penuh tanpa blur.
5. Tab Admin untuk melihat yang toxic, Hapus atau Pulihkan, dan mengatur saklar "Auto-komen: ON/OFF"; bila OFF, tekan "Minta bot komen" di post untuk balasan manual sekali.

## Cara uji auto-komen

1. Pastikan Auto-komen ON (di tab Admin, tombol menunjukkan "Auto-komen: ON").
2. Buat 1 post baru, catat judulnya.
3. Tunggu 2-3 detik. Komentar bot harus muncul di bawah post itu, 1 komentar, dari `bot_comments.json`, dengan label dan skor toxicnya.
4. Buat post kedua, bot membalas post kedua dengan komentar berikutnya (bukan mengulang yang sama), dan tidak membalas post pertama lagi.
5. Matikan Auto-komen, buat post ketiga, bot tidak membalas. Tekan "Minta bot komen" di post ketiga, bot membalas sekali.

## Cara rebuild

```sh
source ~/workspace/bersejawat/env.sh
~/workspace/bersejawat/scripts/refresh-gradle-proxy.sh
cd ~/workspace/forum-apk
npx cap sync android
cd android
gradle clean assembleDebug --console=plain --max-workers=2
# APK: android/app/build/outputs/apk/debug/app-debug.apk
```

## Catatan jujur

- Model JS 4/5 konsisten dengan pickle full: "terima kasih infonya sangat membantu" di pickle aman 0,23, di JS TOXIC 0,51 (efek pemangkasan ke 800 fitur). Skor selalu ditampilkan di aplikasi, jangan disembunyikan. Tiga toxic jelas dan "selamat pagi semuanya" (aman 0,44 di JS) searah dengan pickle.
- Render visual di WebView / perangkat sungguhan belum diuji (tidak ada Chromium headless di VM ini saat build); yang terverifikasi: logika model JS di Node 4/5, logika auto-komen di Node (skor bot 0,82 / 0,34 untuk 2 komentar bot pertama, siklus indeks 200 -> 0), md5 index.html www = Android = APK, isi APK, apksigner, zipalign, dan izin INTERNET. Uji end-to-end auto-komen di perangkat (buat 1 post, tunggu 2-3 detik, bot muncul sebagai komentar) tetap menjadi sisa kerja pengguna di tablet.
- Perubahan auto-komen + tanpa blur diverifikasi di level kode/file/APK (grep: blur 0, bot lama 0, setInterval 0, Auto-komen 5x, BotSimulasi 6x di APK; sintaks JS lolos `node --check`), bukan lewat uji klik di perangkat sungguhan.
- Satu skrip verifikasi lama di workspace (`test_js_model.py`) sempat ditandai gagal pemeriksaan risiko eksekusi saat dibaca; skrip itu TIDAK dijalankan dalam build ini — verifikasi JS dilakukan dengan logika yang sama yang ditulis ulang di Node, dan model JSON sudah diverifikasi sebelumnya oleh pekerjaan parent.
- APK debug hanya ditandatangani kunci debug (cukup untuk sideload, TIDAK untuk Play Store). APK release butuh keystore pengguna.
- Proyek MATH dan Bersejawat tidak diubah.

## Hapus daftar "Semua Post" dan "Semua Komentar" dari Admin — 15 Des 2026, 08:14 WIB

- Permintaan pengguna (dengan 2 screenshot judul "... — Hapus Post" dan "— Hapus Komentar"): hapus kedua bagian daftar baru itu dari Admin.
- Yang dihapus dari `www/index.html`: kartu judul "Semua Post — Hapus Post" + `<div id="adminAllPosts">`, kartu judul "Semua Komentar — Hapus Komentar" + `<div id="adminAllComments">`, fungsi `renderAdminLists()`, fungsi `confirmDeletePost()` dan `confirmDeleteComment()`, serta pemanggilan `renderAdminLists()` di `render()`.
- Yang DIPERTAHANKAN: Antrean Admin toxic dengan tombol Hapus / Pulihkan untuk item toxic (fungsi `deletePost` / `deleteComment` / `restorePost` / `restoreComment` tetap dipakai di sana). Hapus di Admin kini hanya lewat Antrean Admin untuk item toxic.
- Tidak diubah: anon key tertanam di `config.js`, logo F sambung, bot auto-komen + polling + komen bot sesuai isi post, tanpa blur (tampil skor toxic), deteksi toxic, Supabase URL, statistik, navigasi Forum / Admin.

### APK baru (build ini)

- **APK:** `~/workspace/forum-apk/android/app/build/outputs/apk/debug/app-debug.apk`
- **Ukuran:** 4.060.071 byte (~3,9 MB)
- **SHA-256:** `4f8ed86a28794817454c2712da6bf50842b6e4ee403e177b62bd7aa6f2606c72`
- **Paket:** `id.forum.nlp.app`, versionCode 1, versionName 1.0, label `Forum Toxic`, minSdk 23, targetSdk 35, compileSdk 35
- **Build:** `npx cap sync android` lalu `gradle clean assembleDebug` — BUILD SUCCESSFUL (1m 5d)
- **apksigner verify:** Verifies, v1 true, v2 true (v3/v4 false, normal debug), 1 signer
- **zipalign:** `zipalign -c -v 4` — Verification succesful
- **Izin:** `android.permission.INTERNET` + izin internal Capacitor
- **Isi APK:** `assets/public/index.html` 22.124 byte (md5 `53b926dca029d54cf094c13584b4acc5`, sama persis www = Android = APK), `assets/public/config.js` 627 byte, `assets/public/logo-f.svg`, `toxic_model_js.json`, `bot_comments.json` lengkap
- **Grep di index.html dalam APK:** "Semua Post" 0, "Semua Komentar" 0, "Hapus Post" 0, "Hapus Komentar" 0, `adminAllPosts` 0, `adminAllComments` 0, `renderAdminLists` 0, `confirmDelete` 0; "Antrean Admin" 1, tombol Hapus di antrean 2, Auto-komen 3x, `BotSimulasi` 6x
- **Sintaks JS:** `node --check` lolos untuk script inline dan `config.js`

### Cara uji

1. Instal APK baru ini (timpa yang lama).
2. Buka tab Admin — bagian "Semua Post — Hapus Post" dan "Semua Komentar — Hapus Komentar" sudah tidak ada.
3. Antrean Admin tetap ada: item toxic tampil dengan tombol Hapus / Pulihkan.
4. Buat post baru — bot tetap membalas dengan komentar yang sesuai isi post.
