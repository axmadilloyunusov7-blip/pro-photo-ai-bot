import telebot
import requests
import io
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

PHOTOROOM_API_KEY = "sandbox_sk_pr_ai_1c82b001c568d993f5f5ce4039c22868253352de"
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "9065547164:AAEl2MVDV2YHrKhZWcLNifUt_IRv_YTwUaM"

bot = telebot.TeleBot(TOKEN)

rasmlar = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "Assalomu alaykum! 📸\n"
        "PRO PHOTO AI botiga xush kelibsiz!\n\n"
        "Rasmingizni yuboring."
    )

@bot.message_handler(content_types=['photo'])
def photo(message):
    chat_id = message.chat.id
    rasmlar[chat_id] = message.photo[-1].file_id

    menu = InlineKeyboardMarkup(row_width=2)

    menu.add(
        InlineKeyboardButton("✨ Pro Shot", callback_data="pro"),
        InlineKeyboardButton("🎨 Fonni almashtirish", callback_data="fon"),
        InlineKeyboardButton("💎 Sifatni oshirish", callback_data="sifat"),
        InlineKeyboardButton("🖼 Portret", callback_data="portret")
    )

    bot.reply_to(
        message,
        "✅ Rasm qabul qilindi!\n\n"
        "Qanday tahrirlashni xohlaysiz?",
        reply_markup=menu
    )


@bot.callback_query_handler(func=lambda call: True)
def tanlash(call):
    chat_id = call.message.chat.id

    if chat_id not in rasmlar:
        bot.answer_callback_query(call.id, "Avval rasm yuboring!")
        return

    if call.data != "fon":
        bot.answer_callback_query(call.id, "Bu funksiya keyingi bosqichda ulanadi.")
        return

    bot.answer_callback_query(call.id, "Rasm tahrirlanmoqda...")
    bot.send_message(chat_id, "⏳ Rasm tayyorlanmoqda, kuting...")

    try:
        file_info = bot.get_file(rasmlar[chat_id])
        image_bytes = bot.download_file(file_info.file_path)

        response = requests.post(
            "https://image-api.photoroom.com/v2/edit",
            headers={"x-api-key": PHOTOROOM_API_KEY},
            files={
                "imageFile": ("photo.jpg", image_bytes, "image/jpeg")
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
                caption="✅ Oq fonli rasmingiz tayyor!"
            )
        else:
            bot.send_message(
                chat_id,
                f"Xatolik: {response.status_code}\n{response.text[:500]}"
            )

    except Exception as e:
        bot.send_message(chat_id, f"Xatolik yuz berdi: {e}")

def tanlash(call):
    if call.message.chat.id not in rasmlar:
        bot.answer_callback_query(call.id, "Avval rasm yuboring!")
        return

    nomlar = {
        "pro": "Pro Shot",
        "fon": "Fon almashtirish",
        "sifat": "Rasm sifatini oshirish",
        "portret": "Professional portret"
    }

    tanlov = nomlar.get(call.data, "Tahrirlash")

    bot.answer_callback_query(call.id, "Tanlandi!")
    bot.send_message(
        call.message.chat.id,
        f"✨ {tanlov} tanlandi!\n"
        "AI tahrirlash xizmatini ulash keyingi bosqichda amalga oshiriladi."
    )

print("PRO PHOTO AI ISHGA TUSHDI!")
bot.infinity_polling(
    skip_pending=False,
    timeout=30,
    long_polling_timeout=30 )