from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.core.database import get_db
from app.models.crm import AccountGroup
from app.schemas.crm import AccountGroupCreate, AccountGroupResponse, AccountGroupUpdate

router = APIRouter()

@router.get("/", response_model=List[AccountGroupResponse])
def get_account_groups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(AccountGroup).offset(skip).limit(limit).all()

@router.get("/{group_id}", response_model=AccountGroupResponse)
def get_account_group(group_id: UUID, db: Session = Depends(get_db)):
    group = db.query(AccountGroup).filter(AccountGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Account group not found")
    return group

@router.post("/", response_model=AccountGroupResponse, status_code=201)
def create_account_group(group: AccountGroupCreate, db: Session = Depends(get_db)):
    db_group = AccountGroup(**group.model_dump())
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group

@router.put("/{group_id}", response_model=AccountGroupResponse)
def update_account_group(group_id: UUID, group_update: AccountGroupUpdate, db: Session = Depends(get_db)):
    db_group = db.query(AccountGroup).filter(AccountGroup.id == group_id).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="Account group not found")

    update_data = group_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_group, key, value)

    db.commit()
    db.refresh(db_group)
    return db_group

@router.delete("/{group_id}", status_code=204)
def delete_account_group(group_id: UUID, db: Session = Depends(get_db)):
    db_group = db.query(AccountGroup).filter(AccountGroup.id == group_id).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="Account group not found")

    db.delete(db_group)
    db.commit()
    return None
