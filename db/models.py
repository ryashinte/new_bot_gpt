"""SQLAlchemy models."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tariff: Mapped[str] = mapped_column(String(20), default="free")
    subscription_active: Mapped[bool] = mapped_column(Boolean, default=False)
    subscription_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    response_style: Mapped[str] = mapped_column(String(20), default="detailed")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def is_subscription_active(self) -> bool:
        if not self.subscription_active or not self.subscription_until:
            return False
        return self.subscription_until > datetime.utcnow()


class Usage(Base):
    __tablename__ = "usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.user_id"), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False)  # date as datetime 00:00:00
    requests_used: Mapped[int] = mapped_column(Integer, default=0)

    def __repr__(self):
        return f"Usage(user_id={self.user_id}, date={self.date}, requests_used={self.requests_used})"


class Dialog(Base):
    __tablename__ = "dialogs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.user_id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # system, user, assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
