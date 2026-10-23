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


@router.get("/game/{game_id}/shots", response_model=List[schemas.EventResponse])
def get_shot_events_by_game(
    game_id: int,
    db: Session = Depends(get_db)
):
    """Get all shot events (made and missed) for a specific game.
    
    This returns all scoring-related events including:
    - Made shots: FIELD_GOAL_2PT, FIELD_GOAL_3PT, FREE_THROW
    - Missed shots: FIELD_GOAL_2PT_MISS, FIELD_GOAL_3PT_MISS, FREE_THROW_MISS
    
    Each event includes x, y coordinates for shot chart visualization.
    """
    # Verify game exists
    game = game_crud.get_game(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    return crud.get_shot_events_by_game(db, game_id)


@router.get("/{event_id}", response_model=schemas.EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific event by ID."""
    db_event = crud.get_event(db, event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return db_event


@router.post("/", response_model=schemas.EventResponse, 
status_code=status.HTTP_201_CREATED)
def create_event(event: schemas.EventBase, db: Session = Depends(get_db)):
    """Create a new event.
    
    This will automatically update:
    - Game score (for scoring events)
    - Player stats (points, rebounds, assists, etc.)
    - Game status (from "scheduled" to "ongoing" if applicable)
    
    **For shot events** (FIELD_GOAL_2PT, FIELD_GOAL_3PT, FREE_THROW and their _MISS variants):
    - `additional_info.x` is required (court x-coordinate, number)
    - `additional_info.y` is required (court y-coordinate, number)
    
    **For scoring events** (made shots only):
    - `additional_info.points` is also required (integer)
    
    Example payloads:
    
    Made 2-point shot:
    ```json
    {
        "game_id": 1,
        "team_id": 1,
        "player_id": 5,
        "event_type": "FIELD_GOAL_2PT",
        "quarter": 1,
        "additional_info": {"x": 45.5, "y": 32.0, "points": 2}
    }
    ```
    
    Missed 3-point shot:
    ```json
    {
        "game_id": 1,
        "team_id": 1,
        "player_id": 5,
        "event_type": "FIELD_GOAL_3PT_MISS",
        "quarter": 1,
        "additional_info": {"x": 25.0, "y": 10.0}
    }
    ```
    """
    # Validate game exists
    game = game_crud.get_game(db, event.game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Update game status from scheduled to ongoing if adding first event
    if game.status == "Scheduled": # type: ignore
        game_crud.update_game_status(db, event.game_id, "Ongoing")
    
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
    
    **Validation rules apply to each event:**
    - Shot events require `additional_info.x` and `additional_info.y`
    - Scoring events also require `additional_info.points`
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