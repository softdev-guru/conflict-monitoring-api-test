from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    feedbacks: Mapped[list['Feedback']] = relationship(back_populates='user', cascade='all, delete-orphan')


class ConflictData(Base):
    __tablename__ = 'conflict_data'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country: Mapped[str] = mapped_column(String(120), nullable=False)
    admin1: Mapped[str] = mapped_column(String(120), nullable=False)
    population: Mapped[int | None] = mapped_column(Integer, nullable=True)
    events: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)

    feedbacks: Mapped[list['Feedback']] = relationship(back_populates='conflict', cascade='all, delete-orphan')


Index('ix_conflict_country', ConflictData.country)
Index('ix_conflict_country_admin1', ConflictData.country, ConflictData.admin1)


class Feedback(Base):
    __tablename__ = 'feedback'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    conflict_id: Mapped[int] = mapped_column(ForeignKey('conflict_data.id', ondelete='CASCADE'), nullable=False, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user: Mapped['User'] = relationship(back_populates='feedbacks')
    conflict: Mapped['ConflictData'] = relationship(back_populates='feedbacks')


class CountryRiskScoreCache(Base):
    __tablename__ = 'country_risk_score_cache'

    country: Mapped[str] = mapped_column(String(120), primary_key=True)
    avg_score: Mapped[float] = mapped_column(Float, nullable=False)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


Index('ix_cache_country', CountryRiskScoreCache.country)
