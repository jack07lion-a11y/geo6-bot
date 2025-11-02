import asyncio

async def start_quiz_with_timer(bot, message, start_real_quiz):
    for i in range(5, 0, -1):
        try:
            await message.answer(f"⏳ Викторина пас аз {i} сония оғоз мешавад...")
        except:
            pass
        await asyncio.sleep(1)

    await message.answer("🚀 Викторина оғоз шуд!")
    await start_real_quiz(bot, message)
