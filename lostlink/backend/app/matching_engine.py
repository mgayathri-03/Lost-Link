"""
Rule-based (NO AI/ML) matching engine.

Whenever a new item is created, we compare it against all *open* items of the
opposite type (lost <-> found) and compute a simple weighted score from:

  - category match          (30 pts)
  - keyword overlap in title/description (25 pts, scaled by overlap ratio)
  - location similarity      (20 pts)
  - date/time proximity      (25 pts, decays over 7 days)

A total score >= MATCH_THRESHOLD creates a Match record and triggers
in-app notifications for both owners. This is deterministic, explainable,
and 100% free (no external services, no ML models).
"""
import datetime as dt
import re
from difflib import SequenceMatcher
from sqlalchemy.orm import Session

from . import models

MATCH_THRESHOLD = 45  # tune as needed
STOPWORDS = {"the", "a", "an", "my", "is", "was", "in", "on", "at", "of", "with", "and"}


def _tokenize(text: str) -> set:
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    return {w for w in words if w not in STOPWORDS and len(w) > 1}


def _keyword_overlap_score(a: models.Item, b: models.Item) -> float:
    tokens_a = _tokenize(a.title) | _tokenize(a.description)
    tokens_b = _tokenize(b.title) | _tokenize(b.description)
    if not tokens_a or not tokens_b:
        return 0.0
    overlap = tokens_a & tokens_b
    ratio = len(overlap) / min(len(tokens_a), len(tokens_b))
    return min(ratio, 1.0) * 25


def _location_score(a: models.Item, b: models.Item) -> float:
    loc_a, loc_b = (a.location or "").lower().strip(), (b.location or "").lower().strip()
    if not loc_a or not loc_b:
        return 0.0
    similarity = SequenceMatcher(None, loc_a, loc_b).ratio()
    if loc_a == loc_b:
        return 20.0
    if loc_a in loc_b or loc_b in loc_a:
        return 15.0
    return similarity * 20


def _date_score(a: models.Item, b: models.Item) -> float:
    delta = abs((a.event_datetime - b.event_datetime).total_seconds()) / 3600  # hours
    if delta <= 24:
        return 25.0
    if delta <= 24 * 7:
        # linear decay from 25 -> 0 over 7 days
        return max(0.0, 25.0 * (1 - (delta - 24) / (24 * 6)))
    return 0.0


def _category_score(a: models.Item, b: models.Item) -> float:
    cat_a, cat_b = (a.category or "").lower().strip(), (b.category or "").lower().strip()
    if not cat_a or not cat_b:
        return 0.0
    if cat_a == cat_b:
        return 30.0
    if cat_a in cat_b or cat_b in cat_a:
        return 18.0
    return 0.0


def score_pair(lost: models.Item, found: models.Item) -> tuple[int, str]:
    cat = _category_score(lost, found)
    kw = _keyword_overlap_score(lost, found)
    loc = _location_score(lost, found)
    date = _date_score(lost, found)
    total = round(cat + kw + loc + date)

    reasons = []
    if cat >= 18: reasons.append("same/similar category")
    if kw >= 8: reasons.append("overlapping keywords")
    if loc >= 15: reasons.append("same/similar location")
    if date >= 15: reasons.append("close in time")

    return total, ", ".join(reasons) if reasons else "low overall similarity"


def find_and_record_matches(db: Session, new_item: models.Item) -> list[models.Match]:
    """Compare `new_item` against all open items of the opposite type and
    persist Match rows (+ notifications) for anything above threshold."""
    opposite_type = (
        models.ItemTypeEnum.found if new_item.item_type == models.ItemTypeEnum.lost
        else models.ItemTypeEnum.lost
    )
    candidates = (
        db.query(models.Item)
        .filter(models.Item.item_type == opposite_type)
        .filter(models.Item.status == models.ItemStatusEnum.open)
        .filter(models.Item.owner_id != new_item.owner_id)
        .all()
    )

    created_matches = []
    for candidate in candidates:
        lost_item, found_item = (
            (new_item, candidate) if new_item.item_type == models.ItemTypeEnum.lost
            else (candidate, new_item)
        )
        score, reasons = score_pair(lost_item, found_item)
        if score >= MATCH_THRESHOLD:
            # avoid duplicate match rows for the same pair
            exists = db.query(models.Match).filter(
                models.Match.lost_item_id == lost_item.id,
                models.Match.found_item_id == found_item.id,
            ).first()
            if exists:
                continue

            match = models.Match(
                lost_item_id=lost_item.id,
                found_item_id=found_item.id,
                score=score,
                reasons=reasons,
                status=models.MatchStatusEnum.pending,
            )
            db.add(match)
            db.flush()  # get match.id

            lost_item.status = models.ItemStatusEnum.matched
            found_item.status = models.ItemStatusEnum.matched

            # notify both owners (in-app, stored in Postgres — no paid services)
            db.add(models.Notification(
                user_id=lost_item.owner_id,
                message=f"Possible match found for your lost '{lost_item.title}' "
                        f"(confidence {score}%: {reasons}).",
                notif_type="match",
                related_item_id=lost_item.id,
                related_match_id=match.id,
            ))
            db.add(models.Notification(
                user_id=found_item.owner_id,
                message=f"Possible match found for the '{found_item.title}' you found "
                        f"(confidence {score}%: {reasons}).",
                notif_type="match",
                related_item_id=found_item.id,
                related_match_id=match.id,
            ))
            created_matches.append(match)

    db.commit()
    for m in created_matches:
        db.refresh(m)
    return created_matches
