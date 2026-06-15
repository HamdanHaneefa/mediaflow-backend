from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List
from uuid import UUID
import uuid

from app.core.database import get_db
from app.api.deps import get_current_user, User
from app.models.crm import AssetReview, Project, ProjectAsset, Contact, ReviewComment
from app.schemas.crm import (
    AssetReviewCreate, AssetReviewUpdate, AssetReviewResponse, 
    ReviewCommentCreate, ReviewCommentResponse
)
from pydantic import BaseModel

router = APIRouter()

@router.post("/", response_model=AssetReviewResponse, status_code=201)
def create_asset_review(review_in: AssetReviewCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    review_data = review_in.model_dump()
    if not review_data.get("review_link"):
        review_data["review_link"] = str(uuid.uuid4())
        
    db_review = AssetReview(**review_data)
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    
    # Reload with relations
    return db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    ).filter(AssetReview.id == db_review.id).first()

@router.get("/", response_model=List[AssetReviewResponse])
def read_asset_reviews(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    )
    if project_id:
        query = query.filter(AssetReview.project_id == project_id)
    
    reviews = query.order_by(AssetReview.created_at.desc()).offset(skip).limit(limit).all()
    return reviews

@router.get("/{review_id}", response_model=AssetReviewResponse)
def read_asset_review(review_id: UUID, db: Session = Depends(get_db)):
    review = db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    ).filter(AssetReview.id == review_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review

@router.put("/{review_id}", response_model=AssetReviewResponse)
def update_asset_review(
    review_id: UUID, 
    review_in: AssetReviewUpdate, 
    db: Session = Depends(get_db)
):
    review = db.query(AssetReview).filter(AssetReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
        
    update_data = review_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)
        
    db.commit()
    db.refresh(review)
    
    return db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    ).filter(AssetReview.id == review_id).first()

@router.delete("/{review_id}", status_code=204)
def delete_asset_review(review_id: UUID, db: Session = Depends(get_db)):
    review = db.query(AssetReview).filter(AssetReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
        
    db.delete(review)
    db.commit()
    return None

# ==========================================
# PUBLIC API FOR CLIENT PORTAL
# ==========================================

@router.get("/public/{token}", response_model=AssetReviewResponse)
def get_public_review(token: str, db: Session = Depends(get_db)):
    review = db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    ).filter(AssetReview.review_link == token).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review link invalid or expired")
    return review

class PublicDecision(BaseModel):
    status: str

@router.post("/public/{token}/decision", response_model=AssetReviewResponse)
def public_review_decision(token: str, decision: PublicDecision, db: Session = Depends(get_db)):
    review = db.query(AssetReview).filter(AssetReview.review_link == token).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review link invalid")
        
    if decision.status not in ["Approved", "Changes Requested"]:
        raise HTTPException(status_code=400, detail="Invalid decision status")
        
    review.status = decision.status
    db.commit()
    
    return db.query(AssetReview).options(
        joinedload(AssetReview.asset),
        joinedload(AssetReview.project),
        joinedload(AssetReview.reviewer),
        joinedload(AssetReview.comments)
    ).filter(AssetReview.review_link == token).first()

@router.post("/public/{token}/comments", response_model=ReviewCommentResponse)
def add_public_comment(token: str, comment_in: ReviewCommentCreate, db: Session = Depends(get_db)):
    review = db.query(AssetReview).filter(AssetReview.review_link == token).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review link invalid")
        
    db_comment = ReviewComment(**comment_in.model_dump())
    db_comment.review_id = review.id
    # Override commenter to ensure security if needed, or leave it to the request if they are logged in.
    # For a public link, the reviewer_id can be the default.
    if not db_comment.commenter_id:
        db_comment.commenter_id = review.reviewer_id
        
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment
