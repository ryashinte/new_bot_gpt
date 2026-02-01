"""Subscription and tariff keyboards."""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config.constants import TARIFF_GPT_4, TARIFF_GPT_5, SUBSCRIPTION_PLANS


def get_subscription_keyboard() -> InlineKeyboardMarkup:
    price_4, _ = SUBSCRIPTION_PLANS[TARIFF_GPT_4]
    price_5, _ = SUBSCRIPTION_PLANS[TARIFF_GPT_5]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"✨ GPT-4.0  ·  {price_4} ⭐/нед", callback_data=f"tariff:{TARIFF_GPT_4}")],
        [InlineKeyboardButton(text=f"🚀 GPT-5.1  ·  {price_5} ⭐/нед", callback_data=f"tariff:{TARIFF_GPT_5}")],
    ])


def get_tariff_confirm_keyboard(tariff: str) -> InlineKeyboardMarkup:
    if tariff == TARIFF_GPT_4:
        label = "🔓 Подключить GPT-4.0"
    else:
        label = "🚀 Подключить GPT-5.1"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"pay:{tariff}")],
        [InlineKeyboardButton(text="← К тарифам", callback_data="sub:back")],
    ])


def get_back_to_sub_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← К подписке", callback_data="sub:back")],
    ])
