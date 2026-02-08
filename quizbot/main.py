import asyncio
import logging
import json
from datetime import datetime, date
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from database import (
    init_db, import_words, import_questions,
    get_random_words, get_random_questions,
    add_point, get_scores
)

# --- BOT SETTINGS ---
TOKEN = "8441471624:AAGCCumq1jfhNt6j2SotjTuXvQ8mOqqFuoY"
CHANNEL_ID = -1003888974206

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- MENU ---
menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📘 Words")],
        [KeyboardButton(text="🧠 Quiz")],
        [KeyboardButton(text="📊 Natijalar")]
    ],
    resize_keyboard=True
)

# --- AUTOMATIK POST ---
async def scheduled_post():
    posted_times = set()  # bir vaqtga bir marta yuborish
    while True:
        now = datetime.now()
        hour_min = (now.hour, now.minute)

        # 08:00
        if hour_min == (8, 0) and (8,0) not in posted_times:
            try:
                today_str = now.strftime("%Y-%m-%d")
                await bot.send_message(
                    chat_id=CHANNEL_ID,
                    text=f"🌅 Hayrli tong! Bugungi sana: {today_str}\n Salom, aziz guruh a'zolari!  Bugun yangi kun boshlandi, imkoniyatlar ko‘p! “Better late than never” – hech qachon kech emas, boshlash uchun! 🌟📘 Bugungi so‘zlar va 🧠 quiz tayyor!"

                )

                # WORDS
                words = await get_random_words(10)
                text = "📘 Bugungi so‘zlar:\n\n" + "\n".join(f"• {w} 🇺🇸 — {t} 🇺🇿" for w, t in words)
                await bot.send_message(chat_id=CHANNEL_ID, text=text)

                # QUIZ
                questions = await get_random_questions(10)
                for q, ans, opts_json in questions:
                    options = json.loads(opts_json)
                    correct_id = options.index(ans)
                    await bot.send_poll(
                        chat_id=CHANNEL_ID,
                        question=q,
                        options=options,
                        type='quiz',
                        correct_option_id=correct_id,
                        is_anonymous=False
                    )

                posted_times.add((8,0))
            except Exception as e:
                print(f"08:00 Scheduled post error: {e}")

        # 18:00
        elif hour_min == (18, 0) and (18,0) not in posted_times:
            try:
                await bot.send_message(
                    chat_id=CHANNEL_ID,
                    text="🌇 Hayrli kech!  Salom, guruh a'zolari! Kunningiz nihoyasiga yetmoqda, ammo bilim olish hech qachon kech emas. Har bir kichik harakat katta natijaga olib keladi💡📘 Bugungi so‘zlar va 🧠 quiz bilan bilimlaringizni mustahkamlang!"
                )

                # WORDS
                words = await get_random_words(10)
                text = "📘 Bugungi so‘zlar:\n\n" + "\n".join(f" 🇺🇸 {w}  —  🇺🇿{t} " for w, t in words)
                await bot.send_message(chat_id=CHANNEL_ID, text=text)

                # QUIZ
                questions = await get_random_questions(5)
                for q, ans, opts_json in questions:
                    options = json.loads(opts_json)
                    correct_id = options.index(ans)
                    await bot.send_poll(
                        chat_id=CHANNEL_ID,
                        question=q,
                        options=options,
                        type='quiz',
                        correct_option_id=correct_id,
                        is_anonymous=False
                    )

                posted_times.add((18,0))
            except Exception as e:
                print(f"18:00 Scheduled post error: {e}")

        # setni tozalash keyingi kun uchun
        if hour_min not in [(8,0), (18,0)]:
            posted_times.clear()

        await asyncio.sleep(10)  # har 10 soniyada tekshiradi

# --- /start ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        f"Salom, {message.from_user.full_name}!\nMenu orqali tanlang:",
        reply_markup=menu
    )

# --- MENU HANDLER ---
@dp.message()
async def menu_handler(message: types.Message):
    if message.text == "📘 Words":
        words = await get_random_words(10)
        text = "📘 Bugungi so‘zlar:\n\n" + "\n".join(f"• {w} 🇺🇸 — {t} 🇺🇿" for w, t in words)
        await message.answer(text)

    elif message.text == "🧠 Quiz":
        questions = await get_random_questions(10)
        for q, ans, opts_json in questions:
            options = json.loads(opts_json)
            correct_id = options.index(ans)
            await bot.send_poll(
                chat_id=message.chat.id,
                question=q,
                options=options,
                type='quiz',
                correct_option_id=correct_id,
                is_anonymous=False
            )
        await message.answer("🧠 Test yuborildi!")

    elif message.text == "📊 Natijalar":
        scores = await get_scores("daily")
        uid = str(message.from_user.id)
        if uid not in scores:
            await message.answer("❌ Sizda bugun ball yo‘q.")
        else:
            user = scores[uid]
            text = f"📊 Bugungi natijangiz:\n👤 Ism: {user['name']}\n⭐ Ball: {user['points']}"
            await message.answer(text)

# --- POLL JAVOBI ---
@dp.poll_answer()
async def handle_poll_answer(poll_answer: types.PollAnswer):
    user = poll_answer.user
    await add_point(user.id, user.full_name)

# --- MAIN ---
async def main():
    logging.basicConfig(level=logging.INFO)
    await init_db()
    await import_words()
    await import_questions()
    asyncio.create_task(scheduled_post())
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to‘xtatildi.")
