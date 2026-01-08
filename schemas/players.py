from pydantic import BaseModel, field_validator
from typing import List
from datetime import datetime

class PlayerBase(BaseModel):
    first_name: str
    last_name: str
    team_id: int
    number: int | None = None
    position: str | None = None
    birth_date: datetime | None = None
    start_year: int | None = None
    weight: float | None = None
    height: float | None = None
    picture_url: str | None = None
    
class Player(PlayerBase):
    id: int 
    
    class Config:
        from_attributes = True

class PlayerResponse(PlayerBase):
    id: int
    
    class Config:
        from_attributes = True

class PlayerDetail(PlayerBase):
    id: int
    team: str | None = None

    @field_validator("team", mode="before")
    def extract_team_name(cls, value):
        return getattr(value, "name", value)
    class Config:
        from_attributes = True

class PlayerUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    team_id: int | None = None
    number: int | None = None
    position: str | None = None
    birth_date: datetime | None = None
    start_year: int | None = None
    weight: float | None = None
    height: float | None = None
    picture_url: str | None = None

class PlayerBulkCreate(BaseModel):
    players: List[PlayerBase]
    existing: List[PlayerBase] = []