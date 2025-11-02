import asyncio
import logging
from random import sample
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from quiz_timer import start_quiz_with_timer
from geo6_questions import geo6_questions

# 🔧 Танзим
API_TOKEN = "8329213822:AAG6sbDf7NfyyR2pz0HBBEYF45_f24cEiFI"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

# 🧠 Менюи асосӣ
def main_menu():
    kb = [
        [InlineKeyboardButton(text="🎯 Викторинаҳо", callback_data="quiz_menu")],
        [InlineKeyboardButton(text="📊 Рейтинг", callback_data="rating")],
        [InlineKeyboardButton(text="ℹ️ Дар бораи бот", callback_data="about")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# 🧩 Менюи викторинаҳо (синфҳо)
def quiz_menu():
    kb = [
        [InlineKeyboardButton(text="География 6", callback_data="geo_6")],
        [InlineKeyboardButton(text="География 7", callback_data="geo_7")],
        [InlineKeyboardButton(text="География 8", callback_data="geo_8")],
        [InlineKeyboardButton(text="География 9", callback_data="geo_9")],
        [InlineKeyboardButton(text="География 10", callback_data="geo_10")],
        [InlineKeyboardButton(text="География 11", callback_data="geo_11")],
        [InlineKeyboardButton(text="🔙 Ба менюи асосӣ", callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# 🟢 /start
@dp.message(Command("start"))
async def start(message: Message):
    text = (
        "Салом! 🌍\n"
        "Ман боти географии ту ҳастам.\n"
        "Барои оғоз тугмаҳоро истифода бар."
    )
    await message.answer(text, reply_markup=main_menu())

# 🎯 Идоракунии тугмаҳо
@dp.callback_query(F.data == "quiz_menu")
async def open_quiz_menu(callback):
    await callback.message.edit_text("🎯 Викторинаҳоро интихоб кун:", reply_markup=quiz_menu())

@dp.callback_query(F.data == "back_main")
async def back_to_main(callback):
    await callback.message.edit_text("Менюи асосӣ:", reply_markup=main_menu())

@dp.callback_query(F.data == "about")
async def about(callback):
    await callback.message.edit_text(
        "🌍 Ин бот барои омӯзиш ва санҷиши донишҳои ҷуғрофӣ аст.\n"
        "Аз ҷониби Jasurbek сохта шудааст.",
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "rating")
async def rating(callback):
    await callback.message.edit_text("📊 Системаи рейтинг ҳоло дар таҳия аст.", reply_markup=main_menu())


# ⚙️ Гео 6 (версияи зебо, интерактивӣ ва бо STOP)
@dp.callback_query(F.data == "geo_6")
async def start_geo6(callback):
    user_id = callback.from_user.id
    user_data = {"index": 0, "score": 0, "questions": sample(geo6_questions, 10), "stopped": False}

    async def send_question(message):
        if user_data["stopped"]:
            return
        q = user_data["questions"][user_data["index"]]
        text = (
            f"🧭 **Савол {user_data['index'] + 1}/10**\n\n"
            f"{q['question']}\n\n"
            f"🇦 A) {q['options'][0]}\n"
            f"🇧 B) {q['options'][1]}\n"
            f"🇨 C) {q['options'][2]}\n"
            f"🇩 D) {q['options'][3]}"
        )

        markup = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="A", callback_data="answer_A"),
                    InlineKeyboardButton(text="B", callback_data="answer_B"),
                    InlineKeyboardButton(text="C", callback_data="answer_C"),
                    InlineKeyboardButton(text="D", callback_data="answer_D"),
                ],
                [InlineKeyboardButton(text="🟥 STOP", callback_data="stop_quiz")]
            ]
        )
        await message.answer(text, reply_markup=markup, parse_mode="Markdown")

    async def start_real_quiz(bot, message):
        await message.answer(
            "🎯 Викторинаи *География 6* оғоз шуд!\n"
            "Ба ҳар савол ҷавоб деҳ бо зеркунии A, B, C ё D 👇\n"
            "Агар хоҳӣ бозиро қатъ кунӣ — тугмаи 🟥 STOP-ро зер кун.",
            parse_mode="Markdown"
        )
        await send_question(message)

    await start_quiz_with_timer(bot, callback.message, start_real_quiz)

    # ✅ Ҷавобҳо
    @dp.callback_query(F.data.startswith("answer_"))
    async def handle_answer(cb):
        if user_data["stopped"]:
            return
        answer_letter = cb.data[-1]  # A, B, C, ё D
        index_map = {"A": 0, "B": 1, "C": 2, "D": 3}

        q = user_data["questions"][user_data["index"]]
        correct_option = q["correct"]
        selected = q["options"][index_map[answer_letter]]

        if selected == correct_option:
            user_data["score"] += 1
            await cb.answer("✅ Дуруст!", show_alert=True)
        else:
            await cb.answer(f"❌ Нодуруст!\nҶавоби дуруст: {correct_option}", show_alert=True)

        user_data["index"] += 1

        if user_data["index"] < len(user_data["questions"]):
            await send_question(cb.message)
        else:
            total = len(user_data["questions"])
            score = user_data["score"]
            percent = (score / total) * 100
            result_text = f"🏁 Викторина тамом!\n\n🎯 Натиҷаи шумо: {score}/{total}  ({percent:.0f}%)"
            await cb.message.answer(result_text)

            if percent >= 80:
                await cb.message.answer("🌟 Аъло! Шумо ба марҳалаи нав гузаштед!")
            else:
                await cb.message.answer("📘 Кӯшиш кунед боз як бор — шумо наздик будед!")

            await cb.message.answer("Баргаштан ба меню:", reply_markup=quiz_menu())

    # ⛔ Қатъи бозӣ
    @dp.callback_query(F.data == "stop_quiz")
    async def stop_quiz(cb):
        if not user_data["stopped"]:
            user_data["stopped"] = True
            total = len(user_data["questions"])
            score = user_data["score"]
            await cb.message.answer(f"⛔ Викторина қатъ карда шуд.\nНатиҷаи шумо: {score}/{total}")
            await cb.message.answer("Баргаштан ба меню:", reply_markup=quiz_menu())
            await cb.answer()

# 📚 Дигар синфҳо (ҳоло холӣ)
@dp.callback_query(F.data.startswith("geo_"))
async def geo_quiz(callback):
    if callback.data != "geo_6":
        grade = callback.data.split("_")[1]
        await callback.message.edit_text(f"🧭 Викторинаи География {grade} ҳоло омода мешавад...", reply_markup=quiz_menu())

# 🏁 Оғоз
async def main():
    print("🤖 Бот фаъол шуд...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
