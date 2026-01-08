from sqlalchemy.orm import Session , selectinload 
# from sqlalchemy import select
import models
from schemas import players as schemas

# Player CRUD operations

def get_players(db: Session, skip: int = 0, limit: int = 100) -> list[models.Player]:
    players = db.query(models.Player).options(selectinload(models.Player.team)).offset(skip).limit(limit).all()
    return players

def get_player(db: Session, player_id: int) -> models.Player | None:
    player= db.query(models.Player).options(selectinload(models.Player.team)).filter(models.Player.id == player_id).first()
    return player

def get_player_by_name(db: Session, name: str, last_name: str) -> models.Player | None:
    return db.query(models.Player).filter(models.Player.first_name == name, models.Player.last_name == last_name).first()


def create_player(db: Session, player: schemas.PlayerBase) -> models.Player:
    if isinstance(player, dict):
        player = schemas.PlayerBase(**player)
    db_player = models.Player(**player.model_dump())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

def create_players(db: Session, players: list[schemas.PlayerBase]) -> list[models.Player]:
    db_players = [models.Player(**player.model_dump()) for player in players]
    db.add_all(db_players)
    db.commit()
    for player in db_players:
        db.refresh(player)
    return db_players


def get_players_by_team(db: Session, team_id: int, skip: int = 0, limit: int = 100) -> list[models.Player]:
    return db.query(models.Player).options(selectinload(models.Player.team)).filter(models.Player.team_id == team_id).offset(skip).limit(limit).all()


def search_players(db: Session, query: str, skip: int = 0, limit: int = 100) -> list[models.Player]:
    search_pattern = f"%{query}%"
    return db.query(models.Player).options(selectinload(models.Player.team)).filter(
        (models.Player.first_name.ilike(search_pattern)) |
        (models.Player.last_name.ilike(search_pattern))
    ).offset(skip).limit(limit).all()


def delete_player(db: Session, player_id: int) -> models.Player | None:
    obj = get_player(db, player_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj


def update_player(db: Session, player_id: int, player_update: schemas.PlayerUpdate) -> models.Player | None:
    player = get_player(db, player_id)
    if not player:
        return None
    for k, v in player_update.model_dump(exclude_unset=True).items():
        setattr(player, k, v)
    db.add(player)
    db.commit()
    db.refresh(player)
    return player

def get_team_id_by_player(db: Session, player_id: int) -> int | None:
    player = get_player(db, player_id)
    if player:
        return player.get("team_id")
    return None