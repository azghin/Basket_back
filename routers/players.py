from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import crud
import schemas
from database import get_db

router = APIRouter(prefix="/players", tags=["players"])
@router.post("/", response_model=schemas.Player, status_code=status.HTTP_201_CREATED)
def create_player(player: schemas.PlayerCreate, db: Session = Depends(get_db)):
    # optionally check uniqueness by name here
    return crud.create_player(db, player)

@router.post("/bulk", response_model=List[schemas.Player], status_code=status.HTTP_201_CREATED)
def create_players(players: List[schemas.PlayerCreate], db: Session = Depends(get_db)):
    return crud.create_players(db, players)

@router.get("/{player_id}", response_model=schemas.Player)
def get_player(player_id: str, db: Session = Depends(get_db)):
    db_player = crud.get_player(db, player_id)
    if not db_player:
        raise HTTPException(status_code=404, detail="Player not found")
    return db_player

@router.get("/", response_model=List[schemas.Player])
def get_players(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_players(db, skip=skip, limit=limit)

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