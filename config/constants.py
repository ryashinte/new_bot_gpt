"""Tariffs, limits and static texts."""

# Tariff names (internal)
TARIFF_FREE = "free"
TARIFF_GPT_4 = "gpt_4"
TARIFF_GPT_5 = "gpt_5"

# Limits per tariff: (daily_requests, max_output_chars, save_context)
TARIFF_LIMITS = {
    TARIFF_FREE: (5, 1000, True),
    TARIFF_GPT_4: (30, 800, True),
    TARIFF_GPT_5: (40, 1300, True),
}

# OpenAI model per tariff (internal mapping)
OPENAI_MODEL = {
    TARIFF_FREE: "gpt-4.1",
    TARIFF_GPT_4: "gpt-4.1",
    TARIFF_GPT_5: "gpt-4.0",
}

# Subscription: (price in Telegram Stars, period_days)
SUBSCRIPTION_PLANS = {
    TARIFF_GPT_4: (250, 7),   # 250 Stars / week
    TARIFF_GPT_5: (500, 7),   # 500 Stars / week
}

# Payload prefix for invoice (to identify tariff)
INVOICE_PREFIX = "sub:"

# Response style
STYLE_BRIEF = "brief"
STYLE_DETAILED = "detailed"

# Ideas: (text, available for free users — first 3 only)
IDEA_PROMPTS = [
    ("Помоги принять решение", True),
    ("Разбери мою ситуацию", True),
    ("Напиши продающий текст", True),
    ("Сделай пост для Telegram", False),
    ("Перепиши текст красиво", False),
    ("Придумай идею для бизнеса", False),
    ("Составь план действий", False),
    ("Объясни сложную тему просто", False),
    ("Сделай краткий конспект", False),
    ("Найди плюсы и минусы", False),
    ("Задай мне правильные вопросы", False),
    ("Помоги структурировать мысли", False),
    ("Придумай название или слоган", False),
    ("Дай совет в ситуации", False),
    ("Помоги с креативом", False),
]

FREE_IDEAS_COUNT = 3
