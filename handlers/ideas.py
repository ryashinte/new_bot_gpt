"""Ideas: preset prompts; free = 3, subscribed = 15. On click — send as chat message."""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from config.constants import IDEA_PROMPTS, FREE_IDEAS_COUNT, TARIFF_FREE
from keyboards import get_ideas_keyboard, get_subscription_keyboard
from db.repositories import DialogRepository
from services.openai_service import OpenAIService
from services.usage_service import UsageService

router = Router()

PAYWALL_IDEAS = (
    "🔒 Чтобы открыть все 15 идей — оформи подписку 👇"
)


@router.message(F.text == "💡 Идеи запросов")
async def ideas_screen(message: Message, user) -> None:
    has_sub = user.is_subscription_active() and user.tariff != "free"
    hint = ""
    if not has_sub:
        hint = "\n\n_Лимит 5 запросов действует только в «Начать чат». Здесь можно пользоваться свободно._"
    await message.answer(
        "💡 *Идеи запросов*\n\nВыбери готовый запрос или нажми «← В меню» 👇" + hint,
        reply_markup=get_ideas_keyboard(has_sub),
        parse_mode="Markdown",
    )


def _idea_index(text: str) -> int | None:
    for i, (prompt, _) in enumerate(IDEA_PROMPTS):
        if prompt == text:
            return i
    return None


def _can_use_idea(index: int, has_sub: bool) -> bool:
    if index is None:
        return False
    if has_sub:
        return True
    return index < FREE_IDEAS_COUNT


@router.message(F.text.in_([p[0] for p in IDEA_PROMPTS]))
async def idea_selected(message: Message, user, session, state: FSMContext) -> None:
    # If we're in chat state, treat as normal message; else use as prompt
    current = await state.get_state()
    if current and "chat" in current:
        return  # let chat handler process

    idx = _idea_index(message.text)
    has_sub = user.is_subscription_active() and user.tariff != "free"
    if not _can_use_idea(idx, has_sub):
        await message.answer(
            PAYWALL_IDEAS,
            reply_markup=get_subscription_keyboard(),
            parse_mode="Markdown",
        )
        return

    usage_svc = UsageService(session)
    can, effective, limit = await usage_svc.can_make_request(message.from_user.id)
    # Лимит 5 запросов только для «Начать чат». В «Идеи» для free не считаем.
    if effective != TARIFF_FREE and not can:
        await message.answer(
            "Лимит запросов на сегодня исчерпан. Подожди до завтра или оформи подписку.",
            reply_markup=get_subscription_keyboard(),
        )
        return

    prompt_text = IDEA_PROMPTS[idx][0]
    if effective != TARIFF_FREE:
        await usage_svc.record_request(message.from_user.id)
    dialog_repo = DialogRepository(session)
    history = await dialog_repo.get_history(message.from_user.id)

    openai_svc = OpenAIService()
    try:
        reply = await openai_svc.chat(
            tariff=effective,
            user_message=prompt_text,
            history=history,
            response_style=user.response_style,
        )
    except Exception as e:
        await message.answer(f"Ошибка: {e!s}")
        return

    await message.answer(reply)

    await dialog_repo.add_message(message.from_user.id, "user", prompt_text)
    await dialog_repo.add_message(message.from_user.id, "assistant", reply)
