import json
from fastapi import APIRouter, Depends, HTTPException, status , Body, File, UploadFile, Request
from sqlalchemy.orm import Session
from typing import List, Union
import csv,io

# import crud
import crud.teams as crud
from schemas import teams as schemas
from database import get_db

router = APIRouter(prefix="/teams", tags=["teams"])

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
def create_team(team: schemas.TeamCreate, db: Session = Depends(get_db)):
    # optionally check uniqueness by name here
    existing_team = crud.get_team_by_name(db, team.name)
    if existing_team:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A team with this name already exists",
        )
    return crud.create_team(db, team)


@router.post("/bulk", response_model=List[schemas.Team], status_code=status.HTTP_201_CREATED)
async def create_teams(request: Request, 
                       teams: Union[List[schemas.TeamCreate], None] = Body(default=None), 
                       file: UploadFile | None = File(default=None),
                       db: Session = Depends(get_db)):
    content_type = request.headers.get('content-type', '')
    payload_teams = []
    existing_teams = []
    if 'application/json' in content_type:
        teams = await request.json()
        if teams is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No teams provided in request body")
        for team in teams:
            if not hasattr(team, 'name') or not team.name:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each team must have a name")
            team_exist = crud.get_team(db, int(team.dict()['id'])) if 'id' in team.dict() and str(team.dict()['id']).isdigit() else None
            if not team_exist:
                payload_teams.append(schemas.TeamCreate(**team.dict()))
            else:
                existing_teams.append(team)
    elif 'multipart/form-data' in content_type:
        if file is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")
        if file.content_type == 'text/csv':
            content = await file.read()
            decoded = content.decode('utf-8')
            reader = csv.DictReader(io.StringIO(decoded))
            for row in reader:
                if 'name' not in row or not row['name']:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each team must have a name")
                team_exist = crud.get_team(db,int(row['id'])) if 'id' in row and row['id'].isdigit() else None
                if not team_exist:
                    payload_teams.append(schemas.TeamCreate(**row))
                else:
                    existing_teams.append(row)
            
        elif file.content_type == 'application/json':
            content = await file.read()
            teams_data = json.loads(content)
            for team_data in teams_data:
                if 'name' not in team_data or not team_data['name'] :
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each team must have a name")
                team_exist = crud.get_team_by_name(db, team_data['name'])
                if not team_exist:
                    payload_teams.append(schemas.TeamCreate(**team_data))
                else:
                    existing_teams.append(team_data)
    else:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported Content-Type")

    created_teams = []
    for team in payload_teams:
        created_team = crud.create_team(db, team)
        created_teams.append(created_team)
    return created_teams


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_team(team_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_team(db, team_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Team not found")
    return None

@router.put("/{team_id}", response_model=schemas.Team)
def replace_team(team_id: int, team: schemas.TeamCreate, db: Session = Depends(get_db)):
    updated = crud.update_team(db, team_id, team.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Team not found")
    return updated