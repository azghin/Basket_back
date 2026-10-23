import csv , datetime , io
from fastapi import APIRouter, Depends, HTTPException, status , Body ,Request , UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import json

import crud.players as crud
import crud.teams as team_crud
# import schemas
from schemas import players as schemas
from database import get_db
from utils.data_cleaning import clean_player_data
import models





router = APIRouter(prefix="/players", tags=["players"])

player_position_map = {
        'PG': 'Point Guard',
        'SG': 'Shooting Guard',
        'SF': 'Small Forward',
        'PF': 'Power Forward',
        'C': 'Center'
    }


@router.get("/count", response_model=dict)
def get_players_count(db: Session = Depends(get_db)):
    """Get the total number of players in the database."""
    count = db.query(models.Player).count()
    return {"count": count}


@router.get("/search", response_model=List[schemas.PlayerDetail])
def search_players(
    q: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search players by first name or last name (case-insensitive partial match)."""
    if not q or len(q.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query must be at least 2 characters"
        )
    limit = max(1, min(limit, 50))
    return crud.search_players(db, q.strip(), skip, limit)


@router.get("/team/{team_id}", response_model=List[schemas.PlayerDetail])
def get_players_by_team(
    team_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all players belonging to a specific team."""
    # Verify team exists
    team = team_crud.get_team(db, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    limit = max(1, min(limit, 50))
    return crud.get_players_by_team(db, team_id, skip, limit)


@router.get("/position/{position}", response_model=List[schemas.PlayerDetail])
def get_players_by_position(
    position: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all players by position (PG, SG, SF, PF, C)."""
    # Normalize position
    position_upper = position.upper()
    if position_upper not in player_position_map:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid position. Must be one of: {', '.join(player_position_map.keys())}"
        )
    limit = max(1, min(limit, 50))
    players = db.query(models.Player).filter(
        models.Player.position == player_position_map.get(position_upper, position)
    ).offset(skip).limit(limit).all()
    return players


@router.get("/", response_model=List[schemas.PlayerDetail])
def get_players(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 10))
    return crud.get_players(db, skip=skip, limit=limit)



@router.get("/{player_id}", response_model=schemas.PlayerDetail)
def get_player(player_id: int, db: Session = Depends(get_db)):
    db_player = crud.get_player(db, player_id)
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player


@router.post("/", response_model=schemas.Player, status_code=status.HTTP_201_CREATED)
def create_player(player: schemas.PlayerBase, db: Session = Depends(get_db)):
    # check uniqueness by name here
    existing_player = crud.get_player_by_name(db, player.first_name, player.last_name)
    if existing_player:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A player with this name already exists",
        )
    return crud.create_player(db, player)


@router.post("/bulk/json", response_model=schemas.PlayerBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_players_json(players: List[dict], db: Session = Depends(get_db)):
    
    if not players:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No players provided")
    payload_players = []
    existing_players = []
    # cleaned_players = []
    
    for player in players:
        cleaned_player = clean_player_data(player, db)
        # if cleaned_player:
        #     cleaned_players.append(cleaned_player)
        existing_player = crud.get_player_by_name(db, cleaned_player.get('first_name'), cleaned_player.get('last_name')) # type: ignore
        if existing_player:
            existing_players.append(existing_player)
        else:
            # if cleaned_player.get('team_id') is None: # type: ignore
            #     continue
            payload_players.append(schemas.PlayerBase(**cleaned_player))# type: ignore
            crud.create_player(db, schemas.PlayerBase(**cleaned_player))# type: ignore
    
    return dict(players=payload_players, existing=existing_players)


@router.post("/bulk/file", response_model=schemas.PlayerBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_players_file(file: UploadFile, db: Session = Depends(get_db)):
    """Create multiple players from a CSV or JSON file."""
    players_data = []
    
    if file.content_type == 'text/csv': 
        content = await file.read()
        decoded = content.decode('utf-8')
        if not decoded:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty CSV file")
        players_data = list(csv.DictReader(io.StringIO(decoded)))
    elif file.content_type == 'application/json':
        content = await file.read()
        players_data = json.loads(content)
    else:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file type. Please upload a CSV or JSON file."
        )
        
    payload_players = []
    existing_players = []
    
    for player in players_data:
        cleaned_player = clean_player_data(player, db)
        # print(cleaned_player)
        if not cleaned_player:
            continue
        existing_player = crud.get_player_by_name(db, cleaned_player.get('first_name', ''), cleaned_player.get('last_name', ''))
        if existing_player:
            existing_players.append(existing_player)
        else:
            if cleaned_player.get('team_id') is None:
                # print("No team_id found, skipping player")
                continue
            payload_players.append(schemas.PlayerBase(**cleaned_player))
            crud.create_player(db, schemas.PlayerBase(**cleaned_player))
     
    return dict(players=payload_players, existing=existing_players)

@router.post("/bulk", response_model=schemas.PlayerBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_players( request: Request,
                   players: List[dict] | None = Body(default=None),
                   file: UploadFile | None = File(default=None),
                   db: Session = Depends(get_db)):
    """Create multiple players from JSON body, JSON file, or CSV file."""
    
    content_type = request.headers.get('content-type', '')
    payload_players = []
    existing_players = []
    players_data: list = []
    
    if 'application/json' in content_type:
        players_data = await request.json()
        if not players_data:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No players provided in request body")
    elif 'multipart/form-data' in content_type:
        if file is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")
        if file.content_type == 'text/csv': 
            content = await file.read()
            decoded = content.decode('utf-8')
            if not decoded:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty CSV file")
            players_data = list(csv.DictReader(io.StringIO(decoded)))
        elif file.content_type == 'application/json':
            content = await file.read()
            players_data = json.loads(content)
        else:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Unsupported file type. Please upload a CSV or JSON file."
            )
    else:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported Content-Type")

    for player in players_data:
        cleaned_player = clean_player_data(player, db)
        if not cleaned_player:
            continue
        existing_player = crud.get_player_by_name(db, cleaned_player.get('first_name', ''), cleaned_player.get('last_name', ''))
        if existing_player:
            existing_players.append(existing_player)
        else:
            if cleaned_player.get('team_id') is None:
                continue
            payload_players.append(schemas.PlayerBase(**cleaned_player))
            crud.create_player(db, schemas.PlayerBase(**cleaned_player))

    if not payload_players and existing_players:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="All provided players already exist")
    return dict(players=payload_players, existing=existing_players)


@router.delete("/{player_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_player(player_id: int, db: Session = Depends(get_db)):
    success = crud.delete_player(db, player_id)
    if not success:
        raise HTTPException(status_code=404, detail="Player not found")
    return

@router.put("/{player_id}", response_model=schemas.Player)
def update_player(player_id: int, player_update: schemas.PlayerUpdate, db: Session = Depends(get_db)):
    db_player = crud.update_player(db, player_id, player_update)
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player



