from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/teams", tags=["teams"])

@router.post("/", response_model=schemas.Team, status_code=status.HTTP_201_CREATED)
def create_team(team: schemas.TeamCreate, db: Session = Depends(get_db)):
    # optionally check uniqueness by name here
    return crud.create_team(db, team)

@router.get("/", response_model=List[schemas.Team])
def read_teams(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_teams(db, skip, limit)

@router.post("/batch", response_model=List[schemas.Team], status_code=status.HTTP_201_CREATED)
def create_teams(teams: List[schemas.TeamCreate], db: Session = Depends(get_db)):
    return crud.create_teams(db, teams)

@router.get("/{team_id}", response_model=schemas.Team)
def read_team(team_id: str, db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id)
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
    return db_team

@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_team(team_id: str, db: Session = Depends(get_db)):
    ok = crud.delete_team(db, team_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Team not found")
    return None

@router.put("/{team_id}", response_model=schemas.Team)
def replace_team(team_id: str, team: schemas.TeamCreate, db: Session = Depends(get_db)):
    updated = crud.update_team(db, team_id, team.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Team not found")
    return updated