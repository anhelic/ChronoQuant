from fastapi import FastAPI

from app.auth.router import router as auth_router

app = FastAPI(title="Backend API")
app.include_router(auth_router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
