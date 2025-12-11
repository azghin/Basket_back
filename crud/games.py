import json
from sqlalchemy.orm import Session, selectinload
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


def update_game(db: Session, game_id: int, game: schemas.GameCreate) -> models.Game:
    db_game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if not db_game:
        return None
    db_game.update(game.dict())
    db.commit()
    db.refresh(db_game)
    return db_game

def delete_game(db: Session, game_id: int) -> models.Game:
    db_game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if not db_game:
        return None
    db.delete(db_game)
    db.commit()
    return db_game


def update_game_score(db: Session, game_id: int, team_id: int, points: int, quarter: int) -> models.Game:
    db_game = get_game(db, game_id)
    if not db_game:
        return None
    if team_id == 1:
        db_game.home_team_score += points
        update_game_quarter_score(db_game, quarter, points)
    else:
        db_game.away_team_score += points
        update_game_quarter_score(db_game, quarter, points)
    db.commit()
    db.refresh(db_game)
    return db_game

def update_game_quarter_score(game : models.Game , quarter: int, points: int) -> models.Game:
    if quarter in game.quarter_scores:
        print('test')
        game.quarter_scores[quarter] += points
    else:
        print('test2')
        game.quarter_scores[quarter] = points
    return game