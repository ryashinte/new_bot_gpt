"""Ideas (preset prompts) keyboard."""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from config.constants import IDEA_PROMPTS, FREE_IDEAS_COUNT


def get_ideas_keyboard(has_subscription: bool) -> ReplyKeyboardMarkup:
    """First 3 ideas for free users, all 15 for subscribers."""
    count = len(IDEA_PROMPTS) if has_subscription else FREE_IDEAS_COUNT
    buttons = []
    row = []
    for i, (text, _) in enumerate(IDEA_PROMPTS):
        if i >= count:
            break
        row.append(KeyboardButton(text=text))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([KeyboardButton(text="← В меню")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)
