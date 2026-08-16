import datetime as dt
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict
from .models import ItemTypeEnum, ItemStatusEnum, MatchStatusEnum, ClaimStatusEnum, RoleEnum


# ---------- Auth / Users ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    role: RoleEnum
    created_at: dt.datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Items ----------
class ItemCreate(BaseModel):
    item_type: ItemTypeEnum
    title: str
    category: str
    description: str
    private_details: Optional[str] = None  # e.g. serial number, unique mark — never public
    location: str
    event_datetime: dt.datetime
    photo_url: Optional[str] = None
    contact_preference: Optional[str] = "in_app"


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    private_details: Optional[str] = None
    location: Optional[str] = None
    event_datetime: Optional[dt.datetime] = None
    photo_url: Optional[str] = None
    status: Optional[ItemStatusEnum] = None


class ItemPublicOut(BaseModel):
    """What everyone (including anonymous browsers) can see. No private_details, no owner contact."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_type: ItemTypeEnum
    title: str
    category: str
    description: str
    location: str
    event_datetime: dt.datetime
    photo_url: Optional[str]
    status: ItemStatusEnum
    created_at: dt.datetime


class ItemOwnerOut(ItemPublicOut):
    """What the owner (and admin) can see - includes private details."""
    private_details: Optional[str]
    contact_preference: Optional[str]
    owner_id: int


# ---------- Matches ----------
class MatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    lost_item_id: int
    found_item_id: int
    score: int
    reasons: Optional[str]
    status: MatchStatusEnum
    created_at: dt.datetime


# ---------- Claims ----------
class ClaimCreate(BaseModel):
    match_id: int
    verification_answer: str  # claimant's attempt to describe the private/identifying detail


class ClaimDecision(BaseModel):
    approve: bool


class ClaimOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    match_id: int
    claimant_id: int
    status: ClaimStatusEnum
    created_at: dt.datetime


# ---------- Notifications ----------
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    message: str
    notif_type: str
    related_item_id: Optional[int]
    related_match_id: Optional[int]
    is_read: bool
    created_at: dt.datetime


# ---------- Suspicious reports ----------
class SuspiciousReportCreate(BaseModel):
    item_id: int
    reason: str


# ---------- Admin dashboard ----------
class DashboardStats(BaseModel):
    total_lost: int
    total_found: int
    total_matches: int
    total_recovered: int
    total_pending: int
    total_users: int
    open_suspicious_reports: int
