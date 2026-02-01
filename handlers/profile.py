"""Profile: tariff, subscription_until, usage today."""
from aiogram import Router, F
from aiogram.types import Message

from config.constants import TARIFF_FREE, TARIFF_GPT_4, TARIFF_GPT_5
from db.repositories import UsageRepository
from services.subscription_service import SubscriptionService

router = Router()


def _tariff_display_name(tariff: str) -> str:
    if tariff == TARIFF_GPT_4:
        return "GPT-4.0"
    if tariff == TARIFF_GPT_5:
        return "GPT-5.1"
    return "Бесплатный"


@router.message(F.text == "👤 Профиль")
async def profile(message: Message, user, session) -> None:
    sub_svc = SubscriptionService(session)
    expired = await sub_svc.deactivate_expired(message.from_user.id)
    if expired:
        user = await sub_svc.user_repo.get_or_create(message.from_user.id)

    usage_repo = UsageRepository(session)
    used = await usage_repo.get_usage_today(message.from_user.id)

    lines = [
        "👤 *Профиль*",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
        f"📊 Запросов сегодня: *{used}*",
        "",
    ]
    if user.subscription_until and user.is_subscription_active():
        name = _tariff_display_name(user.tariff)
        lines.append(f"📅 *Подписка:* {name}")
        lines.append(f"   до *{user.subscription_until.strftime('%d.%m.%Y')}*")
    else:
        lines.append("📅 *Подписка:* нет")
        if user.tariff != TARIFF_FREE and not user.is_subscription_active():
            lines.append("   _Истекла — продли в разделе «Подписка»_")
    await message.answer("\n".join(lines), parse_mode="Markdown")
