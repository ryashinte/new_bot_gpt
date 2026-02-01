"""Settings: style, clear context, about."""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from config.constants import STYLE_BRIEF, STYLE_DETAILED
from keyboards import get_settings_keyboard, get_style_keyboard

router = Router()

SETTINGS_TEXT = "⚙️ **Настройки**\n\nВыбери пункт:"
ABOUT_TEXT = (
    "**О боте**\n\n"
    "AI-ассистент на базе GPT. Есть бесплатный режим и платные тарифы с большими лимитами.\n"
    "Подписка оплачивается через Telegram Stars (⭐)."
)


@router.message(F.text == "⚙️ Настройки")
async def settings_screen(message: Message) -> None:
    await message.answer(SETTINGS_TEXT, reply_markup=get_settings_keyboard(), parse_mode="Markdown")


@router.callback_query(F.data == "settings:style")
async def settings_style(callback: CallbackQuery, user) -> None:
    await callback.message.edit_text(
        "Стиль ответов:",
        reply_markup=get_style_keyboard(user.response_style),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("style:"))
async def set_style(callback: CallbackQuery, user, user_repo) -> None:
    style = callback.data.split(":", 1)[1]
    if style not in (STYLE_BRIEF, STYLE_DETAILED):
        await callback.answer("Неизвестный стиль")
        return
    await user_repo.set_response_style(callback.from_user.id, style)
    await callback.message.edit_text(
        f"Стиль ответов: **{'кратко' if style == STYLE_BRIEF else 'подробно'}**",
        reply_markup=get_style_keyboard(style),
        parse_mode="Markdown",
    )
    await callback.answer("Сохранено")


@router.callback_query(F.data == "settings:back")
async def settings_back(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        SETTINGS_TEXT,
        reply_markup=get_settings_keyboard(),
        parse_mode="Markdown",
    )
    await callback.answer()


@router.callback_query(F.data == "settings:clear_context")
async def clear_context(callback: CallbackQuery, session) -> None:
    from db.repositories import DialogRepository
    repo = DialogRepository(session)
    await repo.clear(callback.from_user.id)
    await callback.message.edit_text(
        "Контекст диалога очищен.",
        reply_markup=get_settings_keyboard(),
    )
    await callback.answer("Готово")


@router.callback_query(F.data == "settings:about")
async def about(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        ABOUT_TEXT,
        reply_markup=get_settings_keyboard(),
        parse_mode="Markdown",
    )
    await callback.answer()
