from fastapi import FastAPI

from app.config import settings
from app.routers import auth, categories, transactions

is_dev = settings.app_env == "development"

# A documentação interativa só existe em desenvolvimento
app = FastAPI(
    title="fino API",
    docs_url="/docs" if is_dev else None,
    redoc_url=None,
    openapi_url="/openapi.json" if is_dev else None,
)

app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(auth.router)


@app.get("/health")
def health():
    return {"status": "ok"}