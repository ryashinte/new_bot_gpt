"""Capabilities: static screen, no API."""
from aiogram import Router, F
from aiogram.types import Message

router = Router()

CAPABILITIES_TEXT = (
    "📚 *Возможности AI*\n"
    "━━━━━━━━━━━━━━━━━━━━\n\n"
    "💬 *Диалог* — ответы на вопросы, беседа с памятью контекста\n\n"
    "✍️ *Тексты* — письма, посты, статьи, сценарии\n\n"
    "💡 *Идеи* — генерация идей для проектов и контента\n\n"
    "📊 *Анализ* — разбор ситуаций, плюсы и минусы\n\n"
    "📖 *Обучение* — объяснение сложного простым языком\n\n"
    "🎯 *Решения* — структурирование мыслей, варианты решений"
)


@router.message(F.text == "📚 Возможности")
async def capabilities(message: Message) -> None:
    await message.answer(CAPABILITIES_TEXT, parse_mode="Markdown")
