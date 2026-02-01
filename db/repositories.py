"""Data access layer."""
from datetime import datetime

from sqlalchemy import select, and_, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from config.constants import TARIFF_FREE
from db.models import User, Usage, Dialog


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create(self, user_id: int) -> User:
        result = await self.session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(user_id=user_id)
            self.session.add(user)
            await self.session.flush()
        return user

    async def get(self, user_id: int) -> User | None:
        result = await self.session.execute(select(User).where(User.user_id == user_id))
        return result.scalar_one_or_none()

    async def set_subscription(
        self,
        user_id: int,
        tariff: str,
        until: datetime,
        active: bool = True,
    ) -> None:
        user = await self.get_or_create(user_id)
        user.tariff = tariff
        user.subscription_until = until
        user.subscription_active = active
        await self.session.flush()

    async def set_free(self, user_id: int) -> None:
        user = await self.get_or_create(user_id)
        user.tariff = TARIFF_FREE
        user.subscription_active = False
        user.subscription_until = None
        await self.session.flush()

    async def set_response_style(self, user_id: int, style: str) -> None:
        user = await self.get_or_create(user_id)
        user.response_style = style
        await self.session.flush()


class UsageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _today(self) -> datetime:
        return datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    async def get_usage_today(self, user_id: int) -> int:
        today = self._today()
        result = await self.session.execute(
            select(Usage.requests_used).where(
                and_(Usage.user_id == user_id, Usage.date == today)
            )
        )
        row = result.scalar_one_or_none()
        return row if row is not None else 0

    async def increment_today(self, user_id: int) -> int:
        today = self._today()
        result = await self.session.execute(
            select(Usage).where(
                and_(Usage.user_id == user_id, Usage.date == today)
            )
        )
        usage = result.scalar_one_or_none()
        if usage is None:
            usage = Usage(user_id=user_id, date=today, requests_used=0)
            self.session.add(usage)
            await self.session.flush()
        usage.requests_used += 1
        await self.session.flush()
        return usage.requests_used

    async def reset_today(self, user_id: int) -> bool:
        """Обнулить счётчик запросов за сегодня для пользователя. Возвращает True, если была запись."""
        today = self._today()
        result = await self.session.execute(
            select(Usage).where(
                and_(Usage.user_id == user_id, Usage.date == today)
            )
        )
        usage = result.scalar_one_or_none()
        if usage is None:
            return False
        usage.requests_used = 0
        await self.session.flush()
        return True

    async def reset_today_all(self) -> int:
        """Обнулить счётчики запросов за сегодня у всех пользователей. Возвращает количество обновлённых записей."""
        today = self._today()
        result = await self.session.execute(
            update(Usage).where(Usage.date == today).values(requests_used=0)
        )
        await self.session.flush()
        return result.rowcount


class DialogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_message(self, user_id: int, role: str, content: str) -> None:
        msg = Dialog(user_id=user_id, role=role, content=content)
        self.session.add(msg)
        await self.session.flush()

    async def get_history(self, user_id: int, limit: int = 20) -> list[tuple[str, str]]:
        result = await self.session.execute(
            select(Dialog.role, Dialog.content)
            .where(Dialog.user_id == user_id)
            .order_by(Dialog.created_at.desc())
            .limit(limit)
        )
        rows = result.all()
        return [(r[0], r[1]) for r in reversed(rows)]

    async def clear(self, user_id: int) -> None:
        await self.session.execute(delete(Dialog).where(Dialog.user_id == user_id))
        await self.session.flush()
