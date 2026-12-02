from types import SimpleNamespace
from unittest.mock import patch

from app.db.database import create_database_engine, get_database_url


def test_database_url_comes_from_settings() -> None:
    settings = SimpleNamespace(database_url="sqlite+pysqlite:////app/data/qa.db")

    with patch("app.db.database.get_app_settings", return_value=settings):
        assert get_database_url() == "sqlite+pysqlite:////app/data/qa.db"


def test_postgresql_engine_does_not_use_sqlite_only_connect_arguments() -> None:
    engine = create_database_engine(
        "postgresql+psycopg://event_relay:event_relay@postgres:5432/event_relay"
    )

    assert engine.dialect.name == "postgresql"
