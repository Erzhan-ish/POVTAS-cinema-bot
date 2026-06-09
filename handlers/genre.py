from aiogram import Router, F, types
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from movies import movies

genre_router = Router()

class GenreState(StatesGroup):
    genre = State()
    genre_2 = State()
    filter_rating = State()


@genre_router.message(F.text.in_(["stop", "стоп"]))
async def stop_review(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("⛔️ Подбор прерван.")


@genre_router.callback_query(F.data == "genre")
async def start_review(callback_query: types.CallbackQuery, state: FSMContext):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [
                types.KeyboardButton(text="💥 Экшн"),
                types.KeyboardButton(text="👻 Ужасы"),
                types.KeyboardButton(text="🎭 Драма"),
                types.KeyboardButton(text="😂 Комедия"),
                types.KeyboardButton(text="🚀 Фантастика"),
                types.KeyboardButton(text="💞 Романтика"),
            ]
        ],
        resize_keyboard=True
    )
    await callback_query.message.answer("🎬 Выберите жанр фильма:", reply_markup=kb)
    await state.set_state(GenreState.genre)


@genre_router.message(GenreState.genre)
async def process_genre(message: types.Message, state: FSMContext):
    genre = (message.text.replace("💥 ", "").replace("👻 ", "").replace("🎭 ", "").
             replace("😂 ", "").replace("🚀 ", "").replace("💞 ", ""))
    if genre not in movies:
        await message.answer("❌ Такого жанра нет. Пожалуйста, выберите из списка.")
        return

    await state.update_data(genre=genre)
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="➕ Добавить второй жанр")],
            [types.KeyboardButton(text="🎥 Показать фильмы")],
            [types.KeyboardButton(text="⭐️ Фильтровать по рейтингу")],
        ],
        resize_keyboard=True
    )
    await message.answer(f"✅ Вы выбрали жанр: {genre}", reply_markup=kb)
    await state.set_state(GenreState.genre_2)


@genre_router.message(GenreState.genre_2)
async def process_genre_2(message: types.Message, state: FSMContext):
    text = message.text
    data = await state.get_data()
    first_genre = data.get("genre")

    if text == "🎥 Показать фильмы":
        await show_movies(message, first_genre)
        await state.clear()
        return

    if text == "➕ Добавить второй жанр":
        kb = types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text="💥 Экшн"), types.KeyboardButton(text="👻 Ужасы")],
                [types.KeyboardButton(text="🎭 Драма"), types.KeyboardButton(text="😂 Комедия")],
                [types.KeyboardButton(text="🚀 Фантастика"), types.KeyboardButton(text="💞 Романтика")],
                [types.KeyboardButton(text="⏭ Пропустить")],
            ],
            resize_keyboard=True
        )
        await message.answer("🎯 Выберите второй жанр:", reply_markup=kb)
        return

    if text == "⭐️ Фильтровать по рейтингу":
        await message.answer("💫 Введите минимальный рейтинг (например, 7.5):", reply_markup=types.ReplyKeyboardRemove())
        await state.set_state(GenreState.filter_rating)
        return

    if text == "⏭ Пропустить":
        await show_movies(message, first_genre)
        await state.clear()
        return

    second_genre = (text.replace("💥 ", "").replace("👻 ", "").replace("🎭 ", "")
                    .replace("😂 ", "").replace("🚀 ", "").replace("💞 ", ""))
    await state.update_data(genre_2=second_genre)

    # ✅ Учитываем порядок жанров
    combined_options = [
        f"{first_genre}, {second_genre}",
        f"{second_genre}, {first_genre}"
    ]

    for option in combined_options:
        if option in movies:
            await show_movies(message, option)
            await state.clear()
            return

    await message.answer(f"⚠️ Фильмов с сочетанием жанров '{first_genre} + {second_genre}' нет.\nПоказываю фильмы только по жанру {first_genre}.")
    await show_movies(message, first_genre)
    await state.clear()


@genre_router.message(GenreState.filter_rating)
async def filter_by_rating(message: types.Message, state: FSMContext):
    try:
        min_rating = float(message.text)
    except ValueError:
        await message.answer("❗️Введите число, например 8.0")
        return

    data = await state.get_data()
    genre = data.get("genre")
    films = [f for f in movies.get(genre, []) if f["rating"] >= min_rating]

    if not films:
        await message.answer(f"😕 Нет фильмов жанра {genre} с рейтингом выше {min_rating}.")
    else:
        for film in films:
            caption = (
                f"🎬 <b>{film['title']}</b>\n"
                f"📖 {film['description']}\n"
                f"⭐️ {film['rating']}"
            )
            if "poster" in film and film["poster"]:
                await message.answer_photo(film["poster"], caption=caption, parse_mode="HTML")
            else:
                await message.answer(caption, parse_mode="HTML")

    await message.answer("🔄 Чтобы начать заново — нажмите /start", reply_markup=types.ReplyKeyboardRemove())
    await state.clear()


# ====== Вспомогательная функция ======
async def show_movies(message: types.Message, genre: str):
    films = movies.get(genre)
    if not films:
        await message.answer("😔 К сожалению, фильмов этого жанра нет.")
        return

    for movie in films:
        caption = (
            f"🎬 <b>{movie['title']}</b>\n"
            f"📖 {movie['description']}\n"
            f"⭐️ Рейтинг: {movie['rating']}"
        )
        if "poster" in movie and movie["poster"]:
            await message.answer_photo(photo=movie["poster"], caption=caption, parse_mode="HTML")
        else:
            await message.answer(caption, parse_mode="HTML")

    await message.answer("🔄 Чтобы начать заново — нажмите /start", reply_markup=types.ReplyKeyboardRemove())
