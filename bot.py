import time
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
    ConversationHandler,
)

# ==========================
# KONFIGURASI BOT
# ==========================
TOKEN = "8374568627:AAHyq2YxGQZACkmY0e5aC6MRWnppOHsK7Ow"  # Token bot Telegram
SENDER_EMAIL = "affankendari671@gmail.com"  # Email pengirim
APP_PASSWORD = "ljme dwye achb bvkf"  # App Password Gmail
TARGET_EMAIL = "support@support.whatsapp.com"
ADMIN_TELEGRAM = "@AndayyEx"  # Bisa diubah
VIDEO_WELCOME = "https://files.catbox.moe/dgjd8w.mp4"
COOLDOWN_SECONDS = 60  # Anti-spam
# ==========================

ASK_NUMBER = range(1)


# ==========================================
# /START — MENAMPILKAN VIDEO + WELCOME TEXT
# ==========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.from_user.full_name

    # --- Kirim VIDEO WELCOME ---
    try:
        await update.message.reply_video(VIDEO_WELCOME)
    except:
        await update.message.reply_text("⚠️ Gagal memuat video welcome, tetapi Anda tetap bisa melanjutkan.")

    # Tombol menu
    keyboard = [
        ["📨 Fix Nomor Sekarang", "☎️ Hubungi Admin"],
        ["❓ Bantuan", "/cancel"]
    ]

    text = (
        f"Halo {name}! 👋\n"
        "Selamat datang di fixend_bot.\n\n"
        "Klik tombol di bawah untuk memulai proses perbaikan nomor WhatsApp Anda.\n\n"
        "Panduan cepat:\n"
        "• Kirim nomor tanpa tanda '+' (contoh: 628123456789)\n"
        "• Bot akan mengirim email otomatis ke WhatsApp Support\n"
        "• Gunakan /cancel untuk membatalkan proses\n\n"
        "Jika butuh bantuan, klik tombol 'Hubungi Admin'."
    )

    await update.message.reply_text(
        text,
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )


# ====================
# /help
# ====================
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Panduan FixEnd Bot — Bantuan\n\n"
        "1. Tekan tombol 📨 Fix Nomor Sekarang\n"
        "2. Kirim nomor tanpa tanda '+' (misal: 628123456789)\n"
        "3. Bot akan mengirim email otomatis ke support@support.whatsapp.com\n\n"
        "Gunakan /cancel untuk membatalkan."
    )
    await update.message.reply_text(text)


# ======================================================
# Handler tombol utama: Fix Nomor, Admin, Bantuan
# ======================================================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    # --- TOMBOL FIX NOMOR ---
    if text == "📨 Fix Nomor Sekarang":
        last = context.user_data.get("last_request_ts", 0)
        now = time.time()
        if now - last < COOLDOWN_SECONDS:
            wait = int(COOLDOWN_SECONDS - (now - last))
            await update.message.reply_text(f"⏳ Tunggu {wait} detik sebelum mencoba lagi.")
            return ConversationHandler.END

        await update.message.reply_text("Silakan kirim nomor telepon yang ingin di-fix (tanpa tanda +):")
        return ASK_NUMBER

    # --- TOMBOL ADMIN ---
    elif text == "☎️ Hubungi Admin":
        await update.message.reply_text(f"Hubungi admin: {ADMIN_TELEGRAM}")
        return ConversationHandler.END

    # --- TOMBOL BANTUAN ---
    elif text == "❓ Bantuan":
        await help_command(update, context)
        return ConversationHandler.END

    else:
        await update.message.reply_text("Gunakan tombol yang tersedia. Ketik /start untuk membuka menu.")
        return ConversationHandler.END


# =====================================
# Ambil nomor → kirim email otomatis
# =====================================
async def ask_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    number = update.message.text.strip()

    if number.startswith("+"):
        await update.message.reply_text("❌ Jangan gunakan tanda '+'. Kirim ulang:")
        return ASK_NUMBER

    if not number.isdigit() or len(number) < 6:
        await update.message.reply_text("❌ Format salah. Masukkan hanya angka, contoh: 628123456789\nKirim ulang:")
        return ASK_NUMBER

    # Set cooldown
    context.user_data["last_request_ts"] = time.time()

    user = update.message.from_user
    name = user.full_name or user.username or "Pengguna Telegram"

    subject = f"Fix Number Request - {number}"

    body = f"""Halo Tim WhatsApp,
Perkenalkan, saya {name}. Saya ingin mengajukan banding terkait kendala yang saya alami saat mencoba mendaftarkan nomor telepon saya ke aplikasi WhatsApp.

Saat proses registrasi berlangsung, muncul pesan "login tidak tersedia", sehingga saya tidak dapat melanjutkan pendaftaran.

Mohon kiranya pihak WhatsApp dapat meninjau dan memperbaiki permasalahan tersebut agar layanan WhatsApp dapat kembali normal.

Nomor telepon: {number}

Terima kasih atas bantuannya.

Hormat saya,
{name}
"""

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = TARGET_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        context_ssl = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context_ssl) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, TARGET_EMAIL, msg.as_string())

        await update.message.reply_text(
            f"✅ Email berhasil dikirim!\n\n📞 Nomor: {number}\n👤 Nama: {name}"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Gagal mengirim email:\n{str(e)}")

    return ConversationHandler.END


# ====================
# /cancel
# ====================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Proses dibatalkan.")
    return ConversationHandler.END


# ====================
# MAIN APP
# ====================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📨 Fix Nomor Sekarang$"), button_handler)],
        states={ASK_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_number)]},
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.Regex("^(☎️ Hubungi Admin|❓ Bantuan)$"), button_handler))

    app.run_polling()


if __name__ == "__main__":
    main()
