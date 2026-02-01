"""Start and main menu."""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart

from keyboards import get_main_keyboard

router = Router()


def _user_display_name(user) -> str:
    """Имя для приветствия: first_name или @username или «друг»."""
    if user.first_name:
        return user.first_name.strip()
    if user.username:
        return f"@{user.username}"
    return "друг"


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    name = _user_display_name(message.from_user)
    welcome = (
        f"👋 *Привет, {name}*\n\n"
        "Ты общаешься с *GPT-5.1* — умным AI-ассистентом нового поколения.\n\n"
        "Он помогает думать быстрее, писать лучше и решать задачи точнее.\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🧠 *Что умеет:*\n"
        "• Ответы на любые вопросы\n"
        "• Тексты: посты, письма, сценарии\n"
        "• Работа, бизнес, обучение\n"
        "• Объяснения простым языком\n"
        "• Идеи, планы, стратегии\n"
        "• Диалог с памятью контекста\n\n"
        "⚡ *Почему удобно:*\n"
        "• Быстро и по делу\n"
        "• Понимает смысл, не только слова\n"
        "• Работает 24/7 в Telegram\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔒 *Больше возможностей* — по подписке, оплата через Telegram Stars ⭐\n\n"
        "👇 Нажми *«🧠 Начать чат»*, чтобы попробовать"
    )
    await message.answer(welcome, reply_markup=get_main_keyboard(), parse_mode="Markdown")


@router.message(F.text.in_(["◀️ В главное меню", "← В меню"]))
async def back_to_main(message: Message) -> None:
    await message.answer("📱 Главное меню", reply_markup=get_main_keyboard())
