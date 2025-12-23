import json
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified
import models
from schemas import games as schemas


def create_game(db: Session, game: schemas.GameCreate) -> models.Game:
    if isinstance(game, dict):
        game = schemas.GameCreate(**game)
    db_game = models.Game(**game.dict())
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game

def get_games(db: Session, skip: int = 0, limit: int = 100) :
    db_games = db.query(models.Game).options(selectinload(models.Game.away_team), selectinload(models.Game.home_team), selectinload(models.Game.venue)).offset(skip).limit(limit).all() 
    return db_games

def get_game(db: Session, game_id: int) -> models.Game:
    db_game = db.query(models.Game).options(selectinload(models.Game.away_team), selectinload(models.Game.home_team), selectinload(models.Game.venue)).filter(models.Game.id == game_id).first()
    return db_game


def update_game(db: Session, game_id: int, game: schemas.GameUpdate) -> models.Game | None:
    
    db_game = get_game(db, game_id)
    for k , v in game.model_dump().items():
        if v is not None:
            setattr(db_game, k, v)
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game

def delete_game(db: Session, game_id: int) -> bool:
    db_game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if not db_game:
        return False
    db.delete(db_game)
    db.commit()
    return True


def update_game_score(db: Session, game_id: int, team_id: int, points: int, quarter: int = 1) -> models.Game | None:
    db_game = get_game(db, game_id) 
    # db_game = schemas.GameResponse(**db_game.model_dump())
    if not db_game:
        return None
    if team_id == db_game.home_team_id:
        db_game.home_team_score += points
        db_game.quarter_scores[f'quarter_{quarter}']['team_home'] += points
        # print(db_game.quarter_scores)
    else:
        db_game.away_team_score += points
        db_game.quarter_scores[f'quarter_{quarter}']['team_away'] += points
    # Ensure SQLAlchemy sees nested mutation
    flag_modified(db_game, "quarter_scores")
    print(db_game.quarter_scores)
    db.commit()
    db.refresh(db_game)
    return db_game
