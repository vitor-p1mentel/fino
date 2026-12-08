from fastapi import FastAPI

app = FastAPI(title="fino API")


@app.get("/health")
def health():
    return {"status": "ok"}