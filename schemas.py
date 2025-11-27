from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TeamBase(BaseModel):
    id: str
    name: str
    city: str | None = None
    shortcut: str | None = None
    coach: str | None = None
    logo_url: str | None = None

class TeamCreate(TeamBase):
    pass

class Team(TeamBase):
    id: str
    
    class Config:
        from_attributes = True

class PlayerBase(BaseModel):
    id: str
    first_name: str
    last_name: str
    number: int | None = None
    position: str | None = None
    birth_date: datetime | None = None
    start_year: int | None = None
    weight: float | None = None
    height: float | None = None
    picture_url: str | None = None
    team_id: str 
class PlayerCreate(PlayerBase):
    pass

class Player(PlayerBase):
    id: str
    
    class Config:
        from_attributes = True

class GameBase(BaseModel):
    home_team_id: str
    away_team_id: str
    date: Optional[datetime] = None
    home_score: int = 0
    away_score: int = 0

class GameCreate(GameBase):
    pass

class Game(GameBase):
    id: str
    
    class Config:
        from_attributes = True