"""Main menu ReplyKeyboard."""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🧠 Начать чат"), KeyboardButton(text="⭐ Подписка")],
            [KeyboardButton(text="👤 Профиль"), KeyboardButton(text="📚 Возможности")],
            [KeyboardButton(text="💡 Идеи запросов")],
        ],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="Напиши сообщение или выбери кнопку",
    )
