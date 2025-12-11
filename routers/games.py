from fastapi import APIRouter, Depends, HTTPException, status , Body, File, UploadFile, Request
from sqlalchemy.orm import Session
from typing import List, Union
# import csv,io

# import crud
import crud.games as crud
from schemas import games as schemas
from database import get_db

router = APIRouter(prefix="/games", tags=["games"])

@router.post("/", response_model=schemas.Game, status_code=status.HTTP_201_CREATED)
def create_game(game: schemas.GameCreate, db: Session = Depends(get_db)):
    db_game = crud.create_game(db=db, game=game)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game could not be created")
    return db_game

# @router.get("/",status_code=status.HTTP_200_OK)
# def read_games( db: Session ,skip: int = 0, limit: int = 100):
#     return crud.get_games(db, skip, limit)
@router.get("/", status_code=status.HTTP_200_OK , response_model=List[schemas.GameResponse])
def read_games(db:Session = Depends(get_db)):
    return crud.get_games(db, skip=0, limit=100)

@router.get("/{game_id}", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse)
def read_game(game_id: int, db:Session = Depends(get_db)):
    db_game = crud.get_game(db, game_id=game_id)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game


@router.put("/{game_id}", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse)
def update_game(game_id: int, game: schemas.GameCreate, db:Session = Depends(get_db)):
    db_game = crud.update_game(db, game_id=game_id, game=game)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game

@router.delete("/{game_id}", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse)
def delete_game(game_id: int, db:Session = Depends(get_db)):
    db_game = crud.delete_game(db, game_id=game_id)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game

@router.put("/{game_id}/score", status_code=status.HTTP_200_OK , response_model=schemas.GameResponse) 
def update_game_score(score_update: schemas.ScoreUpdate, db:Session = Depends(get_db)):
    db_game = crud.update_game_score(db, game_id=score_update.game_id, team_id=score_update.team_id, points=score_update.points, quarter=score_update.quarter)
    if not db_game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return db_game