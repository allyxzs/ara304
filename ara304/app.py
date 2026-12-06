from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .solver import ModelError, solve_model

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="ARA 304 — Optima", version="1.0.0", description="Otimizador gráfico de programação linear em duas variáveis")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class ModelPayload(BaseModel):
    sense: str = Field(max_length=16)
    objective: dict
    constraints: list[dict]

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "agent": "ARA 304", "version": "1.0.0"}

@app.post("/api/optimize")
def optimize(payload: ModelPayload):
    try:
        return solve_model(payload.model_dump())
    except ModelError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
