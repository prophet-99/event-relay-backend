from datetime import date

from sqlalchemy.orm import Session

from app.users.models import User
from app.users.schemas import UserCreate, UserUpdate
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


def test_get_all_returns_enabled_users(
    db_session: Session, existing_user: User
) -> None:
    # Arrange
    user_service = UserService(db_session)

    # Act
    users = user_service.get_all()

    # Assert
    assert [user.id for user in users] == [existing_user.id]


def test_get_by_id_returns_existing_user(
    db_session: Session, existing_user: User
) -> None:
    # Arrange
    user_service = UserService(db_session)

    # Act
    user_response = user_service.get_by_id(existing_user.id)

    # Assert
    assert user_response.id == existing_user.id
    assert user_response.email == existing_user.email


def test_update_persists_user_changes(
    db_session: Session, existing_user: User
) -> None:
    # Arrange
    user_service = UserService(db_session)
    user_request = UserUpdate(name="Updated")

    # Act
    user_response = user_service.update(existing_user.id, user_request)

    # Assert
    db_session.refresh(existing_user)
    assert user_response.name == "Updated"
    assert existing_user.name == "Updated"


def test_delete_disables_user_and_hides_it_from_get_all(
    db_session: Session, existing_user: User
) -> None:
    # Arrange
    user_service = UserService(db_session)

    # Act
    user_response = user_service.delete(existing_user.id)

    # Assert
    db_session.refresh(existing_user)
    assert user_response.is_enabled is False
    assert existing_user.is_enabled is False
    assert user_service.get_all() == []
