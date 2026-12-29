from fastapi import FastAPI

app = FastAPI(title="ShopAssist")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
