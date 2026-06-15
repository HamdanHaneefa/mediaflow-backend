from typing import Any, List
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.models.crm import ProjectAsset
from app.schemas.crm import ProjectAssetCreate, ProjectAssetUpdate, ProjectAssetResponse

router = APIRouter(dependencies=[Depends(get_current_user)])

@router.get("/", response_model=List[ProjectAssetResponse])
def read_assets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve assets.
    """
    assets = db.query(ProjectAsset).offset(skip).limit(limit).all()
    return assets

@router.post("/", response_model=ProjectAssetResponse)
def create_asset(
    *,
    db: Session = Depends(get_db),
    asset_in: ProjectAssetCreate
) -> Any:
    """
    Create new asset.
    """
    asset = ProjectAsset(**asset_in.dict())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset

@router.put("/{asset_id}", response_model=ProjectAssetResponse)
def update_asset(
    *,
    db: Session = Depends(get_db),
    asset_id: UUID,
    asset_in: ProjectAssetUpdate
) -> Any:
    """
    Update an asset.
    """
    asset = db.query(ProjectAsset).filter(ProjectAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    update_data = asset_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(asset, field, value)
        
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset

@router.delete("/{asset_id}")
def delete_asset(
    *,
    db: Session = Depends(get_db),
    asset_id: UUID
) -> Any:
    """
    Delete an asset.
    """
    asset = db.query(ProjectAsset).filter(ProjectAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    db.delete(asset)
    db.commit()
    return {"status": "success"}
