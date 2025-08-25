import os
from contextlib import contextmanager
from typing import Iterator

from sqlmodel import SQLModel, Session, create_engine


def get_database_url() -> str:
	default_path = "sqlite:///./data/app.db"
	return os.getenv("DATABASE_URL", default_path)


def create_db_engine():
	database_url = get_database_url()
	connect_args = {}
	if database_url.startswith("sqlite"):
		connect_args = {"check_same_thread": False}
	return create_engine(database_url, echo=False, connect_args=connect_args)


engine = create_db_engine()


def init_db() -> None:
	# Import models to ensure tables are registered
	from . import models  # noqa: F401
	SQLModel.metadata.create_all(engine)


@contextmanager
def get_session() -> Iterator[Session]:
	session = Session(engine)
	try:
		yield session
	finally:
		session.close()


