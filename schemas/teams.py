from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import schemas.players as pl

class TeamBase(BaseModel):
    # id: int
    name: str
    city: str | None = None
    shortcut: str | None = None
    coach: str | None = None
    logo_url: str | None = None

class TeamResponse(BaseModel):
    id: int
    name: str
    shortcut: str | None = None
    logo_url: str | None = None
    # def getName(self):
    #     return self.name    
    # players: List[pl.PlayerBase] = []

class TeamDetail(TeamBase):
    id: int
    players: List[pl.Player] = []

    class Config:
        from_attributes = True

class TeamCreate(TeamBase):
    pass

class Team(TeamBase):
    id: int

    class Config:
        from_attributes = True
