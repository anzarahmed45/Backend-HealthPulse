from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, text
from . import models, schemas
from datetime import datetime, timedelta

async def create_doctor(db: AsyncSession, name: str, specialization: str = None):
    doc = models.Doctor(name=name, specialization=specialization)
    db.add(doc)
    await db.flush()
    await db.commit()
    await db.refresh(doc)
    return doc

async def create_slot(db: AsyncSession, slot: schemas.SlotCreate):
    sl = models.Slot(doctor_id=slot.doctor_id, start_time=slot.start_time, end_time=slot.end_time, capacity=1)
    db.add(sl)
    await db.flush()
    await db.commit()
    await db.refresh(sl)
    return sl

async def get_slot(db: AsyncSession, slot_id: int):
    q = select(models.Slot).where(models.Slot.id == slot_id)
    r = await db.execute(q)
    return r.scalar_one_or_none()

async def count_confirmed_bookings(db: AsyncSession, slot_id: int):
    q = select(func.count()).select_from(models.Booking).where(
        models.Booking.slot_id == slot_id, models.Booking.status == models.BookingStatus.CONFIRMED
    )
    r = await db.execute(q)
    return r.scalar_one()

async def create_booking(db: AsyncSession, booking: schemas.BookingCreate, expiry_seconds: int = 120):
    async with db.begin():
        lock_sql = text("SELECT pg_advisory_xact_lock(:key)")
        await db.execute(lock_sql.bindparams(key=booking.slot_id))

        slot = await get_slot(db, booking.slot_id)
        if slot is None:
            raise ValueError("Slot not found")

        confirmed = await count_confirmed_bookings(db, booking.slot_id)
        if confirmed >= slot.capacity:
            b = models.Booking(slot_id=booking.slot_id, user_name=booking.user_name, status=models.BookingStatus.FAILED)
            db.add(b)
            await db.flush()
            await db.refresh(b)
            return b

        expires_at = datetime.utcnow() + timedelta(seconds=expiry_seconds)
        b = models.Booking(slot_id=booking.slot_id, user_name=booking.user_name,
                           status=models.BookingStatus.PENDING, expires_at=expires_at)
        db.add(b)
        await db.flush()
        await db.refresh(b)
        return b

async def confirm_booking(db: AsyncSession, booking_id: int):
    async with db.begin():
        q = select(models.Booking).where(models.Booking.id == booking_id).with_for_update()
        r = await db.execute(q)
        booking = r.scalar_one_or_none()
        if booking is None:
            return None
        if booking.status != models.BookingStatus.PENDING:
            return booking
        confirmed = await count_confirmed_bookings(db, booking.slot_id)
        slot = await get_slot(db, booking.slot_id)
        if confirmed >= slot.capacity:
            booking.status = models.BookingStatus.FAILED
        else:
            booking.status = models.BookingStatus.CONFIRMED
        await db.flush()
        await db.refresh(booking)
        return booking

async def expire_pending_bookings(db: AsyncSession):
    async with db.begin():
        now = datetime.utcnow()
        q = select(models.Booking).where(models.Booking.status == models.BookingStatus.PENDING,
                                         models.Booking.expires_at <= now).with_for_update()
        r = await db.execute(q)
        to_expire = r.scalars().all()
        for b in to_expire:
            b.status = models.BookingStatus.FAILED
            db.add(b)
    return len(to_expire)
