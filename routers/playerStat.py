from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

import crud.playerStat as crud
from schemas import playerStat as schemas
from database import get_db

router = APIRouter(prefix="/player-stats", tags=["player-stats"])


@router.get("/player/{player_id}/game/{game_id}", response_model=schemas.PlayerStatResponse)
def get_player_stat(player_id: int, game_id: int, db: Session = Depends(get_db)):
    """Get player stats for a specific game."""
    db_player_stat = crud.get_player_stat(db, player_id, game_id)
    if not db_player_stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player stat not found")
    return db_player_stat


@router.get("/player/{player_id}", response_model=List[schemas.PlayerStatResponse])
def get_player_all_stats(
    player_id: int, 
    skip: int = Query(0, ge=0), 
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all stats for a player across all games."""
    return crud.get_player_all_stats(db, player_id, skip, limit)


@router.get("/player/{player_id}/career", response_model=schemas.PlayerCareerStats)
def get_player_career_stats(player_id: int, db: Session = Depends(get_db)):
    """Get aggregated career stats for a player."""
    return crud.get_player_career_stats(db, player_id)


@router.get("/game/{game_id}", response_model=List[schemas.PlayerStatResponse])
def get_game_player_stats(game_id: int, db: Session = Depends(get_db)):
    """Get all player stats for a specific game."""
    return crud.get_game_player_stats(db, game_id)


@router.get("/game/{game_id}/team/{team_id}", response_model=List[schemas.PlayerStatResponse])
def get_team_game_stats(game_id: int, team_id: int, db: Session = Depends(get_db)):
    """Get all player stats for a team in a specific game."""
    return crud.get_team_game_stats(db, team_id, game_id)


@router.get("/team/{team_id}", response_model=List[schemas.PlayerStatResponse])
def get_team_player_stats(
    team_id: int, 
    skip: int = Query(0, ge=0), 
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all player stats for a team across all games."""
    return crud.get_team_player_stats(db, team_id, skip, limit)


@router.post("/player/{player_id}/game/{game_id}", response_model=schemas.PlayerStatResponse, status_code=status.HTTP_201_CREATED)
def create_player_stat(player_id: int, game_id: int, team_id: int | None = None, db: Session = Depends(get_db)):
    """Create a new player stat record for a specific game."""
    # Check if already exists
    existing = crud.get_player_stat(db, player_id, game_id)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Player stat already exists for this game")
    try:
        return crud.create_player_stat(db, player_id, game_id, team_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/player/{player_id}/game/{game_id}", response_model=schemas.PlayerStatResponse)
def update_player_stat(player_id: int, game_id: int, stat_update: schemas.PlayerStatUpdate, db: Session = Depends(get_db)):
    """Update player stats for a specific game."""
    db_player_stat = crud.update_player_stat(db, player_id, game_id, stat_update)
    if not db_player_stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player stat not found")
    return db_player_stat


@router.delete("/player/{player_id}/game/{game_id}", response_model=schemas.PlayerStatResponse)
def delete_player_stat(player_id: int, game_id: int, db: Session = Depends(get_db)):
    """Delete a player stat record for a specific game."""
    db_player_stat = crud.delete_player_stat(db, player_id, game_id)
    if not db_player_stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player stat not found")
    return db_player_stat


@router.post("/player/{player_id}/game/{game_id}/reset", response_model=schemas.PlayerStatResponse)
def reset_player_stat(player_id: int, game_id: int, db: Session = Depends(get_db)):
    """Reset all stats to 0 for a player in a specific game."""
    db_player_stat = crud.reset_player_stat(db, player_id, game_id)
    if not db_player_stat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player stat not found")
    return db_player_stat


@router.get("/game/{game_id}/leaders/{stat_name}", response_model=List[schemas.PlayerStatResponse])
def get_game_leaders(
    game_id: int, 
    stat_name: str = "points", 
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get top players for a specific stat in a game."""
    valid_stats = ['points', 'rebounds', 'assists', 'steals', 'blocks', 'turnovers', 'fouls',
                   'field_goals_made', 'three_point_made', 'free_throws_made', 'minutes_played']
    if stat_name not in valid_stats:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid stat name. Valid options: {valid_stats}")
    return crud.get_game_leaders(db, game_id, stat_name, limit)  # type: ignore


@router.post("/game/{game_id}/team/{team_id}/bulk", response_model=List[schemas.PlayerStatResponse], status_code=status.HTTP_201_CREATED)
def bulk_create_player_stats(game_id: int, team_id: int, player_ids: List[int], db: Session = Depends(get_db)):
    """Create stat records for multiple players in a game (e.g., starting lineup)."""
    return crud.bulk_create_player_stats(db, game_id, player_ids, team_id)
