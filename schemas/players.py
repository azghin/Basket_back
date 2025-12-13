from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
# from crud.teams import get_team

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
    
class PlayerCreate(PlayerBase):
    pass


class PlayerTeam(BaseModel):
    first_name: str
    last_name: str
    number: int | None = None
    position: str | None = None
    picture_url: str | None = None


class PlayerResponse(PlayerTeam):
    team_name: str | None = None


class PlayerDetail(PlayerBase):
    id: int
    team_name: str | None = None

    class Config:
        from_attributes = True

class Player(PlayerBase):
    id: int
    
    class Config:
        from_attributes = True
