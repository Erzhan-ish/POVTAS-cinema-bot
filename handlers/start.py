from aiogram import Router, types
from aiogram.filters import Command

start_router = Router()

@start_router.message(Command("start"))
async def start_handler(message: types.Message):
    name = message.from_user.first_name
    msg = (
        f"👋 Привет, {name}!\n\n"
        f"🎬 Я помогу тебе выбрать фильм для просмотра.\n"
        f"Выбери, как хочешь начать 👇"
    )

    kb = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(
                    text="🎭 Выбрать по жанру",
                    callback_data="genre"
                )
            ],
            [
                types.InlineKeyboardButton(
                    text="🎲 Случайный фильм",
                    callback_data="random_movie"
                )
            ]
        ]
    )

    await message.answer(msg, reply_markup=kb)
