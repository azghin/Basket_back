from fastapi import APIRouter, Depends, HTTPException, status, Body, File, UploadFile, Request, Query
from sqlalchemy.orm import Session
from typing import List, Union, Optional
from datetime import datetime
# import csv,io

# import crud
import crud.games as crud
import crud.teams as team_crud
import crud.venues as venue_crud
from schemas import games as schemas
from database import get_db
import models

router = APIRouter(prefix="/games", tags=["games"])


@router.get("/count", response_model=dict)
def get_games_count(db: Session = Depends(get_db)):
    """Get the total number of games in the database."""
    count = db.query(models.Game).count()
    return {"count": count}


@router.get("/status/{game_status}", response_model=List[schemas.GameResponse])
def get_games_by_status(
    game_status: schemas.GameStatus,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all games filtered by status (Scheduled, Ongoing, Completed)."""
    limit = max(1, min(limit, 50))
    return crud.get_games_by_status(db, game_status.value, skip, limit)


@router.get("/team/{team_id}", response_model=List[schemas.GameResponse])
def get_games_by_team(
    team_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all games where the team is either home or away."""
    # Verify team exists
    team = team_crud.get_team(db, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    limit = max(1, min(limit, 50))
    return crud.get_games_by_team(db, team_id, skip, limit)


@router.get("/venue/{venue_id}", response_model=List[schemas.GameResponse])
def get_games_by_venue(
    venue_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all games at a specific venue."""
    limit = max(1, min(limit, 50))
    return crud.get_games_by_venue(db, venue_id, skip, limit)


@router.get("/date-range", response_model=List[schemas.GameResponse])
def get_games_by_date_range(
    start_date: datetime = Query(..., description="Start date (ISO format)"),
    end_date: datetime = Query(..., description="End date (ISO format)"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all games within a date range."""
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date must be before end_date"
        )
    limit = max(1, min(limit, 100))
    return crud.get_games_by_date_range(db, start_date, end_date, skip, limit)


@router.get("/", status_code=status.HTTP_200_OK, response_model=List[schemas.GameResponse])
def read_games(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all games with pagination."""
    limit = max(1, min(limit, 50))
    return crud.get_games(db, skip=skip, limit=limit)



@router.get("/{game_id}", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse)
def read_game(game_id: int, db:Session = Depends(get_db)):
    db_game = crud.get_game(db, game_id=game_id)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game

@router.post("/", response_model=schemas.Game, status_code=status.HTTP_201_CREATED)
def create_game(game: schemas.GameBase, db: Session = Depends(get_db)):
    """Create a new game."""
    # Validate that home and away teams are different
    if game.home_team_id == game.away_team_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Home team and away team cannot be the same"
        )
    # Validate teams exist
    home_team = team_crud.get_team(db, game.home_team_id)
    away_team = team_crud.get_team(db, game.away_team_id)
    if not home_team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Home team not found")
    if not away_team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Away team not found")
    
    db_game = crud.create_game(db=db, game=game)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game could not be created")
    return db_game


@router.put("/{game_id}", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse)
def update_game(game_id: int, game: schemas.GameUpdate, db:Session = Depends(get_db)):
    db_game = crud.update_game(db, game_id=game_id, game=game)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game

@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_game(game_id: int, db: Session = Depends(get_db)):
    """Delete a game by ID."""
    db_game = crud.delete_game(db, game_id=game_id)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return None

@router.put("/{game_id}/score", status_code=status.HTTP_200_OK, response_model=schemas.GameResponse) 
def update_game_score(game_id: int, score_update: schemas.ScoreUpdate, db: Session = Depends(get_db)):
    """Update the score for a specific quarter of a game."""
    try:
        db_game = crud.update_game_score(
            db, 
            game_id=game_id, 
            team_id=score_update.team_id, 
            points=score_update.points, 
            quarter=score_update.quarter
        )
        if not db_game:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
        return db_game
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

