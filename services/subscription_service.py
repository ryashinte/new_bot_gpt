"""Subscription and Telegram Stars payment handling."""
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from config.constants import (
    TARIFF_FREE,
    TARIFF_GPT_4,
    TARIFF_GPT_5,
    SUBSCRIPTION_PLANS,
    INVOICE_PREFIX,
)
from db.repositories import UserRepository


class SubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)

    def get_plan(self, tariff: str) -> tuple[int, int] | None:
        """(price_stars, period_days) or None for free."""
        return SUBSCRIPTION_PLANS.get(tariff)

    def payload_for_tariff(self, tariff: str) -> str:
        return f"{INVOICE_PREFIX}{tariff}"

    def tariff_from_payload(self, payload: str) -> str | None:
        if not payload.startswith(INVOICE_PREFIX):
            return None
        t = payload[len(INVOICE_PREFIX) :].strip()
        return t if t in (TARIFF_GPT_4, TARIFF_GPT_5) else None

    async def activate_subscription(self, user_id: int, tariff: str) -> datetime:
        """Set subscription active until now + plan period. Return subscription_until."""
        plan = self.get_plan(tariff)
        if not plan:
            raise ValueError(f"Unknown tariff: {tariff}")
        _, period_days = plan
        until = datetime.utcnow() + timedelta(days=period_days)
        await self.user_repo.set_subscription(user_id, tariff, until, active=True)
        return until

    async def deactivate_expired(self, user_id: int) -> bool:
        """If subscription expired, set user to free. Return True if was expired."""
        user = await self.user_repo.get_or_create(user_id)
        if not user.subscription_until or user.subscription_until <= datetime.utcnow():
            if user.tariff != TARIFF_FREE:
                await self.user_repo.set_free(user_id)
                return True
        return False
