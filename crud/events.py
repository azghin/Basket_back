import json
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified
import models
from schemas import events as schemas
from .games import update_game_score


def get_events(db: Session) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.player), selectinload(models.Event.team)).all()

def get_event(db: Session, event_id: int) -> models.Event | None:
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def create_event(db: Session, event: schemas.EventBase) -> models.Event:
    if isinstance(event, dict): 
        event = schemas.EventBase(**event)
    db_event = models.Event(**event.model_dump())
    if event.event_type == "Score":
        update_game_score(db, event.game_id, event.team_id, event.additional_info.get("points", 0), event.quarter)  # type: ignore
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def delete_event(db: Session, event_id: int) -> bool:
    db_event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not db_event:
        return False
    if db_event.event_type == "Score":
        update_game_score(db, db_event.game_id, db_event.team_id, -db_event.additional_info.get("points", 0), db_event.quarter)  # type: ignore
    db.delete(db_event)
    
    db.commit()
    return True