from typing import Any, List
import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.crm import Lead, Quotation, User
from app.schemas.crm import (
    LeadCreate, LeadUpdate, LeadResponse,
    QuotationCreate, QuotationResponse
)
from app.api.deps import get_current_user, log_activity
from datetime import date

router = APIRouter()

# ==========================================
# PUBLIC ENDPOINTS (must be defined FIRST
# to avoid being caught by /{lead_id})
# ==========================================

@router.get("/public/quote/{token}", response_model=QuotationResponse)
def get_public_quotation(token: str, db: Session = Depends(get_db)) -> Any:
    """Public endpoint to view a quotation via magic link. Auto-expires if past due_date."""
    quotation = db.query(Quotation).filter(Quotation.token == token).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="Quotation link invalid or not found")

    # Enforce auto-expiration logic based on due date
    if quotation.due_date and quotation.due_date < date.today():
        quotation.status = "Expired"
        db.add(quotation)
        db.commit()
        raise HTTPException(status_code=410, detail="This quotation has expired.")

    # If it was just "Sent", opening the link changes it to "Viewed"
    if quotation.status == "Sent":
        quotation.status = "Viewed"
        db.add(quotation)
        db.commit()
        db.refresh(quotation)

    return quotation


@router.post("/public/quote/{token}/decision", response_model=QuotationResponse)
def submit_quotation_decision(token: str, decision: dict, db: Session = Depends(get_db)) -> Any:
    """Public endpoint for client to accept or reject the quotation."""
    quotation = db.query(Quotation).filter(Quotation.token == token).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="Quotation link invalid")

    if quotation.due_date and quotation.due_date < date.today():
        raise HTTPException(status_code=410, detail="This quotation has expired and cannot be updated.")

    new_status = decision.get("status")
    if new_status not in ["Accepted", "Rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status decision")

    quotation.status = new_status
    db.add(quotation)

    # Update lead status based on decision
    lead = db.query(Lead).filter(Lead.id == quotation.lead_id).first()
    if lead:
        if new_status == "Accepted":
            lead.status = "Closed Won"
        elif new_status == "Rejected":
            lead.status = "Closed Lost"
        db.add(lead)

    db.commit()
    db.refresh(quotation)
    return quotation


# ==========================================
# QUOTATION MANAGEMENT (before /{lead_id})
# ==========================================

@router.delete("/quotations/{quote_id}", status_code=204)
def delete_quotation(quote_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Revoke and delete a quotation."""
    quotation = db.query(Quotation).filter(Quotation.id == quote_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="Quotation not found")
    db.delete(quotation)
    db.commit()
    log_activity(db, current_user.id, "DELETED_QUOTATION", "Quotation", str(quote_id))
    return Response(status_code=204)


# ==========================================
# LEADS ENDPOINTS
# ==========================================

@router.get("/", response_model=List[LeadResponse])
def read_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Retrieve all leads."""
    return db.query(Lead).offset(skip).limit(limit).all()


@router.post("/", response_model=LeadResponse)
def create_lead(lead_in: LeadCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Create a new lead."""
    lead = Lead(**lead_in.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("/{lead_id}", response_model=LeadResponse)
def read_lead(lead_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Get a lead by ID."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: uuid.UUID, lead_in: LeadUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Update a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    for field, value in lead_in.model_dump(exclude_unset=True).items():
        setattr(lead, field, value)

    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.delete("/{lead_id}", status_code=204)
def delete_lead(lead_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete a lead and all its quotations."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(lead)
    db.commit()
    log_activity(db, current_user.id, "DELETED_LEAD", "Lead", str(lead_id))
    return Response(status_code=204)


@router.post("/{lead_id}/quotations", response_model=QuotationResponse)
def create_quotation(lead_id: uuid.UUID, quote_in: QuotationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Create a new quotation for a lead and auto-generate magic link token."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    quote_data = quote_in.model_dump()
    # Serialize particulars to plain dicts for JSON storage
    quote_data['particulars'] = [
        {"description": item["description"], "amount": item["amount"]}
        for item in quote_data.get('particulars', [])
    ]
    # Remove status from quote_data — we set it explicitly below
    quote_data.pop('status', None)

    quotation = Quotation(
        **quote_data,
        token=str(uuid.uuid4()),
        status="Sent"
    )
    db.add(quotation)

    # Auto-advance lead status
    lead.status = "Quotation Sent"
    db.add(lead)

    db.commit()
    db.refresh(quotation)
    return quotation


@router.get("/{lead_id}/quotations", response_model=List[QuotationResponse])
def read_lead_quotations(lead_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Any:
    """Get all quotations for a lead."""
    return db.query(Quotation).filter(Quotation.lead_id == lead_id).all()
