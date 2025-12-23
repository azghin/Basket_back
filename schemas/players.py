from pydantic import BaseModel ,validator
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
    
    # def get(self,cls):
    #     return {
    #         "first_name": self.first_name,
    #         "last_name": self.last_name,
    #         "team_id": self.team_id,
    #         "number": self.number,
    #         "position": self.position,
    #         "birth_date": self.birth_date,
    #         "start_year": self.start_year,
    #         "weight": self.weight,
    #         "height": self.height,
    #         "picture_url": self.picture_url
    #     }
  
  
  
# class PlayerCreate(PlayerBase):
#     pass


class PlayerTeam(BaseModel):
    id: int
    first_name: str
    last_name: str
    team: str | None = None
    weight: float | None = None
    height: float | None = None
    number: int | None = None
    position: str | None = None
    picture_url: str | None = None

    @validator("team", pre=True)
    def extract_team_name(cls,value):
        return getattr(value,"name",value)

    class Config:
        from_attributes = True






class PlayerDetail(PlayerBase):
    id: int
    team_name: str | None = None

    class Config:
        from_attributes = True

class Player(PlayerBase):
    id: int 
    class Config:
        from_attributes = True


class PlayerBulkCreate(BaseModel):
    players: List[PlayerBase]
    existing: List[PlayerBase] = []
    
    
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