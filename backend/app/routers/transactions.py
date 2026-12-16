import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import DbSession
from app.deps import CurrentUserId
from app.models import Category, Transaction
from app.schemas import TransactionIn, TransactionOut, TransactionPage

router = APIRouter(prefix="/transactions", tags=["transactions"])


def to_out(tx: Transaction, category: Category) -> TransactionOut:
    return TransactionOut(
        id=tx.id,
        kind=tx.kind,
        category=category.slug,
        amount_cents=tx.amount_cents,
        description=tx.description,
        payment_method=tx.payment_method,
        occurred_at=tx.occurred_at,
    )


def resolve_category(db: Session, data: TransactionIn) -> Category:
    category = db.scalar(select(Category).where(Category.slug == data.category))
    if category is None:
        raise HTTPException(status_code=422, detail="Categoria inválida")
    if category.kind == "expense" and data.payment_method is None:
        raise HTTPException(
            status_code=422,
            detail="Forma de pagamento é obrigatória para despesas",
        )
    return category


def fetch_owned(
    db: Session, user_id: uuid.UUID, transaction_id: uuid.UUID
) -> tuple[Transaction, Category]:
    row = db.execute(
        select(Transaction, Category)
        .join(Category, Category.id == Transaction.category_id)
        .where(Transaction.id == transaction_id, Transaction.user_id == user_id)
    ).one_or_none()
    if row is None:
        # 404 (e não 403): não revelar que o registro existe para outro usuário
        raise HTTPException(status_code=404, detail="Lançamento não encontrado")
    tx, category = row
    return tx, category


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(data: TransactionIn, db: DbSession, user_id: CurrentUserId):
    category = resolve_category(db, data)
    tx = Transaction(
        user_id=user_id,
        category_id=category.id,
        kind=category.kind,
        amount_cents=data.amount_cents,
        description=data.description,
        payment_method=data.payment_method,
        occurred_at=data.occurred_at,
    )
    db.add(tx)
    db.commit()
    return to_out(tx, category)


@router.get("", response_model=TransactionPage)
def list_transactions(
    db: DbSession,
    user_id: CurrentUserId,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    kind: Literal["expense", "income"] | None = None,
):
    filters = [Transaction.user_id == user_id]
    if kind is not None:
        filters.append(Transaction.kind == kind)

    total = db.scalar(select(func.count()).select_from(Transaction).where(*filters))
    rows = db.execute(
        select(Transaction, Category)
        .join(Category, Category.id == Transaction.category_id)
        .where(*filters)
        .order_by(Transaction.occurred_at.desc(), Transaction.id)
        .limit(limit)
        .offset(offset)
    ).all()
    return TransactionPage(
        items=[to_out(tx, category) for tx, category in rows],
        total=total or 0,
        limit=limit,
        offset=offset,
    )


@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(transaction_id: uuid.UUID, db: DbSession, user_id: CurrentUserId):
    tx, category = fetch_owned(db, user_id, transaction_id)
    return to_out(tx, category)


@router.put("/{transaction_id}", response_model=TransactionOut)
def update_transaction(
    transaction_id: uuid.UUID,
    data: TransactionIn,
    db: DbSession,
    user_id: CurrentUserId,
):
    tx, _ = fetch_owned(db, user_id, transaction_id)
    category = resolve_category(db, data)
    tx.category_id = category.id
    tx.kind = category.kind
    tx.amount_cents = data.amount_cents
    tx.description = data.description
    tx.payment_method = data.payment_method
    tx.occurred_at = data.occurred_at
    db.commit()
    return to_out(tx, category)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: uuid.UUID, db: DbSession, user_id: CurrentUserId
):
    tx, _ = fetch_owned(db, user_id, transaction_id)
    db.delete(tx)
    db.commit()
