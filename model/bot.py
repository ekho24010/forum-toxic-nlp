"""Bot Telegram deteksi toxic comment — pakai model baseline Project NLP.

Cara pakai:
  1. Di Telegram cari @BotFather, /newbot, simpan tokennya.
  2. export TELEGRAM_BOT_TOKEN="123456:ABC..."
  3. ~/workspace/project-nlp/venv/bin/python bot.py
  4. Di Telegram, cari botmu, kirim /toxic <teks> — contoh: /toxic kamu bodoh banget

Perintah: /start, /toxic <teks>, kirim teks biasa = dicek juga.
Model: model_toxic.pkl (TF-IDF char 3-5 + Logistic Regression, dilatih dari
toxic_1000_netifier.csv — F1-macro 0.78, AUC 0.85 di test set).
"""
import os

import joblib
from telegram import Update
from telegram.ext import (Application, CommandHandler, ContextTypes,
                          MessageHandler, filters)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model_toxic.pkl")

model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None


def cek(teks: str):
    """Kembalikan (label, probabilitas_toxic)."""
    proba = float(model.predict_proba([teks])[0][1])
    return ("TOXIC" if proba >= 0.5 else "aman"), proba


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo Doctah, bot deteksi toxic sudah jalan!\n"
        "Kirim /toxic <teks> untuk mengecek satu komentar, "
        "atau kirim teks biasa dan aku cek langsung."
    )


async def toxic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = " ".join(context.args)
    if not teks:
        await update.message.reply_text("Pakai: /toxic <teks komentar>")
        return
    label, proba = cek(teks)
    emoji = "🚨" if label == "TOXIC" else "✅"
    await update.message.reply_text(f"{emoji} {label} ({proba:.0%} toxic)\n\"{teks}\"")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    label, proba = cek(update.message.text)
    emoji = "🚨" if label == "TOXIC" else "✅"
    await update.message.reply_text(f"{emoji} {label} ({proba:.0%} toxic)")


def main():
    if not TOKEN:
        raise SystemExit("Set dulu: export TELEGRAM_BOT_TOKEN=\"token-dari-BotFather\"")
    if model is None:
        raise SystemExit("model_toxic.pkl tidak ketemu — jalankan train_baseline.py dulu.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("toxic", toxic))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    print("Bot jalan... kirim /toxic <teks> di Telegram.")
    app.run_polling()


if __name__ == "__main__":
    main()
