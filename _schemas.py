from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TeamBase(BaseModel):
    id: int
    name: str
    city: str | None = None
    shortcut: str | None = None
    coach: str | None = None
    logo_url: str | None = None

class TeamResponse(BaseModel):
    name: str
    shortcut: str | None = None
    logo_url: str | None = None
    
class TeamCreate(TeamBase):
    pass

class Team(TeamBase):
    id: int

    class Config:
        from_attributes = True

class PlayerBase(BaseModel):
    id: int
    first_name: str
    last_name: str
    number: int | None = None
    position: str | None = None
    birth_date: datetime | None = None
    start_year: int | None = None
    weight: float | None = None
    height: float | None = None
    picture_url: str | None = None
    team_id: int
class PlayerCreate(PlayerBase):
    pass

class Player(PlayerBase):
    id: int
    
    class Config:
        from_attributes = True

class GameBase(BaseModel):
    home_team_id: int
    away_team_id: int
    date: Optional[datetime] = None
    home_score: int = 0
    away_score: int = 0

class GameCreate(GameBase):
    pass

class Game(GameBase):
    id: int
    
    class Config:
        from_attributes = True