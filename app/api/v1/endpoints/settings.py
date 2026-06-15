from fastapi import APIRouter, Depends
from app.api.deps import get_current_user, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.crm import SystemSettings
from app.schemas.crm import SystemSettingsResponse, SystemSettingsUpdate

router = APIRouter(dependencies=[Depends(get_current_user)])

@router.get("/", response_model=SystemSettingsResponse)
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(SystemSettings).filter(SystemSettings.id == 1).first()
    if not settings:
        # Create default settings if it doesn't exist
        settings = SystemSettings()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.put("/", response_model=SystemSettingsResponse)
def update_settings(settings_update: SystemSettingsUpdate, db: Session = Depends(get_db)):
    settings = db.query(SystemSettings).filter(SystemSettings.id == 1).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)
    
    update_data = settings_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(settings, key, value)

    db.commit()
    db.refresh(settings)
    return settings
