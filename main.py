from bot_config import dp, bot
import asyncio
from handlers.start import start_router
from handlers.genre import genre_router
from handlers.random_movie import random_router

async def on_startup(bot):
    await bot.send_message(chat_id=5747517813,text="Бот запущен и готов к работе! /start")


async def main():
    dp.include_router(start_router)
    dp.include_router(genre_router)
    dp.include_router(random_router)
    dp.startup.register(on_startup)
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())