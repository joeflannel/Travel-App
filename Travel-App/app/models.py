from __future__ import annotations

from datetime import datetime, date, timedelta
from typing import Optional

from sqlmodel import SQLModel, Field


class Deck(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	name: str = Field(index=True)
	description: Optional[str] = None
	created_at: datetime = Field(default_factory=datetime.utcnow)


class Card(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	deck_id: int = Field(foreign_key="deck.id", index=True)
	front: str  # target word or phrase
	back: str  # translation or meaning
	example_sentence: Optional[str] = None
	translation: Optional[str] = None

	# SM-2 fields
	ease_factor: float = Field(default=2.5)
	interval_days: int = Field(default=0)
	repetitions: int = Field(default=0)
	due_date: date = Field(default_factory=lambda: datetime.utcnow().date())

	created_at: datetime = Field(default_factory=datetime.utcnow)
	updated_at: datetime = Field(default_factory=datetime.utcnow)


class ReviewLog(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	card_id: int = Field(foreign_key="card.id", index=True)
	reviewed_at: datetime = Field(default_factory=datetime.utcnow)
	quality: int
	previous_ease: float
	new_ease: float
	previous_interval: int
	new_interval: int


