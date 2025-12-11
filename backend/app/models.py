from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import relationship
import enum
from .database import Base

class BookingStatus(str, enum.Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"

class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    specialization = Column(String, nullable=True)
    slots = relationship("Slot", back_populates="doctor")

class Slot(Base):
    __tablename__ = "slots"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    capacity = Column(Integer, default=1)
    doctor = relationship("Doctor", back_populates="slots")
    __table_args__ = (UniqueConstraint('doctor_id', 'start_time', name='u_doctor_start'),)

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    user_name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
