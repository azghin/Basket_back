import json
from fastapi import APIRouter, Depends, HTTPException, status , Body, File, UploadFile, Request
from sqlalchemy.orm import Session
from typing import List, Union
import csv,io


import crud.events as crud
from schemas import events   as schemas
from database import get_db

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/", response_model=schemas.Event, status_code=status.HTTP_201_CREATED)
def create_event(event: schemas.EventCreate, db: Session = Depends(get_db)):
    return crud.create_event(db, event)