from app.core.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from app.models.user import User
from app.services.auth_service import authenticate_user, ensure_default_admin


def test_default_admin_is_created_with_hashed_password(db_session):
    ensure_default_admin(db_session)

    user = db_session.query(User).filter_by(username=DEFAULT_ADMIN_USERNAME).one()

    assert user.password_hash != DEFAULT_ADMIN_PASSWORD
    assert authenticate_user(db_session, DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD)
    assert authenticate_user(db_session, DEFAULT_ADMIN_USERNAME, "wrong") is None
