from fastapi import APIRouter, Depends, HTTPException
from . import schemas, crud, models
from .database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

router = APIRouter()

@router.post("/admin/doctors", response_model=schemas.DoctorRead)
async def create_doctor(d: schemas.DoctorCreate, db: AsyncSession = Depends(get_db)):
    doc = await crud.create_doctor(db, d.name, d.specialization)
    return schemas.DoctorRead.from_orm(doc)

@router.post("/admin/slots", response_model=schemas.SlotRead)
async def create_slot(s: schemas.SlotCreate, db: AsyncSession = Depends(get_db)):
    try:
        slot = await crud.create_slot(db, s)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return schemas.SlotRead.from_orm(slot)

@router.get("/slots", response_model=List[schemas.SlotRead])
async def list_slots(db: AsyncSession = Depends(get_db)):
    q = await db.execute(models.Slot.__table__.select().order_by(models.Slot.start_time))
    slots = q.scalars().all()
    return [schemas.SlotRead.from_orm(s) for s in slots]

@router.post("/bookings", response_model=schemas.BookingRead)
async def make_booking(b: schemas.BookingCreate, db: AsyncSession = Depends(get_db)):
    try:
        bk = await crud.create_booking(db, b)
        return schemas.BookingRead.from_orm(bk)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/bookings/{booking_id}/confirm", response_model=schemas.BookingRead)
async def confirm_booking(booking_id: int, db: AsyncSession = Depends(get_db)):
    bk = await crud.confirm_booking(db, booking_id)
    if bk is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return schemas.BookingRead.from_orm(bk)
