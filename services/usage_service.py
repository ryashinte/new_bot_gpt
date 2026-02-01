"""Daily usage and limits check."""
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from config.constants import TARIFF_FREE, TARIFF_LIMITS
from db.repositories import UserRepository, UsageRepository


class UsageService:
    """Check daily limit and increment usage."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.usage_repo = UsageRepository(session)

    def _effective_tariff(self, tariff: str, subscription_active: bool) -> str:
        if not subscription_active or tariff == TARIFF_FREE:
            return TARIFF_FREE
        return tariff

    def _daily_limit(self, tariff: str) -> int:
        limits = TARIFF_LIMITS.get(tariff, TARIFF_LIMITS[TARIFF_FREE])
        return limits[0]

    async def can_make_request(self, user_id: int) -> tuple[bool, str, int]:
        """
        Returns (allowed, effective_tariff, daily_limit).
        If not allowed, effective_tariff is still returned for message.
        """
        user = await self.user_repo.get_or_create(user_id)
        effective = self._effective_tariff(user.tariff, user.is_subscription_active())
        limit = self._daily_limit(effective)
        used = await self.usage_repo.get_usage_today(user_id)
        return (used < limit, effective, limit)

    async def record_request(self, user_id: int) -> int:
        """Increment today's usage; return new total for today."""
        return await self.usage_repo.increment_today(user_id)
