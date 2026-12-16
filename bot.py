
import os
import io
import telebot
import requests
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# API kalitlari FadeHost Environment Variables ichida bo'ladi
TOKEN = os.getenv("9065547164:AAEl2MVDV2YHrKhZWcLNifUt_IRv_YTwUaM")
PHOTOROOM_API_KEY = os.getenv("sandbox_sk_pr_ai_1c82b001c568d993f5f5ce4039c22868253352de")

if not TOKEN:
    raise ValueError("9065547164:AAEl2MVDV2YHrKhZWcLNifUt_IRv_YTwUaM")

if not PHOTOROOM_API_KEY:
    raise ValueError("sandbox_sk_pr_ai_1c82b001c568d993f5f5ce4039c22868253352de")

bot = telebot.TeleBot(TOKEN)

# Foydalanuvchilar yuborgan rasmlar
rasmlar = {}

# Asosiy menyu
def menyu():
    keyboard = InlineKeyboardMarkup(row_width=2)

    keyboard.add(
        InlineKeyboardButton("✨ Pro Shot", callback_data="pro"),
        InlineKeyboardButton("🖼 Fon", callback_data="fon"),
        InlineKeyboardButton("💎 Sifat", callback_data="sifat"),
        InlineKeyboardButton("👤 Portret", callback_data="portret")
    )

    return keyboard


# Start buyrug'i
@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! 📸\n"
        "PRO PHOTO AI botiga xush kelibsiz!\n\n"
        "Rasmingizni yuboring."
    )


# Rasm qabul qilish
@bot.message_handler(content_types=["photo"])
def rasm_qabul(message):
    chat_id = message.chat.id

    rasmlar[chat_id] = message.photo[-1].file_id

    bot.send_message(
        chat_id,
        "Rasm qabul qilindi! ✅\n"
        "Kerakli funksiyani tanlang:",
        reply_markup=menyu()
    )


# Tugmalarni ishlatish
@bot.callback_query_handler(func=lambda call: True)
def tanlash(call):
    chat_id = call.message.chat.id

    if chat_id not in rasmlar:
        bot.answer_callback_query(
            call.id,
            "Avval rasm yuboring!"
        )
        return

    if call.data not in ("pro", "fon"):
        bot.answer_callback_query(
            call.id,
            "Bu funksiya keyingi bosqichda ulanadi."
        )
        return

    bot.answer_callback_query(
        call.id,
        "Rasm tahrirlanmoqda..."
    )

    bot.send_message(
        chat_id,
        "⏳ Rasm tayyorlanmoqda, kuting..."
    )

    try:
        file_info = bot.get_file(rasmlar[chat_id])
        image_bytes = bot.download_file(file_info.file_path)

        response = requests.post(
            "https://image-api.photoroom.com/v2/edit",
            headers={
                "x-api-key": PHOTOROOM_API_KEY
            },
            files={
                "imageFile": (
                    "photo.jpg",
                    image_bytes,
                    "image/jpeg"
                )
            },
            data={
                "removeBackground": "true",
                "background.color": "FFFFFF",
                "padding": "0.1"
            },
            timeout=120
        )

        if response.status_code == 200:
            bot.send_photo(
                chat_id,
                io.BytesIO(response.content),
                caption="✅ Rasmingiz tayyor!"
            )
        else:
            bot.send_message(
                chat_id,
                f"Xatolik: {response.status_code}\n"
                f"{response.text[:500]}"
            )

    except Exception as e:
        bot.send_message(
            chat_id,
            f"Xatolik yuz berdi: {e}"
        )


print("PRO PHOTO AI ISHGA TUSHDI!")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
 
