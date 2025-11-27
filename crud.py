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

def create_player(db: Session, player: schemas.PlayerCreate) -> models.Player:
    db_player = models.Player(**player.dict())
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player