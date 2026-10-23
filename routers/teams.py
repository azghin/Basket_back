import json
from fastapi import APIRouter, Depends, HTTPException, status , Body, File, UploadFile, Request
from sqlalchemy.orm import Session
from typing import List, Union, Optional
import csv,io

# import crud
import crud.teams as crud
from schemas import teams as schemas
from database import get_db
from utils.data_cleaning import clean_team_data
import models

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("/count", response_model=dict)
def get_teams_count(db: Session = Depends(get_db)):
    """Get the total number of teams in the database."""
    count = db.query(models.Team).count()
    return {"count": count}


@router.get("/search", response_model=List[schemas.TeamResponse])
def search_teams(
    q: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search teams by name, nickname, or shortcut (case-insensitive partial match)."""
    if not q or len(q.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query must be at least 2 characters"
        )
    limit = max(1, min(limit, 50))
    return crud.search_teams(db, q.strip(), skip, limit)


@router.get("/", response_model=List[schemas.TeamResponse])
def get_teams(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    # Enforce maximum limit of 10 and minimum of 1
    limit = max(1, min(limit, 10))
    return crud.get_teams(db, skip, limit)


@router.get("/{team_id}", response_model=schemas.TeamDetail)
def get_team(team_id: int, db: Session = Depends(get_db)):
    db_team = crud.get_team(db, team_id)
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
    return db_team


@router.post("/", response_model=schemas.Team, status_code=status.HTTP_201_CREATED)
def create_team(team: schemas.TeamBase, db: Session = Depends(get_db)):
    # optionally check uniqueness by name here
    existing_team = crud.get_team_by_name(db, team.name)
    existing_shortcut = crud.get_team_by_shortcut(db, team.shortcut)
    if existing_team or existing_shortcut:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A team with this name or shortcut already exists",
        )
    return crud.create_team(db, team)

@router.post("/bulk/json", response_model=schemas.TeamBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_teams_json(teams: List[dict] , db: Session = Depends(get_db)):
    if not teams:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No teams provided")
    payload_teams = []
    existing_teams = []
    cleaned_teams = []
    for team in teams:
        cleaned_team = clean_team_data(team)
        # if cleaned_team:
        #     cleaned_teams.append(cleaned_team)
        existing_team = crud.get_team_by_name(db, cleaned_team.get('name', ''))
        if existing_team:
            existing_teams.append(team)
        else:
            payload_teams.append(schemas.TeamBase(**cleaned_team)) # type: ignore
            crud.create_team(db, schemas.TeamBase(**cleaned_team)) # type: ignore
    return dict(teams=payload_teams, existing_teams=existing_teams)

@router.post("/bulk/csv", response_model=schemas.TeamBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_teams_csv(file: UploadFile , db: Session = Depends(get_db)):
    if file.content_type != 'text/csv':
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported file type. Please upload a CSV file.")
    
    content = await file.read()
    decoded = content.decode('utf-8')
    if decoded is None :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty CSV file")
    teams = csv.DictReader(io.StringIO(decoded))
    
    payload_teams = []
    existing_teams = []
    
    for team in teams:
        cleaned_team = clean_team_data(team)
        existing_team = crud.get_team_by_name(db, cleaned_team.get('name', '')) # type: ignore
        if existing_team:
            existing_teams.append(team)
        else:
            payload_teams.append(schemas.TeamBase(**cleaned_team)) # type: ignore
            crud.create_team(db, schemas.TeamBase(**cleaned_team))  # type: ignore
    
    return dict(teams=payload_teams, existing_teams=existing_teams)

@router.post("/bulk", response_model=schemas.TeamBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_teams(request: Request, 
                       teams: Union[List[schemas.TeamBase], None] = Body(default=None), 
                       file: UploadFile | None = File(default=None),
                       db: Session = Depends(get_db)):
    content_type = request.headers.get('content-type', '')
    payload_teams = []
    existing_teams = []
    if 'application/json' in content_type:
        teams = await request.json()
        if teams is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No teams provided in request body")
       
    elif 'multipart/form-data' in content_type:
        if file is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")
        if file.content_type == 'text/csv':
            content = await file.read()
            decoded = content.decode('utf-8')
            if decoded is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to decode CSV file")
            teams = csv.DictReader(io.StringIO(decoded)) # type: ignore

        elif file.content_type == 'application/json':
            content = await file.read()
            teams = json.loads(content)
    else:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported Content-Type")

    for team in teams:
        keys = team.keys()
        if "shortcut" not in keys and "abbreviation" in keys  and "name" not in keys and "full_name" in keys :
            team['shortcut'] = team.pop('abbreviation')
            team['name'] = team.pop('full_name')


        if  not team.get('name'):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each team must have a name")
        team_exist = crud.team_exists_name_shortcut(db, team.get('name'), team.get('shortcut'))

        if not team_exist:
            payload_teams.append(schemas.TeamBase(**team))
            crud.create_team(db, schemas.TeamBase(**team))
        else:
            existing_teams.append(schemas.TeamBase(**team)) 
    if not payload_teams and existing_teams:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="All provided teams already exist")
    return dict(teams=payload_teams, existing_teams=existing_teams)



@router.put("/{team_id}", response_model=schemas.Team)
def update_team(team_id: int, team: schemas.TeamUpdate, db: Session = Depends(get_db)):
    updated = crud.update_team(db, team_id, team)
    if not updated:
        raise HTTPException(status_code=404, detail="Team not found")
    return updated

@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_team(team_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_team(db, team_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Team not found")
    return None


@router.get("/city/{city}", response_model=List[schemas.TeamResponse])
def get_teams_by_city(
    city: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all teams in a specific city."""
    limit = max(1, min(limit, 50))
    teams = crud.get_teams_by_city(db, city, skip, limit)
    if not teams:
        raise HTTPException(status_code=404, detail=f"No teams found in city: {city}")
    return teams


@router.get("/coach/{coach}", response_model=List[schemas.TeamResponse])
def get_teams_by_coach(coach: str, db: Session = Depends(get_db)):
    """Get all teams managed by a specific coach."""
    teams = crud.get_teams_by_coach(db, coach)
    if not teams:
        raise HTTPException(status_code=404, detail=f"No teams found for coach: {coach}")
    return teams


@router.get("/shortcut/{shortcut}", response_model=schemas.TeamResponse)
def get_team_by_shortcut(shortcut: str, db: Session = Depends(get_db)):
    """Get a team by its shortcut/abbreviation."""
    team = crud.get_team_by_shortcut(db, shortcut.upper())
    if not team:
        raise HTTPException(status_code=404, detail=f"Team with shortcut '{shortcut}' not found")
    return team


@router.get("/{team_id}/games", response_model=schemas.TeamDetail)
def get_team_with_games(team_id: int, db: Session = Depends(get_db)):
    """Get a team with all its home and away games."""
    team = crud.get_team_with_games(db, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team