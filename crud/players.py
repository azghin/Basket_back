from sqlalchemy.orm import Session 
from sqlalchemy import select
import models
from schemas import players as schemas

# Player CRUD operations
def create_player(db: Session, player: schemas.PlayerCreate) -> models.Player:
    if isinstance(player, dict):
        player = schemas.PlayerCreate(**player)
    db_player = models.Player(**player.dict())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

def create_players(db: Session, players: list[schemas.PlayerCreate]) -> list[models.Player]:
    # if isinstance(players, dict):
    #     players = [schemas.PlayerCreate(**players)]
    db_players = [models.Player(**player.dict()) for player in players]
    db.add_all(db_players)
    db.commit()
    for player in db_players:
        db.refresh(player)  # Refresh the player instance to get updated fields like 'id'
    return db_players

def get_player(db: Session, player_id: str) -> models.Player | None:
    statement = select(models.Player).where(models.Player.id == player_id).join(models.Team, models.Player.team_id == models.Team.id, isouter=True).add_columns(models.Team.name.label("team_name"))
    result = db.execute(statement).first()
    if result:
        player = result[0]
        player.team_name = result.team_name
        return player
    return None

def get_player_by_name(db: Session, name: str, last_name: str) -> models.Player | None:
    return db.query(models.Player).filter(models.Player.name == name, models.Player.last_name == last_name).first()

def get_players(db: Session, skip: int = 0, limit: int = 100) -> list[models.Player]:
    statement = select(models.Player).join(models.Team, models.Player.team_id == models.Team.id, isouter=True).add_columns(models.Team.name.label("team_name")).offset(skip).limit(limit)
    results = db.execute(statement).all()
    players = []
    for row in results:
        player = row[0]  # Extract the Player object
        player.team_name = row.team_name  # Add the team_name attribute
        players.append(player)
    return players

def get_players_by_team(db: Session, team_id: str, skip: int = 0, limit: int = 100) -> list[models.Player]:
    return db.query(models.Player).filter(models.Player.team_id == team_id).offset(skip).limit(limit).all()

def delete_player(db: Session, player_id: str) -> bool:
    obj = get_player(db, player_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True

def update_player(db: Session, player_id: str, player_update: dict) -> models.Player | None:
    obj = get_player(db, player_id)
    if not obj:
        return None
    for k, v in player_update.items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj