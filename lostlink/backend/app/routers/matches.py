from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/api/matches", tags=["matches"])


def _assert_party_to_match(match: models.Match, user: models.User):
    """Only the two involved owners (or an admin) may view/act on a match."""
    is_party = user.id in (match.lost_item.owner_id, match.found_item.owner_id)
    if not is_party and user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Not authorized for this match")


@router.get("/mine", response_model=List[schemas.MatchOut])
def my_matches(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return (
        db.query(models.Match)
        .join(models.Item, models.Match.lost_item_id == models.Item.id)
        .filter(
            (models.Match.lost_item.has(owner_id=current_user.id))
            | (models.Match.found_item.has(owner_id=current_user.id))
        )
        .all()
    )


@router.get("/{match_id}", response_model=schemas.MatchOut)
def get_match(match_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    match = db.query(models.Match).filter(models.Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    _assert_party_to_match(match, current_user)
    return match


@router.post("/claims", response_model=schemas.ClaimOut)
def submit_claim(
    payload: schemas.ClaimCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """
    The person who *lost* the item submits a verification answer (e.g.
    describing a private/identifying detail) instead of getting full contact
    info immediately. This prevents someone from claiming an item purely off
    the public description.
    """
    match = db.query(models.Match).filter(models.Match.id == payload.match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    if current_user.id != match.lost_item.owner_id:
        raise HTTPException(status_code=403, detail="Only the person who lost the item can claim it")

    claim = models.Claim(
        match_id=match.id,
        claimant_id=current_user.id,
        verification_answer=payload.verification_answer,
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)

    # notify the finder that a claim needs review — they compare the answer
    # against Item.private_details themselves (or an admin does).
    db.add(models.Notification(
        user_id=match.found_item.owner_id,
        message=f"Someone submitted a claim for the '{match.found_item.title}' you found. "
                f"Review and approve/reject it in your dashboard.",
        notif_type="claim",
        related_item_id=match.found_item_id,
        related_match_id=match.id,
    ))
    db.commit()
    return claim


@router.post("/claims/{claim_id}/decision", response_model=schemas.ClaimOut)
def decide_claim(
    claim_id: int,
    payload: schemas.ClaimDecision,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """The finder (owner of the found item) or an admin approves/rejects the claim.
    Only on approval is contact info effectively unlocked (frontend reveals it)."""
    claim = db.query(models.Claim).filter(models.Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    match = claim.match
    if current_user.id != match.found_item.owner_id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Only the finder or an admin can decide claims")

    claim.status = models.ClaimStatusEnum.approved if payload.approve else models.ClaimStatusEnum.rejected
    claim.reviewed_by = current_user.id

    if payload.approve:
        match.status = models.MatchStatusEnum.confirmed
        match.lost_item.status = models.ItemStatusEnum.claimed
        match.found_item.status = models.ItemStatusEnum.claimed
        db.add(models.Notification(
            user_id=claim.claimant_id,
            message=f"Your claim for '{match.found_item.title}' was approved! "
                    f"Contact details are now visible in the match details page.",
            notif_type="claim",
            related_match_id=match.id,
        ))
    else:
        db.add(models.Notification(
            user_id=claim.claimant_id,
            message=f"Your claim for '{match.found_item.title}' was rejected. "
                    f"You can submit another verification attempt.",
            notif_type="claim",
            related_match_id=match.id,
        ))

    db.commit()
    db.refresh(claim)
    return claim
