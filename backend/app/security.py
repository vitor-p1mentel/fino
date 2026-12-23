import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# Argon2id com os parâmetros padrão recomendados da biblioteca
_hasher = PasswordHasher()

# Hash de uma senha falsa: usado quando o e-mail não existe, para o login
# gastar o mesmo tempo nos dois casos e não revelar quais e-mails têm conta
DUMMY_HASH = _hasher.hash("senha-falsa-so-para-igualar-o-tempo")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)


def new_session_token() -> str:
    # 32 bytes aleatórios, impossíveis de adivinhar
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()