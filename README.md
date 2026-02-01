# Telegram AI-ассистент (GPT + Telegram Stars)

Production-ready бот: бесплатный режим и два платных тарифа, оплата через Telegram Stars.

## Стек

- Python 3.11+
- aiogram 3.x
- OpenAI Chat Completions
- SQLite по умолчанию (можно заменить на PostgreSQL)
- FSM, чистая архитектура

## Структура проекта

```
config/          # Настройки и константы (тарифы, лимиты)
db/              # Модели, сессия, репозитории (users, usage, dialogs)
handlers/        # Обработчики: start, chat, subscription, profile, capabilities, ideas, settings
keyboards/       # Reply и Inline клавиатуры
middlewares/     # DbSession, User
services/        # OpenAI, Usage, Subscription
main.py          # Точка входа
```

## Запуск

```bash
# Перейти в каталог проекта
cd /Users/te/new_bot_gpt

# (опционально) Виртуальное окружение
python3.11 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Зависимости (один раз)
pip install -r requirements.txt

# Запуск бота (читает BOT_TOKEN и OPENAI_API_KEY из .env)
python3 main.py
```

Одна команда из любой директории:
```bash
cd /Users/te/new_bot_gpt && python3 main.py
```

Для PostgreSQL: `DATABASE_URL=postgresql://user:pass@host/db` (нужен `asyncpg`).

## Пример вызова OpenAI API

В `services/openai_service.py`:

```python
response = await self._client.chat.completions.create(
    model=model,           # gpt-4.1 / gpt-4.0 по тарифу
    messages=messages,     # system + history + user
    max_tokens=max_tokens, # по лимиту символов тарифа
    temperature=0.7,
)
content = response.choices[0].message.content or ""
# обрезка по max_chars тарифа
```

## Тарифы

| Уровень   | Модель   | Запросов/день | Символов | Контекст |
|----------|----------|----------------|----------|----------|
| FREE     | gpt-4.1  | 3              | 1000     | нет      |
| GPT-4.0   | gpt-4.1  | 30             | 800      | нет      |
| GPT-5.1   | gpt-4.0  | 40             | 1300     | да       |

Оплата: GPT-4.0 — 250 ⭐/неделя, GPT-5.1 — 500 ⭐/неделя (Telegram Stars).
