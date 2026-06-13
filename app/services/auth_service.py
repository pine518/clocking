from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from app.core.security import hash_password, verify_password
from app.models.user import User


def ensure_default_admin(db: Session) -> None:
    user = db.scalar(select(User).where(User.username == DEFAULT_ADMIN_USERNAME))
    if user:
        return

    db.add(
        User(
            username=DEFAULT_ADMIN_USERNAME,
            password_hash=hash_password(DEFAULT_ADMIN_PASSWORD),
            is_active=True,
        )
    )
    db.commit()


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.username == username))
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
