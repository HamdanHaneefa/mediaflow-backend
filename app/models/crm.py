import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, Date, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(50), nullable=True)
    company = Column(String(255), nullable=True)
    role = Column(String(50), default="Client", nullable=False)  # Client, Agency, Crew, Talent, Vendor, Partner
    status = Column(String(50), default="Active", nullable=False)  # Active, Inactive, Prospect
    notes = Column(Text, nullable=True)
    tags = Column(JSON, default=list, nullable=False)  # Array of string tags

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    client_projects = relationship("Project", back_populates="client", foreign_keys="[Project.client_id]")
    assigned_tasks = relationship("Task", back_populates="assignee")
    reviews = relationship("AssetReview", back_populates="reviewer")
    comments = relationship("ReviewComment", back_populates="commenter")
    transactions = relationship("Transaction", back_populates="contact")
    bookings = relationship("Booking", back_populates="client")

class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String(100), nullable=False)  # Commercial, Documentary, Music Video, Corporate, Social Media
    status = Column(String(50), default="Active", nullable=False)  # Active, On Hold, Completed, Cancelled
    phase = Column(String(50), default="Pre-production", nullable=False)  # Pre-production, Production, Post-production, Delivered
    client_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    budget = Column(Float, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    team_members = Column(JSON, default=list, nullable=False)  # List of contact IDs (strings)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    client = relationship("Contact", back_populates="client_projects", foreign_keys=[client_id])
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    assets = relationship("ProjectAsset", back_populates="project", cascade="all, delete-orphan")
    reviews = relationship("AssetReview", back_populates="project", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="project", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="project", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="To Do", nullable=False)  # To Do, In Progress, In Review, Completed
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    due_date = Column(Date, nullable=True)
    priority = Column(String(50), default="Medium", nullable=False)  # High, Medium, Low
    type = Column(String(50), default="Creative", nullable=False)  # Creative, Technical, Administrative

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    project = relationship("Project", back_populates="tasks")
    assignee = relationship("Contact", back_populates="assigned_tasks")

class Location(Base):
    __tablename__ = "locations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    address = Column(String(255), nullable=True)
    type = Column(String(50), default="Studio", nullable=False)  # Studio, Outdoor, Indoor, Remote
    contact_person = Column(String(255), nullable=True)
    capacity = Column(Integer, nullable=True)
    amenities = Column(JSON, default=list, nullable=False)  # List of string amenities
    hourly_rate = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String(50), default="Available", nullable=False)  # Available, Booked, Unavailable

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    bookings = relationship("Booking", back_populates="location", cascade="all, delete-orphan")

class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)  # Camera, Lighting, Audio, Grip, Post-Production
    description = Column(Text, nullable=True)
    status = Column(String(50), default="Available", nullable=False)  # Available, In Use, Maintenance, Retired
    daily_rate = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class ProjectAsset(Base):
    __tablename__ = "project_assets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    file_url = Column(String(2048), nullable=False)
    file_type = Column(String(50), nullable=False)  # Video, Image, Document, Audio, Other
    file_size = Column(Integer, nullable=True)
    thumbnail_url = Column(String(2048), nullable=True)
    version = Column(Integer, default=1, nullable=False)
    status = Column(String(50), default="Draft", nullable=False)  # Draft, Pending Review, Approved, Rejected, Final
    uploaded_by = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    project = relationship("Project", back_populates="assets")
    reviews = relationship("AssetReview", back_populates="asset", cascade="all, delete-orphan")
    comments = relationship("ReviewComment", back_populates="asset", cascade="all, delete-orphan")

