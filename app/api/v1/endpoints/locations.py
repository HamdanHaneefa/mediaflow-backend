from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.crm import Location, User
from app.schemas.crm import LocationResponse, LocationCreate, LocationUpdate

router = APIRouter()

@router.get("/", response_model=List[LocationResponse])
def read_locations(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Retrieve locations."""
    return db.query(Location).offset(skip).limit(limit).all()

@router.post("/", response_model=LocationResponse)
def create_location(
    *,
    db: Session = Depends(get_db),
    location_in: LocationCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Create new location."""
    location = Location(**location_in.model_dump())
    db.add(location)
    db.commit()
    db.refresh(location)
    return location

@router.put("/{id}", response_model=LocationResponse)
def update_location(
    *,
    db: Session = Depends(get_db),
    id: UUID,
    location_in: LocationUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Update a location."""
    location = db.query(Location).filter(Location.id == id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    update_data = location_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(location, field, value)
    db.add(location)
    db.commit()
    db.refresh(location)
    return location
