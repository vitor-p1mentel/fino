import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.config import settings


def get_current_user_id() -> uuid.UUID:
    """TEMPORÁRIO (Fase 2): a Fase 3 troca isto pela autenticação real.

    Só funciona em desenvolvimento e com DEV_USER_ID definido.
    """
    if settings.app_env != "development" or settings.dev_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autenticado"
        )
    return settings.dev_user_id


CurrentUserId = Annotated[uuid.UUID, Depends(get_current_user_id)]