class AssetReview(Base):
    __tablename__ = "asset_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asset_id = Column(UUID(as_uuid=True), ForeignKey("project_assets.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(50), default="Pending", nullable=False)  # Pending, In Review, Approved, Rejected, Changes Requested
    deadline = Column(DateTime, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    review_link = Column(String(2048), nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    asset = relationship("ProjectAsset", back_populates="reviews")
    project = relationship("Project", back_populates="reviews")
    reviewer = relationship("Contact", back_populates="reviews")
    comments = relationship("ReviewComment", back_populates="review", cascade="all, delete-orphan")

class ReviewComment(Base):
    __tablename__ = "review_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id = Column(UUID(as_uuid=True), ForeignKey("asset_reviews.id", ondelete="CASCADE"), nullable=False)
    asset_id = Column(UUID(as_uuid=True), ForeignKey("project_assets.id", ondelete="CASCADE"), nullable=False)
    commenter_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    comment_text = Column(Text, nullable=False)
    timestamp_marker = Column(Float, nullable=True)  # Frame/time marker in seconds (for video comments)
    position_x = Column(Float, nullable=True)  # Visual comment coordinates
    position_y = Column(Float, nullable=True)
    priority = Column(String(50), default="Medium", nullable=False)  # Low, Medium, High, Critical
    status = Column(String(50), default="Open", nullable=False)  # Open, Addressed, Resolved
    parent_comment_id = Column(UUID(as_uuid=True), ForeignKey("review_comments.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    review = relationship("AssetReview", back_populates="comments")
    asset = relationship("ProjectAsset", back_populates="comments")
    commenter = relationship("Contact", back_populates="comments")

class Integration(Base):
    __tablename__ = "integrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)  # Communication, Storage, Financial, Creative, Other
    provider = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    icon_url = Column(String(2048), nullable=True)
    is_connected = Column(Boolean, default=False, nullable=False)
    status = Column(String(50), default="Inactive", nullable=False)  # Active, Inactive, Error, Pending
    config = Column(JSON, default=dict, nullable=False)
    connected_at = Column(DateTime, nullable=True)
    last_sync_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class AccountGroup(Base):
    __tablename__ = "account_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)  # Income, Expense, Asset, Liability
    is_active = Column(Boolean, default=True, nullable=False)
    description = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    transactions = relationship("Transaction", back_populates="account_group")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type = Column(String(50), nullable=False)  # INCOME, EXPENSE
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    description = Column(String(255), nullable=True)
    group_id = Column(UUID(as_uuid=True), ForeignKey("account_groups.id", ondelete="SET NULL"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    contact_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    project = relationship("Project", back_populates="transactions")
    account_group = relationship("AccountGroup", back_populates="transactions")
    contact = relationship("Contact", back_populates="transactions")

class SystemSettings(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, default=1)
    agency_name = Column(String(255), default="MediaFlow Agency", nullable=False)
    agency_address = Column(String(500), nullable=True)
    tax_id = Column(String(100), nullable=True)
    default_currency = Column(String(10), default="USD", nullable=False)
    theme_preference = Column(String(50), default="system", nullable=False)
    email_notifications = Column(Boolean, default=True, nullable=False)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class Lead(Base):
    __tablename__ = "leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    company_name = Column(String(255), nullable=True)
    company_website = Column(String(2048), nullable=True)
    industry = Column(String(100), nullable=True)
    estimated_budget = Column(Float, nullable=True)
    status = Column(String(50), default="New Lead", nullable=False)  # New Lead, Meeting Booked, Quotation Sent, Closed Won, Closed Lost
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    quotations = relationship("Quotation", back_populates="lead", cascade="all, delete-orphan")

class Quotation(Base):
    __tablename__ = "quotations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    token = Column(String(2048), nullable=False, unique=True)
    status = Column(String(50), default="Draft", nullable=False)  # Draft, Sent, Viewed, Accepted, Rejected, Expired
    particulars = Column(JSON, default=list, nullable=False)  # [{description: str, amount: float}]
    total_amount = Column(Float, default=0.0, nullable=False)
    due_date = Column(Date, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    lead = relationship("Lead", back_populates="quotations")

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    system_role = Column(String(50), default="agent", nullable=False) # admin, agent
    job_title = Column(String(255), nullable=True) # e.g., Video Editor, Photographer
    is_active = Column(Boolean, default=True, nullable=False)
    phone = Column(String(50), nullable=True)
    timezone = Column(String(100), default="UTC", nullable=False)
    avatar_url = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(255), nullable=False) # e.g., CREATED_LEAD, DELETED_PROJECT
    entity_type = Column(String(100), nullable=True) # e.g., Lead, Quotation
    entity_id = Column(String(255), nullable=True) # ID of the entity affected
    details = Column(JSON, nullable=True) # Additional metadata
    
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="activity_logs")

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id", ondelete="CASCADE"), nullable=False)
    client_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    status = Column(String(50), default="Confirmed", nullable=False)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    location = relationship("Location", back_populates="bookings")
    client = relationship("Contact", back_populates="bookings")
    project = relationship("Project", back_populates="bookings")
