import csv , datetime , io
from fastapi import APIRouter, Depends, HTTPException, status , Body ,Request , UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import json

import crud.players as crud
# import schemas
from schemas import players as schemas
from database import get_db





router = APIRouter(prefix="/players", tags=["players"])

player_position_map = {
        'PG': 'Point Guard',
        'SG': 'Shooting Guard',
        'SF': 'Small Forward',
        'PF': 'Power Forward',
        'C': 'Center'
    }

@router.get("/", response_model=List[schemas.PlayerTeam])
def get_players(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 10))
    return crud.get_players(db, skip=skip, limit=limit)



@router.get("/{player_id}", response_model=schemas.PlayerTeam)
def get_player(player_id: str, db: Session = Depends(get_db)):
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

@router.post("/bulk", response_model=schemas.PlayerBulkCreate, status_code=status.HTTP_201_CREATED)
async def create_players( request: Request,
                   players: List[schemas.PlayerBase] | None = Body(default=None),
                   file: UploadFile | None = File(default=None),
                   db: Session = Depends(get_db)):
    
    
    content_type = request.headers.get('content-type', '')
    payload_players = []
    existing_players = []
    if 'application/json' in content_type :
        players =  await request.json()
        if players is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No players provided in request body")
    elif 'multipart/form-data' in content_type:
        if file is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")
        if file.content_type == 'text/csv': 
            content = await file.read()
            decoded = content.decode('utf-8')
            if decoded is None :
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty CSV file")
            players = csv.DictReader(io.StringIO(decoded))
    
        elif file.content_type == 'application/json':
            content = await file.read()
            players = json.loads(content)
    else:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported file type")
    
    for player in players:
            if  not player.get('first_name') or not player.get('last_name'):
                continue
            existing_player = crud.get_player_by_name(db, player.get('first_name'), player.get('last_name'))
            if existing_player:
                existing_players.append(schemas.PlayerBase(**player))
            else:
                payload_players.append(schemas.PlayerBase(**player))
                if player.get('position') in player_position_map:
                    player['position'] = player_position_map[player.get('position')]
                crud.create_player(db, schemas.PlayerBase(**player))
    if not payload_players and existing_players:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No valid players to create")

    return dict(players=payload_players, existing=existing_players)


@router.delete("/{player_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_player(player_id: str, db: Session = Depends(get_db)):
    success = crud.delete_player(db, player_id)
    if not success:
        raise HTTPException(status_code=404, detail="Player not found")
    return

@router.put("/{player_id}", response_model=schemas.Player)
def update_player(player_id: str, player_update: schemas.PlayerUpdate, db: Session = Depends(get_db)):
    db_player = crud.update_player(db, player_id, player_update.model_dump())
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player