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
@router.post("/", response_model=schemas.Player, status_code=status.HTTP_201_CREATED)
def create_player(player: schemas.PlayerCreate, db: Session = Depends(get_db)):
    # optionally check uniqueness by name here
    existing_player = crud.get_player_by_name(db, player.first_name, player.last_name)
    if existing_player:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A player with this name already exists",
        )
    return crud.create_player(db, player)

@router.post("/bulk", response_model=List[schemas.Player], status_code=status.HTTP_201_CREATED)
async def create_players( request: Request,
                   players: List[schemas.PlayerCreate] | None = Body(default=None),
                   file: UploadFile | None = File(default=None),
                   db: Session = Depends(get_db)):
    
    
    content_type = request.headers.get('content-type', '')
    payload_players = []
    existing_players = []
    if 'application/json' in content_type :
        players =  await request.json()
        if players is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No players provided in request body")
        for player in players:
            if not hasattr(player, 'first_name') or not player.first_name or not hasattr(player, 'last_name') or not player.last_name or not hasattr(player, 'team_id') or not player.team_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each player must have a first_name, last_name and a team_id")
            player_exist = crud.get_player_by_name(db, player.first_name, player.last_name)
            if not player_exist:
                payload_players.append(schemas.PlayerCreate(**player.dict()))
            else:
                existing_players.append(player)
    elif 'multipart/form-data' in content_type:
        if file is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")
        if file.content_type == 'text/csv': 
            content = await file.read()
            decoded = content.decode('utf-8')
            reader = csv.DictReader(io.StringIO(decoded))
        # reader = list(map(lambda row: {k: (int(v) if k in ['number', 'team_id', 'start_year'] and v else v) for k, v in row.items()}, reader))
            for row in reader:
                if 'name' not in row or not row['name'] and 'team_id' not in row or not row['team_id']:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each player must have a name and a team_id")
                player_exist = crud.get_player_by_name(db, str(row.get('first_name', '')), str(row.get('last_name', '')))
                if not player_exist:
                    payload_players.append(schemas.PlayerCreate(
                        first_name=str(row.get('first_name', '')),
                        last_name=str(row.get('last_name', '')),
                        position=str(row.get('position', None)) if row.get('position') else None,
                        birth_date=datetime.datetime.strptime(str(row.get('birth_date')), '%Y-%m-%d') if row.get('birth_date') else None,
                        picture_url=str(row.get('picture_url', None)) if row.get('picture_url') else None,
                        number=int(row.get('number', 0)) if row.get('number') else None,
                        team_id=int(row.get('team_id', 0)) ,
                        start_year=int(row.get('start_year', 0)) if row.get('start_year') else None
                ))
                else:
                    existing_players.append(row)
    
        elif file.content_type == 'application/json':
            content = await file.read()
            players_data = json.loads(content)
            for player_data in players_data:
                if 'first_name' not in player_data or not player_data['first_name'] or 'last_name' not in player_data or not player_data['last_name'] or 'team_id' not in player_data or not player_data['team_id']:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each player must have a first_name, last_name and a team_id")
                player_exist = crud.get_player_by_name(db, str(player_data.get('first_name', '')), str(player_data.get('last_name', '')))
                if not player_exist:
                    payload_players.append(schemas.PlayerCreate(**player_data))
                else:
                    existing_players.append(player_data)  
        else:
            raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported file type")

    return crud.create_players(db, payload_players)
    # create_players = []
    # for player in payload_players:
    #     created_player = crud.create_player(db, player)
    #     create_players.append(created_player)
    # return create_players

@router.get("/{player_id}", response_model=schemas.Player)
def get_player(player_id: str, db: Session = Depends(get_db)):
    db_player = crud.get_player(db, player_id)
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player

@router.get("/", response_model=List[schemas.PlayerResponse])
def get_players(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_players(db, skip=skip, limit=limit)
    # return [schemas.PlayerResponse.from_orm(player) for player in players]

@router.delete("/{player_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_player(player_id: str, db: Session = Depends(get_db)):
    success = crud.delete_player(db, player_id)
    if not success:
        raise HTTPException(status_code=404, detail="Player not found")
    return

@router.put("/{player_id}", response_model=schemas.Player)
def update_player(player_id: str, player_update: schemas.PlayerCreate, db: Session = Depends(get_db)):
    db_player = crud.update_player(db, player_id, player_update.dict(exclude_unset=True))
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player