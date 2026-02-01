"""Subscription: tariff list, description, payment (Stars), pre_checkout, success."""
from datetime import datetime

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.exceptions import TelegramBadRequest

from config.constants import (
    TARIFF_FREE,
    TARIFF_GPT_4,
    TARIFF_GPT_5,
    SUBSCRIPTION_PLANS,
)
from keyboards import (
    get_subscription_keyboard,
    get_tariff_confirm_keyboard,
    get_back_to_sub_keyboard,
)
from services.subscription_service import SubscriptionService

router = Router()

# --- Texts ---
SUB_LIST_TEXT = (
    "⭐ *Подписка*\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "Больше запросов, больше возможностей — без рекламы и ограничений.\n\n"
    "✨ *GPT-4.0* — 250 ⭐/неделя\n"
    "Идеально для повседневных задач: ответы, тексты, учёба, работа.\n\n"
    "🚀 *GPT-5.1* — 500 ⭐/неделя\n"
    "Мощный AI с памятью диалога: аналитика, стратегии, креатив.\n\n"
    "Оплата через Telegram Stars — быстро и безопасно. Выбери тариф ниже 👇"
)

DESC_GPT_4 = (
    "✨ *GPT-4.0* — надёжный AI для каждого дня\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "Это твой умный помощник: быстрый, точный и всегда под рукой в Telegram.\n\n"
    "✅ _Что умеет:_\n"
    "• Отвечать на любые вопросы — чётко и по делу\n"
    "• Писать тексты: посты, письма, описания, сценарии\n"
    "• Помогать с работой и учёбой — разбор тем, планы, конспекты\n"
    "• Объяснять сложное простым языком — как друг, а не учебник\n"
    "• Генерировать идеи для проектов, контента и решений\n\n"
    "💪 _Почему выбирают:_\n"
    "• 30 запросов в сутки — хватит с запасом\n"
    "• Ответы до 800 символов — лаконично и по существу\n"
    "• Работает стабильно и предсказуемо\n\n"
    "📊 _Тариф:_ 250 ⭐ за неделю. Подключи — и пользуйся без лимита бесплатного режима 👇"
)

DESC_GPT_5 = (
    "🚀 *GPT-5.1* — флагманский AI нового поколения\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "Самый мощный режим бота: глубже понимает контекст, рассуждает и помнит весь диалог.\n\n"
    "✅ _Что умеет:_\n"
    "• Понимать смысл запросов, а не только слова — меньше уточнений, точнее ответы\n"
    "• Анализировать и рассуждать по шагам — идеи, плюсы/минусы, стратегии\n"
    "• Держать контекст разговора — можно продолжать тему, уточнять, углублять\n"
    "• Помогать принимать решения — структурированные варианты и аргументы\n"
    "• Давать развёрнутые, «умные» ответы — до 1300 символов\n\n"
    "💪 _Почему выбирают:_\n"
    "• 40 запросов в сутки — максимум возможностей\n"
    "• Память диалога — бот не забывает, о чём вы говорили\n"
    "• Подходит для бизнеса, учёбы, креатива и сложных задач\n\n"
    "📊 _Тариф:_ 500 ⭐ за неделю. Топ-режим для тех, кто хочет больше от AI 👇"
)

PAYMENT_TITLE = "Подписка на тариф"
PAYMENT_DESCRIPTION = "Оплата подписки через Telegram Stars"


@router.message(F.text == "⭐ Подписка")
async def subscription_screen(message: Message, user, session) -> None:
    sub_svc = SubscriptionService(session)
    await sub_svc.deactivate_expired(message.from_user.id)
    await message.answer(
        SUB_LIST_TEXT,
        reply_markup=get_subscription_keyboard(),
        parse_mode="Markdown",
    )


@router.callback_query(F.data.startswith("tariff:"))
async def tariff_description(callback: CallbackQuery, user, session) -> None:
    tariff = callback.data.split(":", 1)[1]
    if tariff == TARIFF_GPT_4:
        text = DESC_GPT_4
    elif tariff == TARIFF_GPT_5:
        text = DESC_GPT_5
    else:
        await callback.answer("Неизвестный тариф")
        return
    try:
        await callback.message.edit_text(
            text,
            reply_markup=get_tariff_confirm_keyboard(tariff),
            parse_mode="Markdown",
        )
    except TelegramBadRequest:
        await callback.message.answer(
            text,
            reply_markup=get_tariff_confirm_keyboard(tariff),
            parse_mode="Markdown",
        )
    await callback.answer()


@router.callback_query(F.data == "sub:back")
async def sub_back(callback: CallbackQuery) -> None:
    try:
        await callback.message.edit_text(
            SUB_LIST_TEXT,
            reply_markup=get_subscription_keyboard(),
            parse_mode="Markdown",
        )
    except TelegramBadRequest:
        await callback.message.answer(
            SUB_LIST_TEXT,
            reply_markup=get_subscription_keyboard(),
            parse_mode="Markdown",
        )
    await callback.answer()


@router.callback_query(F.data.startswith("pay:"))
async def pay_tariff(callback: CallbackQuery, user, session) -> None:
    tariff = callback.data.split(":", 1)[1]
    if tariff not in (TARIFF_GPT_4, TARIFF_GPT_5):
        await callback.answer("Неизвестный тариф")
        return
    sub_svc = SubscriptionService(session)
    plan = sub_svc.get_plan(tariff)
    if not plan:
        await callback.answer("Тариф недоступен")
        return
    price_stars, _ = plan
    payload = sub_svc.payload_for_tariff(tariff)
    label = "GPT-4.0 — неделя" if tariff == TARIFF_GPT_4 else "GPT-5.1 — неделя"
    prices = [LabeledPrice(label=label, amount=price_stars)]
    try:
        await callback.message.answer_invoice(
            title=PAYMENT_TITLE,
            description=PAYMENT_DESCRIPTION,
            payload=payload,
            currency="XTR",
            prices=prices,
            provider_token="",  # Telegram Stars — пустой токен
        )
    except Exception as e:
        await callback.answer(f"Ошибка: {e!s}", show_alert=True)
        return
    await callback.answer()


@router.pre_checkout_query()
async def pre_checkout(pre_checkout: PreCheckoutQuery, session) -> None:
    sub_svc = SubscriptionService(session)
    tariff = sub_svc.tariff_from_payload(pre_checkout.invoice_payload)
    if tariff:
        await pre_checkout.answer(ok=True)
    else:
        await pre_checkout.answer(ok=False, error_message="Неизвестный тариф")


@router.message(F.successful_payment)
async def successful_payment(message: Message, session) -> None:
    sub_svc = SubscriptionService(session)
    payload = message.successful_payment.invoice_payload
    tariff = sub_svc.tariff_from_payload(payload)
    if not tariff:
        await message.answer("Оплата получена, но тариф не распознан. Напиши в поддержку.")
        return
    until = await sub_svc.activate_subscription(message.from_user.id, tariff)
    name = "GPT-4.0" if tariff == TARIFF_GPT_4 else "GPT-5.1"
    await message.answer(
        f"✅ *Готово!*\n\nПодписка *{name}* активна до *{until.strftime('%d.%m.%Y')}*\n\nМожешь пользоваться чатом по тарифу 👇",
        parse_mode="Markdown",
    )
