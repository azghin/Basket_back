from sqlalchemy.orm import Session, selectinload
import logging
import models
from schemas import events as schemas
from .games import update_game_score
from .playerStat import decrement_stat
from utils.event_handlers import handle_event
from datetime import datetime

logger = logging.getLogger(__name__)


def _revert_player_stats(db: Session, event: models.Event) -> None:
    """Revert player stats that were applied when the event was created.
    
    This is called when deleting an event to maintain stat consistency.
    """
    if event.player_id is None:
        return
    
    player_id: int = int(event.player_id)  # type: ignore
    game_id: int = int(event.game_id)  # type: ignore
    event_type = event.event_type.value if hasattr(event.event_type, 'value') else str(event.event_type)
    
    try:
        # Handle scoring events
        if event_type in ("FIELD_GOAL_2PT", "FIELD_GOAL_3PT", "FREE_THROW"):
            additional_info = event.additional_info
            if additional_info is not None:
                points = int(additional_info.get('points', 0))
                if points > 0:
                    decrement_stat(db, player_id, game_id, "points", points)
                    
                    # Decrement made BEFORE attempted to satisfy constraint (made <= attempted)
                    if points == 2:
                        decrement_stat(db, player_id, game_id, "field_goals_made", 1)
                        decrement_stat(db, player_id, game_id, "field_goals_attempted", 1)
                    elif points == 3:
                        decrement_stat(db, player_id, game_id, "field_goals_made", 1)
                        decrement_stat(db, player_id, game_id, "field_goals_attempted", 1)
                        decrement_stat(db, player_id, game_id, "three_point_made", 1)
                        decrement_stat(db, player_id, game_id, "three_point_attempted", 1)
                    elif points == 1:
                        decrement_stat(db, player_id, game_id, "free_throws_made", 1)
                        decrement_stat(db, player_id, game_id, "free_throws_attempted", 1)
        
        # Handle missed shots
        elif event_type == "FIELD_GOAL_2PT_MISS":
            decrement_stat(db, player_id, game_id, "field_goals_attempted", 1)
        elif event_type == "FIELD_GOAL_3PT_MISS":
            decrement_stat(db, player_id, game_id, "field_goals_attempted", 1)
            decrement_stat(db, player_id, game_id, "three_point_attempted", 1)
        elif event_type == "FREE_THROW_MISS":
            decrement_stat(db, player_id, game_id, "free_throws_attempted", 1)
        
        # Handle rebounds
        elif event_type == "OFFENSIVE_REBOUND":
            decrement_stat(db, player_id, game_id, "offensive_rebounds", 1)
        elif event_type == "DEFENSIVE_REBOUND":
            decrement_stat(db, player_id, game_id, "defensive_rebounds", 1)
        
        # Handle other stats
        elif event_type == "ASSIST":
            decrement_stat(db, player_id, game_id, "assists", 1)
        elif event_type == "STEAL":
            decrement_stat(db, player_id, game_id, "steals", 1)
        elif event_type == "BLOCK":
            decrement_stat(db, player_id, game_id, "blocks", 1)
        elif event_type == "TURNOVER":
            decrement_stat(db, player_id, game_id, "turnovers", 1)
        elif event_type in ("FOUL", "TECHNICAL_FOUL", "FLAGRANT_FOUL"):
            decrement_stat(db, player_id, game_id, "fouls", 1)
            
    except Exception as e:
        logger.exception("Failed to revert player stats for event %s: %s", event.id, e)


def get_events(db: Session) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.player), selectinload(models.Event.team)).all()


def get_event(db: Session, event_id: int) -> models.Event | None:
    return db.query(models.Event).filter(models.Event.id == event_id).first()


def create_event(db: Session, event: schemas.EventBase) -> models.Event:
    """Create an event atomically and run its handler inside the same transaction.

    Validates scoring events before persisting to avoid corrupting game state.
    Shot events (made and missed) require x, y coordinates in additional_info.
    Scoring events (made shots) also require points.
    
    Note: Validation is now handled by the Pydantic schema validator.
    """
    if isinstance(event, dict):
        event = schemas.EventBase(**event)

    try:
        db_event = models.Event(**event.model_dump())
        db.add(db_event)
        # flush so handler can see the event id and relationships
        db.flush()
        # Run the event handler which may modify other models (scores, stats)
        handle_event(db, db_event)
        db.commit()
    except Exception as e:
        db.rollback()
        logger.exception("Event handler failed; rolling back. Event: %s", event)
        raise

    # refresh to get latest state
    db.refresh(db_event)
    return db_event


