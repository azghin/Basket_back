import json
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
import models
from schemas import venues as schemas

def get_venues(db: Session, skip: int = 0, limit: int = 100) -> list[models.Venue]:
    return db.query(models.Venue).offset(skip).limit(limit).all()

def get_venue(db: Session, venue_id: int) -> models.Venue | None:
    return db.query(models.Venue).filter(models.Venue.id == venue_id).first()

def get_venue_by_name(db: Session, name: str) -> models.Venue | None:
    return db.query(models.Venue).filter(models.Venue.name == name).first()

def create_venue(db: Session, venue: schemas.VenueCreate) -> models.Venue:
    if isinstance(venue, dict):
        venue = schemas.VenueCreate(**venue)
    db_venue = models.Venue(**venue.model_dump())
    db.add(db_venue)
    db.commit()
    db.refresh(db_venue)
    return db_venue

def update_venue(db: Session, venue_id: int , venue_update: dict) -> models.Venue | None:
    obj = get_venue(db, venue_id)
    if not obj:
        return None
    for k, v in venue_update.items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def delete_venue(db: Session, venue_id: int) -> bool:
    obj = get_venue(db, venue_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True