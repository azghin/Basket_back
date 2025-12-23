from pydantic import BaseModel , validator
from typing import  List
import schemas.players as pl

class TeamBase(BaseModel):
    # id: int
    name: str
    city: str | None = None
    shortcut: str | None = None
    coach: str | None = None
    logo_url: str | None = None
    
    def get(self, key: str):
        return getattr(self, key, None)
    
class Team(TeamBase):
    id: int

    class Config:
        from_attributes = True


class TeamResponse(TeamBase):
    id: int
    name: str
    shortcut: str | None = None
    logo_url: str | None = None

class TeamDetail(TeamBase):
    # id: int
    players: List[pl.Player] = []
    class Config:
        from_attributes = True
        
class TeamUpdate(BaseModel):
    name: str | None = None
    city: str | None = None
    shortcut: str | None = None
    coach: str | None = None
    logo_url: str | None = None

class TeamBulkCreate(BaseModel):
    teams: List[TeamBase]
    existing_teams: List[TeamBase] = []
