import csv , datetime , io
from fastapi import APIRouter, Depends, HTTPException, status , Body ,Request , UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import json

import crud.venues as crud
# import schemas
from schemas import venues as schemas
from database import get_db

router = APIRouter(prefix="/venues", tags=["venues"])
@router.get("/", response_model=List[schemas.Venue], status_code=status.HTTP_200_OK)
def get_venues(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_venues(db, skip=skip, limit=limit)

@router.get("/{venue_id}", response_model=schemas.VenueResponse, status_code=status.HTTP_200_OK)
def get_venue(venue_id: int, db: Session = Depends(get_db)):
    venue = crud.get_venue(db, venue_id=venue_id)
    if not venue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    return venue


@router.post("/", response_model=schemas.VenueResponse, status_code=status.HTTP_201_CREATED)
def create_venue(venue: schemas.VenueCreate, db: Session = Depends(get_db)):
    existing_venue = crud.get_venue_by_name(db, venue.name)
    if existing_venue:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A venue with this name already exists",
        )
    return crud.create_venue(db, venue)


@router.put("/{venue_id}", response_model=schemas.VenueResponse, status_code=status.HTTP_200_OK)
def update_venue(venue_id: int, venue_update: schemas.VenueCreate, db: Session = Depends(get_db)):
    existing_venue = crud.get_venue(db, venue_id=venue_id)
    if not existing_venue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    venue_with_same_name = crud.get_venue_by_name(db, venue_update.name)
    # if venue_with_same_name and venue_with_same_name.id != venue_id:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="Another venue with this name already exists",
    #     )
    updated_venue = crud.update_venue(db, venue_id=venue_id , venue_update=venue_update.dict())
    return updated_venue

@router.delete("/{venue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_venue(venue_id: int, db: Session = Depends(get_db)):
    # existing_venue = crud.get_venue(db, venue_id=venue_id)
    # if not existing_venue:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    crud.delete_venue(db, venue_id=venue_id)
    return
