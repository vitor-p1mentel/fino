import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

PaymentMethod = Literal["pix", "cash", "debit", "credit"]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]
# Inteiro estrito (rejeita "100" e 10.5), maior que zero, até R$ 1 bilhão
AmountCents = Annotated[int, Field(strict=True, gt=0, le=100_000_000_000)]


class TransactionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str  # slug, ex.: "food"
    amount_cents: AmountCents
    description: Description
    payment_method: PaymentMethod | None = None
    occurred_at: AwareDatetime


class TransactionOut(BaseModel):
    id: uuid.UUID
    kind: str
    category: str
    amount_cents: int
    description: str
    payment_method: str | None
    occurred_at: datetime


class TransactionPage(BaseModel):
    items: list[TransactionOut]
    total: int
    limit: int
    offset: int


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    name: str
    kind: str