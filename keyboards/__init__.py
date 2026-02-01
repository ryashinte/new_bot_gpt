from .main import get_main_keyboard
from .subscription import get_subscription_keyboard, get_tariff_confirm_keyboard, get_back_to_sub_keyboard
from .ideas import get_ideas_keyboard
from .settings import get_settings_keyboard, get_style_keyboard

__all__ = [
    "get_main_keyboard",
    "get_subscription_keyboard",
    "get_tariff_confirm_keyboard",
    "get_back_to_sub_keyboard",
    "get_ideas_keyboard",
    "get_settings_keyboard",
    "get_style_keyboard",
]
