import enum
import datetime as dt
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum, ARRAY, ForeignKeyConstraint
)
from sqlalchemy.orm import relationship
from .database import Base


class RoleEnum(str, enum.Enum):
    student = "student"
    admin = "admin"


class ItemTypeEnum(str, enum.Enum):
    lost = "lost"
    found = "found"


class ItemStatusEnum(str, enum.Enum):
    open = "open"          # actively looking / awaiting match
    matched = "matched"    # a potential match exists, pending claim
    claimed = "claimed"    # claim approved, awaiting handover
    recovered = "recovered"  # item returned to owner
    removed = "removed"    # removed by admin (suspicious/inappropriate)


class MatchStatusEnum(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    rejected = "rejected"


class ClaimStatusEnum(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class ReportStatusEnum(str, enum.Enum):
    open = "open"
    reviewed = "reviewed"
    dismissed = "dismissed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.student, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    items = relationship("Item", back_populates="owner", foreign_keys="Item.owner_id")
    notifications = relationship("Notification", back_populates="user")


class Item(Base):
    """A lost OR found report. item_type distinguishes the two."""
    __tablename__ = "items"

    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    item_type = Column(Enum(ItemTypeEnum), nullable=False)

    title = Column(String(150), nullable=False)          # e.g. "Black water bottle"
    category = Column(String(80), nullable=False, index=True)  # e.g. "bottle", "electronics"
    description = Column(Text, nullable=False)            # PUBLIC, generic description
    # sensitive identifying details (serial numbers, unique scratches, contents of a wallet)
    # kept separate and never returned by public list/search endpoints
    private_details = Column(Text, nullable=True)

    location = Column(String(150), nullable=False, index=True)
    event_datetime = Column(DateTime, nullable=False, index=True)  # when lost/found
    photo_url = Column(String(500), nullable=True)  # locally stored path or external free host

    contact_preference = Column(String(50), default="in_app")  # in_app | email
    status = Column(Enum(ItemStatusEnum), default=ItemStatusEnum.open, index=True)

    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    owner = relationship("User", back_populates="items", foreign_keys=[owner_id])


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True)
    lost_item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    found_item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    score = Column(Integer, default=0)  # 0-100 rule-based confidence score
    reasons = Column(Text, nullable=True)  # human-readable explanation, e.g. "category, location, date"
    status = Column(Enum(MatchStatusEnum), default=MatchStatusEnum.pending)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    lost_item = relationship("Item", foreign_keys=[lost_item_id])
    found_item = relationship("Item", foreign_keys=[found_item_id])


class Claim(Base):
    """A claim workflow: the loser must answer a verification question
    about the private_details of the found item before contact info is shared."""
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    claimant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    verification_answer = Column(Text, nullable=False)
    status = Column(Enum(ClaimStatusEnum), default=ClaimStatusEnum.pending)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # admin or finder
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    match = relationship("Match")
    claimant = relationship("User", foreign_keys=[claimant_id])


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(String(500), nullable=False)
    notif_type = Column(String(50), default="match")  # match | claim | admin | system
    related_item_id = Column(Integer, ForeignKey("items.id"), nullable=True)
    related_match_id = Column(Integer, ForeignKey("matches.id"), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class SuspiciousReport(Base):
    __tablename__ = "suspicious_reports"

    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(Enum(ReportStatusEnum), default=ReportStatusEnum.open)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
