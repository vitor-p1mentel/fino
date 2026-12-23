import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import select

from app.db import DbSession
from app.models import AuthSession, User
from app.security import hash_token

SESSION_COOKIE = "fino_session"


def get_current_user(
    db: DbSession,
    # O nome do parâmetro é o nome do cookie
    fino_session: Annotated[str | None, Cookie()] = None,
) -> User:
    user = None
    if fino_session:
        user = db.scalar(
            select(User)
            .join(AuthSession, AuthSession.user_id == User.id)
            .where(
                AuthSession.token_hash == hash_token(fino_session),
                AuthSession.expires_at > datetime.now(UTC),
            )
        )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autenticado"
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_user_id(user: CurrentUser) -> uuid.UUID:
    return user.id


CurrentUserId = Annotated[uuid.UUID, Depends(get_current_user_id)]