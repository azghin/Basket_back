from sqlalchemy.orm import Session , selectinload 
# from sqlalchemy import select
import models
from schemas import players as schemas

# Player CRUD operations

def get_players(db: Session, skip: int = 0, limit: int = 100) -> list[models.Player]:
    players = db.query(models.Player).options(selectinload(models.Player.team)).offset(skip).limit(limit).all()
    return players

def get_player(db: Session, player_id: str) -> models.Player | None:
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

# def create_players(db: Session, players: list[schemas.PlayerBase]) -> list[models.Player]:
#     # if isinstance(players, dict):
#     #     players = [schemas.PlayerBase(**players)]
#     db_players = [models.Player(**player.dict()) for player in players]
#     db.add_all(db_players)
#     db.commit()
#     for player in db_players:
#         db.refresh(player)  # Refresh the player instance to get updated fields like 'id'
#     return db_players


# def get_players_by_team(db: Session, team_id: str, skip: int = 0, limit: int = 100) -> list[models.Player]:
#     return db.query(models.Player).filter(models.Player.team_id == team_id).offset(skip).limit(limit).all()

def delete_player(db: Session, player_id: str) -> bool:
    obj = get_player(db, player_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True

def update_player(db: Session, player_id: str, player_update: dict) -> models.Player | None:
    player = get_player(db, player_id)
    if not player:
        return None
    for k, v in player_update.items():
        if v is not None:
            setattr(player, k, v)
    db.add(player)
    db.commit()
    db.refresh(player)
    return player