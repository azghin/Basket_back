from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

import crud.events as crud
import crud.games as game_crud
import crud.teams as team_crud
import crud.players as player_crud
from schemas import events as schemas
from database import get_db
import models

router = APIRouter(prefix="/events", tags=["events"])


# @router.get("/count", response_model=dict)
# def get_events_count(db: Session = Depends(get_db)):
#     """Get the total number of events in the database."""
#     count = db.query(models.Event).count()
#     return {"count": count}


@router.get("/game/{game_id}", response_model=List[schemas.EventResponse])
def get_events_by_game(
    game_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all events for a specific game, ordered by event ID."""
    # Verify game exists
    game = game_crud.get_game(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    limit = max(1, min(limit, 200))
    return crud.get_events_by_game(db, game_id, skip, limit)


# @router.get("/player/{player_id}", response_model=List[schemas.EventResponse])
# def get_events_by_player(
#     player_id: int,
#     skip: int = 0,
#     limit: int = 50,
#     db: Session = Depends(get_db)
# ):
#     """Get all events for a specific player across all games."""
#     # Verify player exists
#     player = player_crud.get_player(db, player_id)
#     if not player:
#         raise HTTPException(status_code=404, detail="Player not found")
#     limit = max(1, min(limit, 100))
#     return crud.get_events_by_player(db, player_id, skip, limit)


# @router.get("/team/{team_id}", response_model=List[schemas.EventResponse])
# def get_events_by_team(
#     team_id: int,
#     skip: int = 0,
#     limit: int = 50,
#     db: Session = Depends(get_db)
# ):
#     """Get all events for a specific team across all games."""
#     # Verify team exists
#     team = team_crud.get_team(db, team_id)
#     if not team:
#         raise HTTPException(status_code=404, detail="Team not found")
#     limit = max(1, min(limit, 100))
#     return crud.get_events_by_team(db, team_id, skip, limit)


# @router.get("/type/{event_type}", response_model=List[schemas.EventResponse])
# def get_events_by_type(
#     event_type: schemas.EventType,
#     skip: int = 0,
#     limit: int = 50,
#     db: Session = Depends(get_db)
# ):
#     """Get all events of a specific type."""
#     limit = max(1, min(limit, 100))
#     return crud.get_events_by_type(db, event_type, skip, limit)


# @router.get("/date-range", response_model=List[schemas.EventResponse])
# def get_events_by_date_range(
#     start_date: datetime = Query(..., description="Start date (ISO format)"),
#     end_date: datetime = Query(..., description="End date (ISO format)"),
#     skip: int = 0,
#     limit: int = 100,
#     db: Session = Depends(get_db)
# ):
#     """Get all events within a date range (based on game date)."""
#     if start_date > end_date:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="start_date must be before end_date"
#         )
#     limit = max(1, min(limit, 200))
#     return crud.get_events_by_date_range(db, start_date, end_date, skip, limit)


# @router.get("/", response_model=List[schemas.EventResponse])
# def get_events(
#     skip: int = 0,
#     limit: int = 50,
#     db: Session = Depends(get_db)
# ):
#     """Get all events with pagination."""
#     # Note: For large datasets, prefer filtering by game/player/team
#     limit = max(1, min(limit, 100))
#     return crud.get_events(db)[skip:skip+limit]


@router.get("/{event_id}", response_model=schemas.EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific event by ID."""
    db_event = crud.get_event(db, event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return db_event


@router.post("/", response_model=schemas.EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(event: schemas.EventBase, db: Session = Depends(get_db)):
    """Create a new event.
    
    This will automatically update:
    - Game score (for scoring events)
    - Player stats (points, rebounds, assists, etc.)
    
    For scoring events (2PT_MADE, 3PT_MADE, FREE_THROW_MADE), 
    `additional_info.points` is required.
    """
    # Validate game exists
    game = game_crud.get_game(db, event.game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Validate team if provided
    if event.team_id is not None:
        team = team_crud.get_team(db, event.team_id)
        if not team:
            raise HTTPException(status_code=404, detail="Team not found")
        # Validate team is participating in the game
        if event.team_id not in (game.home_team_id, game.away_team_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Team is not participating in this game"
            )
    
    # Validate player if provided
    if event.player_id is not None:
        player = player_crud.get_player(db, event.player_id)
        if not player:
            raise HTTPException(status_code=404, detail="Player not found")
    
    try:
        return crud.create_event(db, event)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/bulk", response_model=List[schemas.EventResponse], status_code=status.HTTP_201_CREATED)
def create_events_bulk(events: List[schemas.EventBase], db: Session = Depends(get_db)):
    """Create multiple events atomically.
    
    All events are created within a single transaction. If any event fails validation,
    the entire batch is rolled back.
    
    This is useful for importing play-by-play data.
    """
    if not events:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No events provided")
    
    if len(events) > 500:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 500 events per bulk request"
        )
    
    # Validate all game_ids exist
    game_ids = set(e.game_id for e in events)
    for gid in game_ids:
        if not game_crud.get_game(db, gid):
            raise HTTPException(status_code=404, detail=f"Game {gid} not found")
    
    try:
        return crud.bulk_create_events(db, events)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/{event_id}", response_model=schemas.EventResponse)
def update_event(event_id: int, event_update: schemas.EventUpdate, db: Session = Depends(get_db)):
    """Update an existing event.
    
    Note: Changing `event_type` or `additional_info` is NOT allowed to prevent
    inconsistent game scores and player stats. To change these, delete and recreate the event.
    """
    try:
        db_event = crud.update_event(db, event_id, event_update)
        if not db_event:
            raise HTTPException(status_code=404, detail="Event not found")
        return db_event
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event and revert its effects.
    
    This will automatically revert:
    - Game score (for scoring events)
    - Player stats (points, rebounds, assists, etc.)
    
    The deletion is atomic - either all changes are reverted or none.
    """
    db_event = crud.delete_event(db, event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return None