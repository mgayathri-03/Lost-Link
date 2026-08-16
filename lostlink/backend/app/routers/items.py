from typing import Optional, List
import datetime as dt
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db
from ..matching_engine import find_and_record_matches

router = APIRouter(prefix="/api/items", tags=["items"])


@router.post("", response_model=schemas.ItemOwnerOut)
def create_item(
    payload: schemas.ItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = models.Item(owner_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)

    # run rule-based matching immediately after creation
    find_and_record_matches(db, item)
    db.refresh(item)
    return item


@router.get("", response_model=List[schemas.ItemPublicOut])
def browse_items(
    item_type: Optional[models.ItemTypeEnum] = None,
    category: Optional[str] = None,
    location: Optional[str] = None,
    q: Optional[str] = Query(None, description="keyword search in title/description"),
    date_from: Optional[dt.datetime] = None,
    date_to: Optional[dt.datetime] = None,
    db: Session = Depends(get_db),
):
    """Public browse/search. Only non-sensitive fields are returned (see ItemPublicOut)."""
    query = db.query(models.Item).filter(models.Item.status != models.ItemStatusEnum.removed)

    if item_type:
        query = query.filter(models.Item.item_type == item_type)
    if category:
        query = query.filter(models.Item.category.ilike(f"%{category}%"))
    if location:
        query = query.filter(models.Item.location.ilike(f"%{location}%"))
    if q:
        like = f"%{q}%"
        query = query.filter(
            (models.Item.title.ilike(like)) | (models.Item.description.ilike(like))
        )
    if date_from:
        query = query.filter(models.Item.event_datetime >= date_from)
    if date_to:
        query = query.filter(models.Item.event_datetime <= date_to)

    return query.order_by(models.Item.created_at.desc()).all()


@router.get("/mine", response_model=List[schemas.ItemOwnerOut])
def my_items(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return db.query(models.Item).filter(models.Item.owner_id == current_user.id).all()


@router.get("/{item_id}", response_model=schemas.ItemPublicOut)
def get_item_public(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item or item.status == models.ItemStatusEnum.removed:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.put("/{item_id}", response_model=schemas.ItemOwnerOut)
def update_item(
    item_id: int,
    payload: schemas.ItemUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Not authorized to edit this item")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Not authorized to delete this item")

    db.delete(item)
    db.commit()
    return {"detail": "Item deleted"}


@router.post("/{item_id}/mark-recovered")
def mark_recovered(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Not authorized")

    item.status = models.ItemStatusEnum.recovered
    db.commit()
    return {"detail": "Item marked as recovered"}


@router.post("/report-suspicious", response_model=schemas.SuspiciousReportCreate)
def report_suspicious(
    payload: schemas.SuspiciousReportCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = db.query(models.Item).filter(models.Item.id == payload.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    report = models.SuspiciousReport(
        item_id=payload.item_id,
        reporter_id=current_user.id,
        reason=payload.reason,
    )
    db.add(report)
    db.commit()
    return payload
