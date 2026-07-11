"""Generic admin CRUD for movies/series/cartoons (they share one data model)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.admin_kb import (
    confirm_delete_kb,
    genre_multiselect_kb,
    movie_detail_kb,
    movies_management_kb,
)
from app.keyboards.common_kb import yes_no_kb
from app.models.movie import ContentType
from app.repositories.category_repo import CategoryRepository
from app.repositories.movie_repo import MovieRepository
from app.states.admin_states import AddMovieStates, EditMovieStates
from app.utils.text_utils import format_movie_card
from app.utils.validators import is_valid_code, parse_year

router = Router(name="admin_content")

SECTION_LABELS = {
    ContentType.MOVIE: "🎬 Kinolar",
    ContentType.SERIES: "📺 Seriallar",
    ContentType.CARTOON: "🎞 Multfilmlar",
}

EDIT_FIELD_LABELS = {
    "title": "nomi",
    "year": "yili",
    "country": "davlati",
    "duration": "davomiyligi",
    "language": "tili",
    "description": "tavsifi",
    "poster": "posteri",
}


def _content_type_from_page_context(context: str) -> ContentType:
    return {"movies": ContentType.MOVIE, "series": ContentType.SERIES, "cartoons": ContentType.CARTOON}[context]


async def _render_movies_list(session: AsyncSession, content_type: ContentType, page: int):
    settings = get_settings()
    movies, total = await MovieRepository(session).list_by_type(content_type, page, settings.page_size)
    total_pages = max(1, (total + settings.page_size - 1) // settings.page_size)
    text = f"{SECTION_LABELS[content_type]} ro'yxati ({total} ta):"
    return text, movies_management_kb(movies, page, total_pages), content_type


@router.message(F.text.in_(list(SECTION_LABELS.values())))
async def show_content_section(message: Message, state: FSMContext, session: AsyncSession) -> None:
    content_type = next(ct for ct, label in SECTION_LABELS.items() if label == message.text)
    await state.update_data(admin_content_type=content_type.value)
    text, kb, _ = await _render_movies_list(session, content_type, 0)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("adm:movies:page:"))
async def paginate_movies(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    content_type = ContentType(data.get("admin_content_type", ContentType.MOVIE.value))
    page = int(callback.data.split(":")[-1])
    text, kb, _ = await _render_movies_list(session, content_type, page)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:movie:view:"))
async def view_movie(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    movie = await MovieRepository(session).get(movie_id)
    if movie is None:
        await callback.answer("Topilmadi.", show_alert=True)
        return
    await callback.message.answer(format_movie_card(movie), reply_markup=movie_detail_kb(movie))
    await callback.answer()


# ---------------------------------------------------------------------------
# Add content flow
# ---------------------------------------------------------------------------


@router.callback_query(F.data == "adm:movie:add")
async def start_add_movie(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    content_type = ContentType(data.get("admin_content_type", ContentType.MOVIE.value))
    await state.update_data(admin_content_type=content_type.value, new_movie={})

    if content_type == ContentType.SERIES:
        await state.set_state(AddMovieStates.waiting_code)
        await callback.message.answer(
            "📺 Yangi serial qo'shish.\n\n🔢 Serial kodini kiriting (qismlar keyinroq alohida qo'shiladi)."
        )
    else:
        await state.set_state(AddMovieStates.waiting_video)
        await callback.message.answer("🎬 Videoni yuboring.")
    await callback.answer()


@router.message(AddMovieStates.waiting_video, F.video)
async def receive_movie_video(message: Message, state: FSMContext) -> None:
    settings = get_settings()
    forwarded = await message.bot.copy_message(
        chat_id=settings.storage_channel_id, from_chat_id=message.chat.id, message_id=message.message_id
    )
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    new_movie["channel_message_id"] = forwarded.message_id
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_code)
    await message.answer("🔢 Kino kodini kiriting. Masalan: <code>1025</code>")


@router.message(AddMovieStates.waiting_video)
async def receive_movie_video_invalid(message: Message) -> None:
    await message.answer("❌ Iltimos, video fayl yuboring.")


@router.message(AddMovieStates.waiting_code)
async def receive_movie_code(message: Message, state: FSMContext, session: AsyncSession) -> None:
    code = message.text.strip() if message.text else ""
    if not is_valid_code(code):
        await message.answer("❌ Noto'g'ri kod format. Faqat harf va raqamlardan foydalaning.")
        return
    movie_repo = MovieRepository(session)
    from app.repositories.episode_repo import EpisodeRepository

    if await movie_repo.code_exists(code) or await EpisodeRepository(session).code_exists(code):
        await message.answer("⚠️ Bu kod band. Boshqa kod kiriting.")
        return

    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    new_movie["code"] = code
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_title)
    await message.answer("✍️ Nomini kiriting.")


@router.message(AddMovieStates.waiting_title)
async def receive_movie_title(message: Message, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    new_movie["title"] = message.text.strip()
    await state.update_data(new_movie=new_movie, selected_genres=[])

    categories = await CategoryRepository(session).list_all()
    if not categories:
        await state.set_state(AddMovieStates.waiting_year)
        await message.answer("🎭 Hozircha janrlar mavjud emas, keyin qo'shishingiz mumkin.\n\n📅 Chiqarilgan yilini kiriting (yo'q bo'lsa \"-\" yozing).")
        return

    await state.set_state(AddMovieStates.waiting_genres)
    await message.answer("🎭 Janrlarni tanlang (bir nechtasini tanlash mumkin):", reply_markup=genre_multiselect_kb(categories, set()))


@router.callback_query(AddMovieStates.waiting_genres, F.data.startswith("adm:genre_sel:"))
async def toggle_genre_selection(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    value = callback.data.split(":")[-1]
    data = await state.get_data()
    selected = set(data.get("selected_genres", []))

    if value == "done":
        await state.update_data(selected_genres=list(selected))
        await state.set_state(AddMovieStates.waiting_year)
        await callback.message.answer("📅 Chiqarilgan yilini kiriting (yo'q bo'lsa \"-\" yozing).")
        await callback.answer()
        return

    category_id = int(value)
    if category_id in selected:
        selected.discard(category_id)
    else:
        selected.add(category_id)
    await state.update_data(selected_genres=list(selected))

    categories = await CategoryRepository(session).list_all()
    await callback.message.edit_reply_markup(reply_markup=genre_multiselect_kb(categories, selected))
    await callback.answer()


@router.message(AddMovieStates.waiting_year)
async def receive_movie_year(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    text = message.text.strip()
    if text != "-":
        year = parse_year(text)
        if year is None:
            await message.answer("❌ Noto'g'ri yil. Qaytadan kiriting yoki \"-\" yozing.")
            return
        new_movie["year"] = year
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_country)
    await message.answer("🌍 Davlatini kiriting (yo'q bo'lsa \"-\" yozing).")


@router.message(AddMovieStates.waiting_country)
async def receive_movie_country(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    if message.text.strip() != "-":
        new_movie["country"] = message.text.strip()
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_duration)
    await message.answer("⏱ Davomiyligini kiriting (masalan: 120 daqiqa, yo'q bo'lsa \"-\" yozing).")


@router.message(AddMovieStates.waiting_duration)
async def receive_movie_duration(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    if message.text.strip() != "-":
        new_movie["duration"] = message.text.strip()
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_language)
    await message.answer("🗣 Tilini kiriting (yo'q bo'lsa \"-\" yozing).")


@router.message(AddMovieStates.waiting_language)
async def receive_movie_language(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    if message.text.strip() != "-":
        new_movie["language"] = message.text.strip()
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_description)
    await message.answer("📝 Tavsifini kiriting (yo'q bo'lsa \"-\" yozing).")


@router.message(AddMovieStates.waiting_description)
async def receive_movie_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    if message.text.strip() != "-":
        new_movie["description"] = message.text.strip()
    await state.update_data(new_movie=new_movie)
    await state.set_state(AddMovieStates.waiting_poster)
    await message.answer("🖼 Poster rasmini yuboring (yo'q bo'lsa \"-\" yozing).")


@router.message(AddMovieStates.waiting_poster, F.photo)
async def receive_movie_poster(message: Message, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    new_movie["poster_file_id"] = message.photo[-1].file_id
    await state.update_data(new_movie=new_movie)
    await _save_movie_and_finish(message, state, session)


@router.message(AddMovieStates.waiting_poster)
async def skip_movie_poster(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if message.text and message.text.strip() == "-":
        await _save_movie_and_finish(message, state, session)
    else:
        await message.answer("❌ Rasm yuboring yoki \"-\" deb yozing.")


async def _save_movie_and_finish(message: Message, state: FSMContext, session: AsyncSession) -> None:
    settings = get_settings()
    data = await state.get_data()
    new_movie = data.get("new_movie", {})
    content_type = ContentType(data.get("admin_content_type", ContentType.MOVIE.value))
    selected_genres = data.get("selected_genres", [])

    movie_repo = MovieRepository(session)
    movie = await movie_repo.create(
        code=new_movie["code"],
        title=new_movie["title"],
        content_type=content_type,
        channel_id=settings.storage_channel_id,
        channel_message_id=new_movie.get("channel_message_id"),
        year=new_movie.get("year"),
        country=new_movie.get("country"),
        duration=new_movie.get("duration"),
        language=new_movie.get("language"),
        description=new_movie.get("description"),
        poster_file_id=new_movie.get("poster_file_id"),
        added_by=message.from_user.id,
    )
    if selected_genres:
        categories = await CategoryRepository(session).get_many(selected_genres)
        await movie_repo.set_categories(movie, categories)

    await state.clear()
    label = SECTION_LABELS[content_type]
    await message.answer(f"✅ {label[2:]} muvaffaqiyatli qo'shildi!\n\n{format_movie_card(movie)}")


# ---------------------------------------------------------------------------
# Edit content flow
# ---------------------------------------------------------------------------


@router.callback_query(F.data.startswith("adm:edit:"))
async def start_edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    _, _, movie_id_str, field = callback.data.split(":")
    await state.update_data(edit_movie_id=int(movie_id_str), edit_field=field)
    await state.set_state(EditMovieStates.waiting_field_value)
    label = EDIT_FIELD_LABELS.get(field, field)
    if field == "poster":
        await callback.message.answer(f"🖼 Yangi poster rasmini yuboring.")
    else:
        await callback.message.answer(f"✍️ Yangi {label}ni kiriting.")
    await callback.answer()


@router.message(EditMovieStates.waiting_field_value, F.photo)
async def save_edit_poster(message: Message, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    if data.get("edit_field") != "poster":
        await message.answer("❌ Bu maydon uchun rasm kerak emas.")
        return
    await _apply_edit(message, state, session, message.photo[-1].file_id)


@router.message(EditMovieStates.waiting_field_value)
async def save_edit_text(message: Message, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    field = data.get("edit_field")
    if field == "poster":
        await message.answer("❌ Iltimos, rasm yuboring.")
        return

    value: object = message.text.strip()
    if field == "year":
        parsed = parse_year(value)
        if parsed is None:
            await message.answer("❌ Noto'g'ri yil formati.")
            return
        value = parsed
    await _apply_edit(message, state, session, value)


async def _apply_edit(message: Message, state: FSMContext, session: AsyncSession, value) -> None:
    data = await state.get_data()
    movie_id = data["edit_movie_id"]
    field = data["edit_field"]
    field_column = "poster_file_id" if field == "poster" else field

    movie_repo = MovieRepository(session)
    movie = await movie_repo.get(movie_id)
    if movie is None:
        await state.clear()
        await message.answer("❌ Kino topilmadi.")
        return

    await movie_repo.update_field(movie, field_column, value)
    await state.clear()
    await message.answer(f"✅ Yangilandi!\n\n{format_movie_card(movie)}", reply_markup=movie_detail_kb(movie))


# ---------------------------------------------------------------------------
# Delete content flow
# ---------------------------------------------------------------------------


@router.callback_query(F.data.startswith("adm:movie:delete:"))
async def confirm_delete_movie(callback: CallbackQuery) -> None:
    movie_id = int(callback.data.split(":")[-1])
    await callback.message.answer("🗑 Ushbu kinoni bazadan o'chirishni tasdiqlaysizmi?", reply_markup=confirm_delete_kb(movie_id))
    await callback.answer()


@router.callback_query(F.data.startswith("adm:movie:delete_confirm:"))
async def ask_delete_from_channel(callback: CallbackQuery) -> None:
    movie_id = int(callback.data.split(":")[-1])
    await callback.message.answer(
        "📢 Kanaldagi tegishli xabarni ham o'chirishni istaysizmi?",
        reply_markup=yes_no_kb(f"adm:movie:delchannel:{movie_id}:yes", f"adm:movie:delchannel:{movie_id}:no"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:movie:delchannel:"))
async def finalize_delete_movie(callback: CallbackQuery, session: AsyncSession) -> None:
    _, _, movie_id_str, choice = callback.data.split(":")
    movie_id = int(movie_id_str)
    movie_repo = MovieRepository(session)
    movie = await movie_repo.get(movie_id)
    if movie is None:
        await callback.answer("❌ Kino topilmadi.", show_alert=True)
        return

    if choice == "yes" and movie.channel_message_id:
        try:
            await callback.bot.delete_message(movie.channel_id, movie.channel_message_id)
        except Exception:
            pass

    await movie_repo.delete(movie_id)
    await callback.message.answer("✅ Kino bazadan o'chirildi.")
    await callback.answer()
