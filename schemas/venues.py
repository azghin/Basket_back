from pydantic import BaseModel, Field
from typing import List

class VenueBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="Venue name")
    city: str | None = Field(None, max_length=100, description="City where venue is located")
    address: str | None = Field(None, max_length=500, description="Full address of the venue")
    capacity: int | None = Field(None, gt=0, description="Seating capacity (must be positive)")

class Venue(VenueBase):
    id: int
    
    class Config:
        from_attributes = True

class VenueResponse(VenueBase):
    id: int
    
    class Config:
        from_attributes = True

class VenueUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200, description="Venue name")
    city: str | None = Field(None, max_length=100, description="City where venue is located")
    address: str | None = Field(None, max_length=500, description="Full address of the venue")
    capacity: int | None = Field(None, gt=0, description="Seating capacity (must be positive)")

class VenueList(BaseModel):
    venues: List[VenueResponse]