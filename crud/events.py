import json
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified
import models
from schemas import events as schemas

def create_event(db: Session, event: schemas.EventCreate) -> models.Event:
    if isinstance(event, dict): 
        event = schemas.EventCreate(**event)
    db_event = models.Event(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event
