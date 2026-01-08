from sqlalchemy.orm import Session, selectinload
import models
from schemas import teams as schemas

def get_teams(db: Session, skip: int = 0, limit: int = 100) -> list[models.Team]:
    return db.query(models.Team).offset(skip).limit(limit).all()

def get_team(db: Session, team_id: int) -> models.Team | None:
    """
    Return the Team instance with its players loaded (roster).
    """
    return db.query(models.Team).options(selectinload(models.Team.players)).filter(models.Team.id == team_id).first()

def get_team_by_name(db: Session, name: str) -> models.Team | None:
    return db.query(models.Team).options(selectinload(models.Team.players)).filter(models.Team.name == name).first()

def get_team_by_shortcut(db: Session, shortcut: str | None) -> models.Team | None:
    if shortcut is None:
        return None
    return db.query(models.Team).options(selectinload(models.Team.players)).filter(models.Team.shortcut == shortcut).first()
   

def create_team(db: Session, team: schemas.TeamBase) -> models.Team:
    if isinstance(team, dict):
        team = schemas.TeamBase(**team)
    db_team = models.Team(**team.model_dump())
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

# def create_teams(db: Session, teams: list[schemas.TeamBase]) -> list[models.Team]:
#     db_teams = [models.Team(**team.dict()) for team in teams]
#     db.add_all(db_teams)
#     db.commit()
#     for team in db_teams:
#         db.refresh(team)
#     return db_teams


def update_team(db: Session, team_id: int, team_update: schemas.TeamUpdate) -> models.Team | None:
    obj = get_team(db, team_id)
    if not obj:
        return None
    for k, v in team_update.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_team(db: Session, team_id: int) -> models.Team | None:
    obj = get_team(db, team_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj


def team_exists(db: Session, team_id: int) -> bool:
    return db.query(models.Team).filter(models.Team.id == team_id).first() is not None


def team_exists_name_shortcut(db: Session, name: str, shortcut: str | None) -> bool:
    """Check if a team with the given name OR shortcut already exists."""
    if shortcut:
        return db.query(models.Team).filter(
            (models.Team.name == name) | (models.Team.shortcut == shortcut)
        ).first() is not None
    return db.query(models.Team).filter(models.Team.name == name).first() is not None

# def get_id_by_shortcut(db: Session, shortcut: str) -> int | None:
#     team = db.query(models.Team).filter(models.Team.shortcut == shortcut).first()
#     if team:
#         return team.id
#     return None

def get_id_by_name(db: Session, name: str) -> int | None:
    team = db.query(models.Team).filter(models.Team.name == name).first()
    if team:
        return team.id
    return None





def get_id_by_shortcut(db: Session, shortcut: str) -> int | None:
    team = db.query(models.Team).filter(models.Team.shortcut == shortcut).first()
    if team:
        return team.id
    return None


def get_team_by_nickname(db: Session, nickname: str) -> models.Team | None:
    """Get team by nickname with players loaded."""
    return db.query(models.Team).options(
        selectinload(models.Team.players)
    ).filter(models.Team.nickname == nickname).first()


def get_teams_by_city(db: Session, city: str, skip: int = 0, limit: int = 100) -> list[models.Team]:
    """Get all teams in a specific city."""
    return db.query(models.Team).filter(
        models.Team.city == city
    ).offset(skip).limit(limit).all()


def search_teams(db: Session, query: str, skip: int = 0, limit: int = 100) -> list[models.Team]:
    """Search teams by name, nickname, or shortcut (case-insensitive partial match)."""
    search_pattern = f"%{query}%"
    return db.query(models.Team).filter(
        (models.Team.name.ilike(search_pattern)) |
        (models.Team.nickname.ilike(search_pattern)) |
        (models.Team.shortcut.ilike(search_pattern))
    ).offset(skip).limit(limit).all()


def get_team_with_games(db: Session, team_id: int) -> models.Team | None:
    """Get team with all home and away games loaded."""
    return db.query(models.Team).options(
        selectinload(models.Team.players),
        selectinload(models.Team.home_games),
        selectinload(models.Team.away_games)
    ).filter(models.Team.id == team_id).first()


def get_teams_by_coach(db: Session, coach: str) -> list[models.Team]:
    """Get all teams managed by a specific coach."""
    return db.query(models.Team).filter(models.Team.coach == coach).all()