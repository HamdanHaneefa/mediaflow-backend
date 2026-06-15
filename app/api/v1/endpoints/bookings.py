from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from uuid import UUID
from datetime import datetime

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.crm import Booking, User, Location, Contact, Project
from app.schemas.crm import BookingResponse, BookingCreate, BookingUpdate

router = APIRouter()

def check_overlap(db: Session, location_id: UUID, start_time: datetime, end_time: datetime, exclude_booking_id: Optional[UUID] = None) -> bool:
    """Check if the given time slot overlaps with an existing confirmed booking for the location."""
    query = db.query(Booking).filter(
        Booking.location_id == location_id,
        Booking.status == "Confirmed",
        Booking.start_time < end_time,
        Booking.end_time > start_time
    )
    if exclude_booking_id:
        query = query.filter(Booking.id != exclude_booking_id)
    return query.first() is not None

@router.get("/", response_model=List[BookingResponse])
def read_bookings(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    location_id: Optional[UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Retrieve bookings.
    """
    query = db.query(Booking)
    if location_id:
        query = query.filter(Booking.location_id == location_id)
    if start_date:
        query = query.filter(Booking.end_time >= start_date)
    if end_date:
        query = query.filter(Booking.start_time <= end_date)
    
    bookings = query.offset(skip).limit(limit).all()
    return bookings

@router.post("/", response_model=BookingResponse)
def create_booking(
    *,
    db: Session = Depends(get_db),
    booking_in: BookingCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Create new booking.
    """
    if booking_in.start_time >= booking_in.end_time:
        raise HTTPException(status_code=400, detail="End time must be after start time")
        
    if booking_in.status == "Confirmed" and check_overlap(db, booking_in.location_id, booking_in.start_time, booking_in.end_time):
        raise HTTPException(status_code=400, detail="This time slot overlaps with an existing booking.")
        
    booking = Booking(**booking_in.model_dump())
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.put("/{id}", response_model=BookingResponse)
def update_booking(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    booking_in: BookingUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update a booking.
    """
    booking = db.query(Booking).filter(Booking.id == id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    update_data = booking_in.model_dump(exclude_unset=True)
    
    # Check overlaps if time or status or location changes
    new_start = update_data.get("start_time", booking.start_time)
    new_end = update_data.get("end_time", booking.end_time)
    new_status = update_data.get("status", booking.status)
    new_loc = update_data.get("location_id", booking.location_id)
    
    if new_start >= new_end:
        raise HTTPException(status_code=400, detail="End time must be after start time")
        
    if new_status == "Confirmed" and check_overlap(db, new_loc, new_start, new_end, exclude_booking_id=booking.id):
        raise HTTPException(status_code=400, detail="This time slot overlaps with an existing booking.")
        
    for field, value in update_data.items():
        setattr(booking, field, value)
        
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.delete("/{id}")
def delete_booking(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Delete a booking.
    """
    booking = db.query(Booking).filter(Booking.id == id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    db.delete(booking)
    db.commit()
    return {"ok": True}
