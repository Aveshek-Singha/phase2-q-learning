from time import time

from sqlalchemy import Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.domain.enums import Status


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "items"
    id: Mapped[str] = mapped_column(primary_key=True)
    text: Mapped[str]
    page_title: Mapped[str]
    page_url: Mapped[str]
    source: Mapped[str]
    captured_at: Mapped[str]
    created_at: Mapped[float] = mapped_column(default=time)


class Job(Base):
    __tablename__ = "mirror_jobs"
    __table_args__ = (Index("due", "status", "next_attempt_at"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[str] = mapped_column(index=True)
    operation: Mapped[str]
    payload_json: Mapped[str | None]
    status: Mapped[str] = mapped_column(default=Status.PENDING)
    attempts: Mapped[int] = mapped_column(default=0)
    next_attempt_at: Mapped[float | None] = mapped_column(default=time)
    last_error: Mapped[str | None]
    created_at: Mapped[float] = mapped_column(default=time)
    updated_at: Mapped[float] = mapped_column(default=time, onupdate=time)
