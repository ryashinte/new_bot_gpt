"""Admin-only commands: reset limits."""
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from config import settings
from db.repositories import UsageRepository

router = Router()


def _is_admin(user_id: int) -> bool:
    return settings.ADMIN_ID and user_id == settings.ADMIN_ID


@router.message(Command("reset_limits"))
async def cmd_reset_limits(message: Message, session) -> None:
    if not _is_admin(message.from_user.id):
        await message.answer("Нет доступа.")
        return
    repo = UsageRepository(session)
    updated = await repo.reset_today(message.from_user.id)
    if updated:
        await message.answer("✅ Лимиты за сегодня сброшены для тебя.")
    else:
        await message.answer("✅ У тебя и так 0 запросов за сегодня.")


@router.message(Command("reset_limits_all"))
async def cmd_reset_limits_all(message: Message, session) -> None:
    if not _is_admin(message.from_user.id):
        await message.answer("Нет доступа.")
        return
    repo = UsageRepository(session)
    count = await repo.reset_today_all()
    await message.answer(f"✅ Лимиты за сегодня сброшены у всех. Обновлено записей: {count}.")
