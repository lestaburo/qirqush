from datetime import UTC, datetime, time

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    timezone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    notify_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    notify_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    comfort_offset: Mapped[int] = mapped_column(Integer, default=0)
    evening_feedback_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    comfort_offset: Mapped[int] = mapped_column(Integer, default=0)
    evening_feedback_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    language: Mapped[str] = mapped_column(String(8), default="en")

    outfit_logs: Mapped[list[OutfitLog]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class OutfitLog(Base):
    __tablename__ = "outfit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    city: Mapped[str] = mapped_column(String(100))
    feels_like: Mapped[float] = mapped_column(Float)
    temp_max: Mapped[float] = mapped_column(Float)
    recommended_top: Mapped[str] = mapped_column(String(120))
    feedback: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    feedback_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped[User] = relationship(back_populates="outfit_logs")
