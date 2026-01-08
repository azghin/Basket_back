from pydantic import BaseModel
from typing import List
import schemas.players as pl

class TeamBase(BaseModel):
    name: str
    city: str | None = None
    shortcut: str | None = None
    nickname: str | None = None
    coach: str | None = None
    logo_url: str | None = None
    
class Team(TeamBase):
    id: int

    class Config:
        from_attributes = True


class TeamResponse(TeamBase):
    id: int

    class Config:
        from_attributes = True

class TeamDetail(TeamBase):
    id: int
    players: List[pl.Player] = []
    
    class Config:
        from_attributes = True
        
class TeamUpdate(BaseModel):
    name: str | None = None
    city: str | None = None
    shortcut: str | None = None
    nickname: str | None = None
    coach: str | None = None
    logo_url: str | None = None

class TeamBulkCreate(BaseModel):
    teams: List[TeamBase]
    existing_teams: List[dict] = []
