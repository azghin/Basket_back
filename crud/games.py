import json
from datetime import datetime
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified
from sqlalchemy import or_
import models
from schemas import games as schemas


def create_game(db: Session, game: schemas.GameBase) -> models.Game:
    if isinstance(game, dict):
        game = schemas.GameBase(**game)
    db_game = models.Game(**game.model_dump())
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game

def get_games(db: Session, skip: int = 0, limit: int = 100) -> list[models.Game]:
    db_games = db.query(models.Game).options(selectinload(models.Game.away_team), selectinload(models.Game.home_team), selectinload(models.Game.venue)).offset(skip).limit(limit).all() 
    return db_games

def get_game(db: Session, game_id: int) -> models.Game | None:
    db_game = db.query(models.Game).options(selectinload(models.Game.away_team), selectinload(models.Game.home_team), selectinload(models.Game.venue)).filter(models.Game.id == game_id).first()
    return db_game


def update_game(db: Session, game_id: int, game: schemas.GameUpdate) -> models.Game | None:
    db_game = get_game(db, game_id)
    if not db_game:
        return None
    for k, v in game.model_dump(exclude_unset=True).items():
        setattr(db_game, k, v)
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game

def delete_game(db: Session, game_id: int) -> models.Game | None:
    db_game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if not db_game:
        return None
    db.delete(db_game)
    db.commit()
    return db_game


def update_game_score(db: Session, game_id: int, team_id: int, points: int, quarter: int = 1) -> models.Game | None:
    db_game = get_game(db, game_id) 
    if not db_game:
        return None
    
    # Validate team_id belongs to this game
    if team_id not in (db_game.home_team_id, db_game.away_team_id):
        raise ValueError(f"Team {team_id} is not participating in game {game_id}")
    
    # Initialize scores if None
    if db_game.home_team_score is None:
        db_game.home_team_score = 0
    if db_game.away_team_score is None:
        db_game.away_team_score = 0
    
    # Initialize quarter_scores if None
    if db_game.quarter_scores is None:
        db_game.quarter_scores = {
            'quarter_1': {'team_home': 0, 'team_away': 0},
            'quarter_2': {'team_home': 0, 'team_away': 0},
            'quarter_3': {'team_home': 0, 'team_away': 0},
            'quarter_4': {'team_home': 0, 'team_away': 0},
            'quarter_5': {'team_home': 0, 'team_away': 0},  # OT1
            'quarter_6': {'team_home': 0, 'team_away': 0},  # OT2
            'quarter_7': {'team_home': 0, 'team_away': 0},  # OT3
            'quarter_8': {'team_home': 0, 'team_away': 0},  # OT4
        }
    
    # Ensure the specific quarter exists
    quarter_key = f'quarter_{quarter}'
    if quarter_key not in db_game.quarter_scores:
        db_game.quarter_scores[quarter_key] = {'team_home': 0, 'team_away': 0}

    if team_id == db_game.home_team_id:
        db_game.home_team_score += points
        db_game.quarter_scores[f'quarter_{quarter}']['team_home'] += points
    else:
        db_game.away_team_score += points
        db_game.quarter_scores[f'quarter_{quarter}']['team_away'] += points
    
    # Ensure SQLAlchemy sees nested mutation
    flag_modified(db_game, "quarter_scores")
    # Use flush instead of commit - let caller manage transaction
    db.flush()
    return db_game


def get_games_by_team(db: Session, team_id: int, skip: int = 0, limit: int = 100) -> list[models.Game]:
    """Get all games where the team is either home or away."""
    db_games = db.query(models.Game).options(
        selectinload(models.Game.away_team),
        selectinload(models.Game.home_team),
        selectinload(models.Game.venue)
    ).filter(
        or_(models.Game.home_team_id == team_id, models.Game.away_team_id == team_id)
    ).offset(skip).limit(limit).all()
    return db_games


def get_games_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> list[models.Game]:
    """Get games filtered by status (Scheduled, Ongoing, Completed)."""
    db_games = db.query(models.Game).options(
        selectinload(models.Game.away_team),
        selectinload(models.Game.home_team),
        selectinload(models.Game.venue)
    ).filter(models.Game.status == status).offset(skip).limit(limit).all()
    return db_games


def get_games_by_date_range(
    db: Session, 
    start_date: datetime, 
    end_date: datetime, 
    skip: int = 0, 
    limit: int = 100
) -> list[models.Game]:
    """Get games within a date range."""
    db_games = db.query(models.Game).options(
        selectinload(models.Game.away_team),
        selectinload(models.Game.home_team),
        selectinload(models.Game.venue)
    ).filter(
        models.Game.date >= start_date,
        models.Game.date <= end_date
    ).offset(skip).limit(limit).all()
    return db_games


def get_games_by_venue(db: Session, venue_id: int, skip: int = 0, limit: int = 100) -> list[models.Game]:
    """Get all games at a specific venue."""
    db_games = db.query(models.Game).options(
        selectinload(models.Game.away_team),
        selectinload(models.Game.home_team),
        selectinload(models.Game.venue)
    ).filter(models.Game.venue_id == venue_id).offset(skip).limit(limit).all()
    return db_games

def update_game_status(db: Session, game_id: int, status: str) -> models.Game | None:
    """Update the status of a game."""
    db_game = get_game(db, game_id)
    if not db_game:
        return None
    db_game.status = status
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game