import json
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
import models
from schemas import teams as schemas

def get_teams(db: Session, skip: int = 0, limit: int = 100) -> list[models.Team]:
    return db.query(models.Team).offset(skip).limit(limit).all()

def get_team(db: Session, team_id: int) -> models.Team | None:
    """
    Return the Team instance with its players loaded (roster).
    """
    team = db.query(models.Team).options(selectinload(models.Team.players)).filter(models.Team.id == team_id).first()
    return team

def get_team_by_name(db: Session, name: str) -> models.Team | None:
    return db.query(models.Team).options(selectinload(models.Team.players)).filter(models.Team.name == name).first()

   

def create_team(db: Session, team: schemas.TeamCreate) -> models.Team:
    if isinstance(team, dict):
        team = schemas.TeamCreate(**team)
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


def update_team(db: Session, team_id: int, team_update: dict) -> models.Team | None:
    obj = get_team(db, team_id)
    if not obj:
        return None
    for k, v in team_update.items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_team(db: Session, team_id: int) -> bool:
    obj = get_team(db, team_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True


def team_exists(db: Session, team_id: int) -> bool:
    return db.query(models.Team).filter(models.Team.id == team_id).first() is not None