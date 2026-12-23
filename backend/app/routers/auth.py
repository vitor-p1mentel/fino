from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.db import DbSession
from app.deps import SESSION_COOKIE, CurrentUser
from app.models import AuthSession, User
from app.schemas import LoginIn, RegisterIn, UserOut
from app.security import (
    DUMMY_HASH,
    hash_password,
    hash_token,
    needs_rehash,
    new_session_token,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, db: DbSession):
    if not settings.registration_open:
        raise HTTPException(status_code=403, detail="Cadastro desativado")

    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        display_name=data.display_name,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # E-mail já cadastrado (a unicidade é garantida pelo banco)
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Não foi possível criar a conta com estes dados"
        ) from None
    return user


@router.post("/login", response_model=UserOut)
def login(data: LoginIn, response: Response, db: DbSession):
    user = db.scalar(select(User).where(User.email == data.email))

    # Verifica sempre um hash, mesmo se o e-mail não existir (tempo parecido)
    hash_to_check = user.password_hash if user else DUMMY_HASH
    password_ok = verify_password(hash_to_check, data.password)
    if user is None or not password_ok:
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(data.password)

    token = new_session_token()
    ttl = timedelta(hours=settings.session_ttl_hours)
    db.add(
        AuthSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=datetime.now(UTC) + ttl,
        )
    )
    db.commit()

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=int(ttl.total_seconds()),
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    db: DbSession,
    fino_session: Annotated[str | None, Cookie()] = None,
):
    if fino_session:
        db.execute(
            delete(AuthSession).where(AuthSession.token_hash == hash_token(fino_session))
        )
        db.commit()
    response.delete_cookie(
        key=SESSION_COOKIE,
        path="/",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user