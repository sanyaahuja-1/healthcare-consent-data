from fastapi import FastAPI
from app.api import router as api_router
from app.db import database
app = FastAPI(title="Consent Service (FastAPI)")
app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
