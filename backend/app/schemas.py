from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class BookingStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"

class DoctorCreate(BaseModel):
    name: str
    specialization: Optional[str]

class DoctorRead(DoctorCreate):
    id: int

class SlotCreate(BaseModel):
    doctor_id: int
    start_time: datetime
    end_time: datetime

class SlotRead(SlotCreate):
    id: int

class BookingCreate(BaseModel):
    slot_id: int
    user_name: str

class BookingRead(BaseModel):
    id: int
    slot_id: int
    user_name: str
    status: BookingStatus
    created_at: datetime
    expires_at: Optional[datetime]
