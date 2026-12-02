from unittest.mock import patch

from fastapi.testclient import TestClient

from app.db.database import SqlAlchemyBase
from app.main import app


def test_lifespan_does_not_create_database_schema() -> None:
    with (
        patch.object(SqlAlchemyBase.metadata, "create_all") as create_all,
        TestClient(app),
    ):
        pass

    create_all.assert_not_called()
