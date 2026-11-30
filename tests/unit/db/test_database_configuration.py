from types import SimpleNamespace
from unittest.mock import patch

from app.db.database import get_database_url


def test_database_url_comes_from_settings() -> None:
    settings = SimpleNamespace(database_url="sqlite+pysqlite:////app/data/qa.db")

    with patch("app.db.database.get_app_settings", return_value=settings):
        assert get_database_url() == "sqlite+pysqlite:////app/data/qa.db"
