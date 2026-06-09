from aiogram import Router, F, types
from movies import movies
import random

random_router = Router()


@random_router.callback_query(F.data == "random_movie")
async def random_movie_callback(callback_query: types.CallbackQuery):
    # Выбираем случайный жанр
    genre = random.choice(list(movies.keys()))

    # Выбираем случайный фильм из выбранного жанра
    film = random.choice(movies[genre])

    # Формируем подпись
    caption = (
        f"🎲 <b>Случайный фильм</b>\n\n"
        f"🎬 <b>{film['title']}</b>\n"
        f"📖 {film['description']}\n"
        f"⭐️ Рейтинг: {film['rating']}\n"
        f"🎭 Жанр: {genre}"
    )

    # Если есть постер — отправляем фото
    if "poster" in film and film["poster"]:
        await callback_query.message.answer_photo(
            photo=film["poster"],
            caption=caption,
            parse_mode="HTML"
        )
    else:
        # Если нет постера — просто текст
        await callback_query.message.answer(caption, parse_mode="HTML")

    await callback_query.message.answer(
        "Чтобы начать заново — нажмите /start",
        reply_markup=types.ReplyKeyboardRemove()
    )

