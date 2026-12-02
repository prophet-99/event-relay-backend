from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import SqlAlchemyBase

if TYPE_CHECKING:
    from app.notifications.models import Notification
    from app.schedules.models import Schedule


class User(SqlAlchemyBase):
    __tablename__ = "users"

    # SQLite autoincrements INTEGER primary keys by default.
    # Explicit AUTOINCREMENT guarantees that an automatically generated ID
    # is never reused after its row has been deleted.
    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    birthday_date: Mapped[date] = mapped_column(Date, nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(length=254), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    must_change_password: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    schedules: Mapped[list["Schedule"]] = relationship(
        "Schedule", back_populates="user"
    )
    notifications: Mapped[list["Notification"]] = relationship("Notification")
