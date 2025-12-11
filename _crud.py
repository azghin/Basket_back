from sqlalchemy.orm import Session
import models
import schemas

def create_team(db: Session, team: schemas.TeamCreate) -> models.Team:
    db_team = models.Team(**team.dict())
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

def create_teams(db: Session, teams: list[schemas.TeamCreate]) -> list[models.Team]:
    db_teams = [models.Team(**team.dict()) for team in teams]
    db.add_all(db_teams)
    db.commit()
    for team in db_teams:
        db.refresh(team)
    return db_teams

def get_team(db: Session, team_id: str) -> models.Team | None:
    return db.query(models.Team).filter(models.Team.id == team_id).first()

def get_team_by_name(db: Session, name: str) -> models.Team | None:
    return db.query(models.Team).filter(models.Team.name == name).first()

def get_teams(db: Session, skip: int = 0, limit: int = 100) -> list[models.Team]:
    return db.query(models.Team).offset(skip).limit(limit).all()

def delete_team(db: Session, team_id: str) -> bool:
    obj = get_team(db, team_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True

def update_team(db: Session, team_id: str, team_update: dict) -> models.Team | None:
    obj = get_team(db, team_id)
    if not obj:
        return None
    for k, v in team_update.items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

# Player CRUD operations
def create_player(db: Session, player: schemas.PlayerCreate) -> models.Player:
    db_player = models.Player(**player.dict())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

def create_players(db: Session, players: list[schemas.PlayerCreate]) -> list[models.Player]:
    db_players = [models.Player(**player.dict()) for player in players]
    db.add_all(db_players)
    db.commit()
    for player in db_players:
        db.refresh(player)
    return db_players

def get_player(db: Session, player_id: str) -> models.Player | None:
    return db.query(models.Player).filter(models.Player.id == player_id).first()

def get_player_by_name(db: Session, name: str, last_name: str) -> models.Player | None:
    return db.query(models.Player).filter(models.Player.name == name, models.Player.last_name == last_name).first()

def get_players(db: Session, skip: int = 0, limit: int = 100) -> list[models.Player]:
    return db.query(models.Player).offset(skip).limit(limit).all()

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