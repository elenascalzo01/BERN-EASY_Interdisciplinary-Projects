from fastapi import FastAPI

app = FastAPI(title="BERN-EASY backend", version="0.1.0")


@app.get("/health")
def health():
    """Simple check that the backend is alive."""
    return {"status": "ok"}