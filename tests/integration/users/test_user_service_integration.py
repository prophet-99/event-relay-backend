from datetime import date

from sqlalchemy.orm import Session

from app.users.schemas import UserCreate
from app.users.service import UserService


def test_create_user_returns_database_generated_created_at(db_session: Session) -> None:
    # Arrange
    user_service = UserService(db_session)
    user_request = UserCreate(
        name="Ada",
        last_name="Lovelace",
        birthday_date=date(year=1990, month=12, day=10),
        email="ada@example.com",
        password="secure12",
    )

    # Act
    user_response = user_service.create(user_request)

    # Assert
    assert user_response.created_at is not None
