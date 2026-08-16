from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/items", response_model=List[schemas.ItemOwnerOut])
def list_all_items(
    status: Optional[models.ItemStatusEnum] = None,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.require_admin),
):
    query = db.query(models.Item)
    if status:
        query = query.filter(models.Item.status == status)
    return query.order_by(models.Item.created_at.desc()).all()


@router.post("/items/{item_id}/remove")
def remove_item(item_id: int, db: Session = Depends(get_db), _: models.User = Depends(auth.require_admin)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.status = models.ItemStatusEnum.removed
    db.commit()
    return {"detail": "Item removed"}


@router.get("/reports")
def list_suspicious_reports(db: Session = Depends(get_db), _: models.User = Depends(auth.require_admin)):
    return db.query(models.SuspiciousReport).order_by(models.SuspiciousReport.created_at.desc()).all()


@router.post("/reports/{report_id}/resolve")
def resolve_report(
    report_id: int,
    dismiss: bool = False,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.require_admin),
):
    report = db.query(models.SuspiciousReport).filter(models.SuspiciousReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = models.ReportStatusEnum.dismissed if dismiss else models.ReportStatusEnum.reviewed
    db.commit()
    return {"detail": "Report updated"}


@router.get("/users", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db), _: models.User = Depends(auth.require_admin)):
    return db.query(models.User).order_by(models.User.created_at.desc()).all()


@router.post("/users/{user_id}/deactivate")
def deactivate_user(user_id: int, db: Session = Depends(get_db), _: models.User = Depends(auth.require_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"detail": "User deactivated"}


@router.get("/dashboard", response_model=schemas.DashboardStats)
def dashboard(db: Session = Depends(get_db), _: models.User = Depends(auth.require_admin)):
    total_lost = db.query(models.Item).filter(models.Item.item_type == models.ItemTypeEnum.lost).count()
    total_found = db.query(models.Item).filter(models.Item.item_type == models.ItemTypeEnum.found).count()
    total_matches = db.query(models.Match).count()
    total_recovered = db.query(models.Item).filter(models.Item.status == models.ItemStatusEnum.recovered).count()
    total_pending = db.query(models.Item).filter(models.Item.status == models.ItemStatusEnum.open).count()
    total_users = db.query(models.User).count()
    open_reports = db.query(models.SuspiciousReport).filter(
        models.SuspiciousReport.status == models.ReportStatusEnum.open
    ).count()

    return schemas.DashboardStats(
        total_lost=total_lost,
        total_found=total_found,
        total_matches=total_matches,
        total_recovered=total_recovered,
        total_pending=total_pending,
        total_users=total_users,
        open_suspicious_reports=open_reports,
    )
