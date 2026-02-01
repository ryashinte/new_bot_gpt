"""Settings keyboards."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config.constants import STYLE_BRIEF, STYLE_DETAILED


def get_settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Стиль ответов", callback_data="settings:style")],
        [InlineKeyboardButton(text="Очистить контекст", callback_data="settings:clear_context")],
        [InlineKeyboardButton(text="О боте", callback_data="settings:about")],
    ])


def get_style_keyboard(current_style: str) -> InlineKeyboardMarkup:
    brief = "✅ кратко" if current_style == STYLE_BRIEF else "кратко"
    detailed = "✅ подробно" if current_style == STYLE_DETAILED else "подробно"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=brief, callback_data="style:brief")],
        [InlineKeyboardButton(text=detailed, callback_data="style:detailed")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="settings:back")],
    ])
