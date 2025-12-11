import asyncio
from .database import AsyncSessionLocal
from .crud import expire_pending_bookings

async def expiry_worker(interval_seconds: int = 30):
    while True:
        try:
            async with AsyncSessionLocal() as db:
                expired = await expire_pending_bookings(db)
                if expired:
                    print(f"Expired {expired} pending bookings")
        except Exception as e:
            print("Expiry worker error:", e)
        await asyncio.sleep(interval_seconds)
