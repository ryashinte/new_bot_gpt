"""Load or create user and attach to data."""
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from db.repositories import UserRepository


class UserMiddleware(BaseMiddleware):
    """Requires data['session']. Sets data['user'] and data['user_repo']."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        session = data.get("session")
        if not session:
            return await handler(event, data)
        user_id = None
        if hasattr(event, "from_user") and event.from_user:
            user_id = event.from_user.id
        elif hasattr(event, "message") and event.message and event.message.from_user:
            user_id = event.message.from_user.id
        elif hasattr(event, "callback_query") and event.callback_query and event.callback_query.from_user:
            user_id = event.callback_query.from_user.id
        if user_id is None:
            return await handler(event, data)
        repo = UserRepository(session)
        user = await repo.get_or_create(user_id)
        data["user"] = user
        data["user_repo"] = repo
        return await handler(event, data)
