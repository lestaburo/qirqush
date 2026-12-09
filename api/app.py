from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes.forecast import router as forecast_router
from api.routes.user import router as user_router

app = FastAPI(title="Weather Assistant API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)
app.include_router(forecast_router)


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


miniapp_dir = Path(__file__).resolve().parent.parent / "miniapp"
if miniapp_dir.exists():
    app.mount("/", StaticFiles(directory=str(miniapp_dir), html=True), name="miniapp")
