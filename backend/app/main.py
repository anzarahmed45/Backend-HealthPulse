import asyncio
from fastapi import FastAPI
from .api import router
from .database import engine, Base
from .workers import expiry_worker

app = FastAPI(title="CareQueue - Doctor Appointments")
app.include_router(router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    asyncio.create_task(expiry_worker(30))
