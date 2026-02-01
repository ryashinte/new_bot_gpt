"""Chat FSM and OpenAI request flow."""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config.constants import TARIFF_FREE, TARIFF_LIMITS
from keyboards import get_main_keyboard, get_subscription_keyboard
from db.repositories import UsageRepository, DialogRepository
from services.openai_service import OpenAIService
from services.usage_service import UsageService

router = Router()


class ChatStates(StatesGroup):
    waiting_message = State()


FREE_LIMIT_TEXT = (
    "🆓 *Бесплатно:* 5 запросов в сутки — только здесь в чате.\n\n"
    "Когда 5 сообщений израсходуешь — предложим подписку 👇"
)
PAYWALL_TEXT = (
    "⏳ *Лимит чата на сегодня исчерпан*\n\n"
    "Завтра счётчик обновится. Или оформи подписку — больше запросов 👇"
)


@router.message(F.text == "🧠 Начать чат")
async def start_chat(message: Message, state: FSMContext, user, session) -> None:
    usage_svc = UsageService(session)
    can, effective, limit = await usage_svc.can_make_request(message.from_user.id)
    if not can:
        await message.answer(
            PAYWALL_TEXT,
            reply_markup=get_subscription_keyboard(),
            parse_mode="Markdown",
        )
        return
    await state.set_state(ChatStates.waiting_message)
    if effective == TARIFF_FREE:
        await message.answer(FREE_LIMIT_TEXT, reply_markup=get_main_keyboard(), parse_mode="Markdown")
    else:
        await message.answer("✨ Пиши — я на связи.", reply_markup=get_main_keyboard())


@router.message(ChatStates.waiting_message, F.text == "/menu")
@router.message(ChatStates.waiting_message, F.text.in_(["◀️ В главное меню", "← В меню"]))
async def chat_exit(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("📱 Главное меню", reply_markup=get_main_keyboard())


@router.message(ChatStates.waiting_message, F.text)
async def chat_message(message: Message, state: FSMContext, user, session) -> None:
    usage_svc = UsageService(session)
    can, effective, limit = await usage_svc.can_make_request(message.from_user.id)
    if not can:
        await state.clear()
        await message.answer(
            PAYWALL_TEXT,
            reply_markup=get_subscription_keyboard(),
        )
        return

    text = (message.text or "").strip()
    if not text:
        await message.answer("Напиши текст сообщения.")
        return

    usage_repo = UsageRepository(session)
    dialog_repo = DialogRepository(session)
    openai_svc = OpenAIService()

    await usage_svc.record_request(message.from_user.id)

    history = await dialog_repo.get_history(message.from_user.id)

    try:
        reply = await openai_svc.chat(
            tariff=effective,
            user_message=text,
            history=history,
            response_style=user.response_style,
        )
    except Exception as e:
        await message.answer(f"Ошибка при запросе к AI: {e!s}")
        return

    await message.answer(reply)

    await dialog_repo.add_message(message.from_user.id, "user", text)
    await dialog_repo.add_message(message.from_user.id, "assistant", reply)

    used = await usage_repo.get_usage_today(message.from_user.id)
    if used >= limit:
        await message.answer(
            f"⏳ Лимит на сегодня ({limit} запросов) исчерпан. Завтра обновится или оформи подписку 👇",
            reply_markup=get_subscription_keyboard(),
        )
