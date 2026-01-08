from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import crud.venues as crud
from schemas import venues as schemas
from database import get_db
import models

router = APIRouter(prefix="/venues", tags=["venues"])


@router.get("/count", response_model=dict)
def get_venues_count(db: Session = Depends(get_db)):
    """Get the total number of venues in the database."""
    count = db.query(models.Venue).count()
    return {"count": count}


@router.get("/search", response_model=List[schemas.VenueResponse])
def search_venues(
    q: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search venues by name (case-insensitive partial match)."""
    if not q or len(q.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query must be at least 2 characters"
        )
    limit = max(1, min(limit, 50))
    search_pattern = f"%{q.strip()}%"
    venues = db.query(models.Venue).filter(
        models.Venue.name.ilike(search_pattern)
    ).offset(skip).limit(limit).all()
    return venues


@router.get("/city/{city}", response_model=List[schemas.VenueResponse])
def get_venues_by_city(
    city: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all venues in a specific city."""
    limit = max(1, min(limit, 50))
    venues = db.query(models.Venue).filter(
        models.Venue.city.ilike(city)
    ).offset(skip).limit(limit).all()
    if not venues:
        raise HTTPException(status_code=404, detail=f"No venues found in city: {city}")
    return venues


@router.get("/", response_model=List[schemas.VenueResponse], status_code=status.HTTP_200_OK)
def get_venues(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """Get all venues with pagination."""
    limit = max(1, min(limit, 50))
    return crud.get_venues(db, skip=skip, limit=limit)

@router.get("/{venue_id}", response_model=schemas.VenueResponse, status_code=status.HTTP_200_OK)
def get_venue(venue_id: int, db: Session = Depends(get_db)):
    """Get a specific venue by ID."""
    venue = crud.get_venue(db, venue_id=venue_id)
    if not venue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    return venue


@router.post("/", response_model=schemas.VenueResponse, status_code=status.HTTP_201_CREATED)
def create_venue(venue: schemas.VenueBase, db: Session = Depends(get_db)):
    """Create a new venue."""
    existing_venue = crud.get_venue_by_name(db, venue.name)
    if existing_venue:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A venue with this name already exists",
        )
    return crud.create_venue(db, venue)


@router.put("/{venue_id}", response_model=schemas.VenueResponse, status_code=status.HTTP_200_OK)
def update_venue(venue_id: int, venue_update: schemas.VenueUpdate, db: Session = Depends(get_db)):
    """Update an existing venue."""
    existing_venue = crud.get_venue(db, venue_id=venue_id)
    if not existing_venue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    
    # Check for name conflict only if name is being updated
    if venue_update.name is not None:
        venue_with_same_name = crud.get_venue_by_name(db, venue_update.name)
        # Only raise error if it's a different venue with the same name
        if venue_with_same_name:
            if int(venue_with_same_name.id) != venue_id:  # type: ignore
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Another venue with this name already exists",
                )
    
    updated_venue = crud.update_venue(db, venue_id=venue_id, venue_update=venue_update.model_dump(exclude_unset=True))
    return updated_venue


@router.delete("/{venue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_venue(venue_id: int, db: Session = Depends(get_db)):
    """Delete a venue by ID."""
    existing_venue = crud.get_venue(db, venue_id=venue_id)
    if not existing_venue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    crud.delete_venue(db, venue_id=venue_id)
    return
