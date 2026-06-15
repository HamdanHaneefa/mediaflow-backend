from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime, date
from uuid import UUID

# ==========================================
# CONTACT SCHEMAS
# ==========================================
class ContactBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    role: str = "Client"  # Client, Vendor, Freelancer, Partner
    status: str = "Active"  # Active, Inactive, Prospect
    notes: Optional[str] = None
    tags: List[str] = []

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None

class ContactResponse(ContactBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# PROJECT SCHEMAS
# ==========================================
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None
    type: str  # Commercial, Documentary, Music Video, Corporate, Social Media
    status: str = "Active"  # Active, On Hold, Completed, Cancelled
    phase: str = "Pre-production"  # Pre-production, Production, Post-production, Delivered
    client_id: Optional[UUID] = None
    budget: Optional[float] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    team_members: List[str] = []  # List of contact UUIDs (strings)

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    phase: Optional[str] = None
    client_id: Optional[UUID] = None
    budget: Optional[float] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    team_members: Optional[List[str]] = None

class ProjectResponse(ProjectBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    client: Optional[ContactResponse] = None  # Lazy-loaded / embedded contact details

    class Config:
        from_attributes = True

# ==========================================
# TASK SCHEMAS
# ==========================================
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: str = "To Do"  # To Do, In Progress, In Review, Completed
    project_id: UUID
    assigned_to: Optional[UUID] = None
    due_date: Optional[date] = None
    priority: str = "Medium"  # High, Medium, Low
    type: str = "Creative"  # Creative, Technical, Administrative

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    project_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None
    due_date: Optional[date] = None
    priority: Optional[str] = None
    type: Optional[str] = None

class TaskResponse(TaskBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    assignee: Optional[ContactResponse] = None  # Embedded assignee

    class Config:
        from_attributes = True

# ==========================================
# ACCOUNT GROUP SCHEMAS
# ==========================================
class AccountGroupBase(BaseModel):
    name: str
    type: str  # Income, Expense, Asset, Liability
    is_active: bool = True
    description: Optional[str] = None

class AccountGroupCreate(AccountGroupBase):
    pass

class AccountGroupUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    is_active: Optional[bool] = None
    description: Optional[str] = None

class AccountGroupResponse(AccountGroupBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# TRANSACTION SCHEMAS
# ==========================================
class TransactionBase(BaseModel):
    type: str  # INCOME, EXPENSE
    amount: float
    date: date
    description: Optional[str] = None
    group_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    contact_id: Optional[UUID] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    type: Optional[str] = None
    amount: Optional[float] = None
    date: Optional[date] = None
    description: Optional[str] = None
    group_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    contact_id: Optional[UUID] = None

class TransactionResponse(TransactionBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    project: Optional[ProjectResponse] = None
    account_group: Optional[AccountGroupResponse] = None

    class Config:
        from_attributes = True

# ==========================================
# SETTINGS SCHEMAS
# ==========================================
class SystemSettingsBase(BaseModel):
    agency_name: str
    agency_address: Optional[str] = None
    tax_id: Optional[str] = None
    default_currency: str
    theme_preference: str
    email_notifications: bool

class SystemSettingsUpdate(BaseModel):
    agency_name: Optional[str] = None
    agency_address: Optional[str] = None
    tax_id: Optional[str] = None
    default_currency: Optional[str] = None
    theme_preference: Optional[str] = None
    email_notifications: Optional[bool] = None

class SystemSettingsResponse(SystemSettingsBase):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# ASSET SCHEMAS
# ==========================================
class ProjectAssetBase(BaseModel):
    name: str
    description: Optional[str] = None
    file_url: str
    file_type: str  # Video, Image, Document, Audio, Other
    file_size: Optional[int] = None
    thumbnail_url: Optional[str] = None
    version: int = 1
    status: str = "Draft"  # Draft, Pending Review, Approved, Rejected, Final
    uploaded_by: Optional[str] = None
    project_id: Optional[UUID] = None

class ProjectAssetCreate(ProjectAssetBase):
    pass

class ProjectAssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    thumbnail_url: Optional[str] = None
    version: Optional[int] = None
    status: Optional[str] = None
    project_id: Optional[UUID] = None

class ProjectAssetResponse(ProjectAssetBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# REVIEW COMMENT SCHEMAS
# ==========================================
class ReviewCommentBase(BaseModel):
    review_id: UUID
    asset_id: UUID
    commenter_id: Optional[UUID] = None
    comment_text: str
    timestamp_marker: Optional[float] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None
    priority: str = "Medium"  # Low, Medium, High, Critical
    status: str = "Open"  # Open, Addressed, Resolved
    parent_comment_id: Optional[UUID] = None

class ReviewCommentCreate(ReviewCommentBase):
    pass

class ReviewCommentUpdate(BaseModel):
    comment_text: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None

class ReviewCommentResponse(ReviewCommentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    commenter: Optional[ContactResponse] = None

    class Config:
        from_attributes = True

# ==========================================
# ASSET REVIEW SCHEMAS
# ==========================================
class AssetReviewBase(BaseModel):
    asset_id: UUID
    project_id: UUID
    reviewer_id: Optional[UUID] = None
    status: str = "Pending"  # Pending, In Review, Approved, Rejected, Changes Requested
    deadline: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    review_link: Optional[str] = None
    notes: Optional[str] = None

class AssetReviewCreate(AssetReviewBase):
    pass

class AssetReviewUpdate(BaseModel):
    asset_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    reviewer_id: Optional[UUID] = None
    status: Optional[str] = None
    deadline: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    review_link: Optional[str] = None
    notes: Optional[str] = None

class AssetReviewResponse(AssetReviewBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    asset: Optional[ProjectAssetResponse] = None
    project: Optional[ProjectResponse] = None
    reviewer: Optional[ContactResponse] = None
    comments: List[ReviewCommentResponse] = []

    class Config:
        from_attributes = True

# ==========================================
# LEAD SCHEMAS
# ==========================================
class LeadBase(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    industry: Optional[str] = None
    estimated_budget: Optional[float] = None
    status: str = "New Lead"
    notes: Optional[str] = None

class LeadCreate(LeadBase):
    pass

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    industry: Optional[str] = None
    estimated_budget: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None

# ==========================================
# QUOTATION SCHEMAS
# ==========================================
class QuotationItem(BaseModel):
    description: str
    amount: float

class QuotationBase(BaseModel):
    lead_id: UUID
    status: str = "Draft"
    particulars: List[QuotationItem] = []
    total_amount: float = 0.0
    due_date: Optional[date] = None

class QuotationSlimResponse(QuotationBase):
    id: UUID
    token: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class LeadResponse(LeadBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    quotations: List[QuotationSlimResponse] = []

    class Config:
        from_attributes = True


class QuotationCreate(QuotationBase):
    pass

class QuotationUpdate(BaseModel):
    status: Optional[str] = None
    particulars: Optional[List[QuotationItem]] = None
    total_amount: Optional[float] = None
    due_date: Optional[date] = None

class QuotationResponse(QuotationBase):
    id: UUID
    token: str
    created_at: datetime
    updated_at: datetime
    lead: Optional[LeadResponse] = None

    class Config:
        from_attributes = True

# ==========================================
# LOCATION SCHEMAS
# ==========================================
class LocationBase(BaseModel):
    name: str
    address: Optional[str] = None
    type: str = "Studio"
    contact_person: Optional[str] = None
    capacity: Optional[int] = None
    amenities: List[str] = []
    hourly_rate: Optional[float] = None
    notes: Optional[str] = None
    status: str = "Available"

class LocationCreate(LocationBase):
    pass

class LocationUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    hourly_rate: Optional[float] = None
    status: Optional[str] = None

class LocationResponse(LocationBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# BOOKING SCHEMAS
# ==========================================
class BookingBase(BaseModel):
    title: str
    location_id: UUID
    client_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    start_time: datetime
    end_time: datetime
    status: str = "Confirmed"
    notes: Optional[str] = None

class BookingCreate(BookingBase):
    pass

class BookingUpdate(BaseModel):
    title: Optional[str] = None
    location_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class BookingResponse(BookingBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    client: Optional[ContactResponse] = None
    project: Optional[ProjectResponse] = None
    
    class Config:
        from_attributes = True

# ==========================================
# AUTH & USER SCHEMAS
# ==========================================
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    system_role: str = "agent"
    job_title: Optional[str] = None

class UserPasswordUpdate(BaseModel):
    current_password: str
    new_password: str

class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    system_role: str
    job_title: Optional[str]
    is_active: bool
    phone: Optional[str] = None
    timezone: str
    avatar_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    job_title: Optional[str] = None
    phone: Optional[str] = None
    timezone: Optional[str] = None
    avatar_url: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class ActivityLogResponse(BaseModel):
    id: UUID
    user_id: UUID
    action: str
    entity_type: Optional[str]
    entity_id: Optional[str]
    details: Optional[Any]
    timestamp: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True
