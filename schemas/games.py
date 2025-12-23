from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
# from schemas import teams as team_schemas
# from schemas import venues as venue_schemas

class GameBase(BaseModel):
    date: Optional[datetime] = datetime.today()
    status: Optional[str] = "Scheduled"
    home_team_id: int
    away_team_id: int
    home_team_score: Optional[int] = 0
    away_team_score: Optional[int] = 0
    quarter_scores: Optional[dict] = None  # Using dict to represent JSON
    venue_id: Optional[int] = None
    
class GameCreate(GameBase):
    pass

class GameUpdate(BaseModel):
    date: Optional[datetime] = None
    status: Optional[str] = None
    home_team_id: Optional[int] = None
    away_team_id: Optional[int] = None
    home_team_score: Optional[int] = None
    away_team_score: Optional[int] = None
    quarter_scores: Optional[dict] = None  # Using dict to represent JSON
    venue_id: Optional[int] = None
class GameResponse(BaseModel):
    id: int
    status: Optional[str] = "Scheduled"
    date: Optional[datetime] = None
    home_team_score: Optional[int] = 0
    away_team_score: Optional[int] = 0
    quarter_scores: Optional[dict] = None  # Using dict to represent JSON
    home_team: Optional[str] = None  # Home team name only
    away_team: Optional[str] = None  # Away team name only
    venue: Optional[str] = None
    
    # to delete later 
    home_team_id: int
    away_team_id: int

    # Flatten related team objects to just their names
    @validator("home_team", pre=True)
    def extract_home_team_name(cls, value):
        return getattr(value, "name", value)

    @validator("away_team", pre=True)
    def extract_away_team_name(cls, value):
        return getattr(value, "name", value)

    @validator("venue", pre=True)
    def extract_venue_name(cls, value):
        return getattr(value, "name", value)

    class Config:
        from_attributes = True

class Game(GameResponse):
    class Config:
        from_attributes = True
        
class GameList(BaseModel):
    games: List[GameResponse]


class ScoreUpdate(BaseModel):
    # game_id: int
    team_id: int
    points: int
    quarter: int