def delete_event(db: Session, event_id: int) -> models.Event | None:
    """Delete an event and revert its effects on game score and player stats.

    Returns the deleted event object (detached) or None if not found.
    """
    db_event = get_event(db, event_id)
    if not db_event:
        return None

    try:
        # Revert player stats first (for all stat-affecting events)
        _revert_player_stats(db, db_event)
        
        # If score event, also revert its effect on the game score
        if db_event.event_type in (schemas.EventType.FIELD_GOAL_2PT, schemas.EventType.FIELD_GOAL_3PT, schemas.EventType.FREE_THROW):
            try:
                points = 0
                additional_info = db_event.additional_info
                if additional_info is not None:
                    points = int(additional_info.get('points', 0))
                if points:
                    try:
                        update_game_score(db, db_event.game_id, db_event.team_id, -points, db_event.quarter)  # type: ignore
                    except ValueError as ve:
                        # Log and continue - there may be cases where game was removed separately
                        logger.exception("Failed to revert game score for deleted event %s: %s", db_event.id, ve)
            except Exception:
                logger.exception("Error while processing additional_info for event %s", db_event.id)
        
        # Delete the event
        db.delete(db_event)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return db_event


def update_event(db: Session, event_id: int, event_update: schemas.EventUpdate) -> models.Event | None:
    """Partially update an event. Changing event_type or additional_info is disallowed to avoid double-applying effects.

    If you need to change a scoring event's points or type, consider deleting and recreating the event.
    """
    db_event = get_event(db, event_id)
    if not db_event:
        return None

    update_data = event_update.model_dump(exclude_unset=True)
    # Disallow modifying fields that have side-effects without explicit workflow
    if 'event_type' in update_data or 'additional_info' in update_data:
        raise ValueError("Updating 'event_type' or 'additional_info' is not supported. Delete and recreate the event instead.")

    for k, v in update_data.items():
        setattr(db_event, k, v)

    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


def get_events_by_game(db: Session, game_id: int, skip: int = 0, limit: int = 100) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.player), selectinload(models.Event.team)).filter(models.Event.game_id == game_id).order_by(models.Event.id).offset(skip).limit(limit).all()


def get_events_by_player(db: Session, player_id: int, skip: int = 0, limit: int = 100) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.team)).filter(models.Event.player_id == player_id).order_by(models.Event.id).offset(skip).limit(limit).all()


def get_events_by_team(db: Session, team_id: int, skip: int = 0, limit: int = 100) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.player)).filter(models.Event.team_id == team_id).order_by(models.Event.id).offset(skip).limit(limit).all()


def get_events_by_type(db: Session, event_type: schemas.EventType, skip: int = 0, limit: int = 100) -> list[models.Event]:
    return db.query(models.Event).options(selectinload(models.Event.player), selectinload(models.Event.team)).filter(models.Event.event_type == event_type).order_by(models.Event.id).offset(skip).limit(limit).all()


def get_events_by_date_range(db: Session, start: datetime, end: datetime, skip: int = 0, limit: int = 100) -> list[models.Event]:
    # assumes Event has a timestamp column; if not, you can filter by game's date
    if not hasattr(models.Event, 'created_at'):
        # fallback: filter by game date via relationship
        return db.query(models.Event).join(models.Game).filter(models.Game.date >= start, models.Game.date <= end).options(selectinload(models.Event.player), selectinload(models.Event.team)).order_by(models.Event.id).offset(skip).limit(limit).all()
    return db.query(models.Event).filter(models.Event.created_at >= start, models.Event.created_at <= end).options(selectinload(models.Event.player), selectinload(models.Event.team)).order_by(models.Event.id).offset(skip).limit(limit).all()


def bulk_create_events(db: Session, events: list[schemas.EventBase]) -> list[models.Event]:
    """Create many events atomically and run handlers for each inside the same transaction.

    Returns the list of created events.
    Note: Validation is now handled by the Pydantic schema validator.
    """
    db_events: list[models.Event] = []
    
    # Convert dicts to EventBase (this triggers validation)
    validated_events: list[schemas.EventBase] = []
    for ev in events:
        if isinstance(ev, dict):
            ev = schemas.EventBase(**ev)
        validated_events.append(ev)

    try:
        for ev in validated_events:
            db_event = models.Event(**ev.model_dump())
            db.add(db_event)
            db.flush()
            handle_event(db, db_event)
            db_events.append(db_event)
        db.commit()
    except Exception:
        db.rollback()
        raise
    # refresh all
    for e in db_events:
        db.refresh(e)
    return db_events


def get_shot_events_by_game(db: Session, game_id: int) -> list[models.Event]:
    """Get all shot events (made and missed) for a specific game.
    
    Args:
        db: Database session
        game_id: Game ID to filter by
    
    Returns:
        List of shot events with player and team relationships loaded
    """
    shot_types = [
        schemas.EventType.FIELD_GOAL_2PT,
        schemas.EventType.FIELD_GOAL_3PT,
        schemas.EventType.FREE_THROW,
        schemas.EventType.FIELD_GOAL_2PT_MISS,
        schemas.EventType.FIELD_GOAL_3PT_MISS,
        schemas.EventType.FREE_THROW_MISS,
    ]
    
    return db.query(models.Event).options(
        selectinload(models.Event.player),
        selectinload(models.Event.team)
    ).filter(
        models.Event.game_id == game_id,
        models.Event.event_type.in_(shot_types)
    ).order_by(models.Event.id).all()