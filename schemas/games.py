from pydantic import BaseModel, field_validator, Field
from typing import List, Dict, Any
from datetime import datetime
from enum import Enum

class GameStatus(str, Enum):
    SCHEDULED = "Scheduled"
    ONGOING = "Ongoing"
    COMPLETED = "Completed"

class GameBase(BaseModel):
    home_team_id: int
    away_team_id: int
    date: datetime | None = None
    status: GameStatus = GameStatus.SCHEDULED
    home_team_score: int | None = None
    away_team_score: int | None = None
    quarter_scores: Dict[str, Any] | None = None
    venue_id: int | None = None

class Game(GameBase):
    id: int
    
    class Config:
        from_attributes = True

class GameUpdate(BaseModel):
    date: datetime | None = None
    status: GameStatus | None = None
    home_team_id: int | None = None
    away_team_id: int | None = None
    home_team_score: int | None = None
    away_team_score: int | None = None
    quarter_scores: Dict[str, Any] | None = None
    venue_id: int | None = None

class GameResponse(BaseModel):
    id: int
    status: GameStatus
    date: datetime | None = None
    home_team_score: int | None = None
    away_team_score: int | None = None
    quarter_scores: Dict[str, Any] | None = None
    home_team: str | None = None
    away_team: str | None = None
    venue: str | None = None

    @field_validator("home_team", mode="before")
    @classmethod
    def extract_home_team_name(cls, value):
        return getattr(value, "name", value)

    @field_validator("away_team", mode="before")
    @classmethod
    def extract_away_team_name(cls, value):
        return getattr(value, "name", value)

    @field_validator("venue", mode="before")
    @classmethod
    def extract_venue_name(cls, value):
        return getattr(value, "name", value)

    class Config:
        from_attributes = True

class GameList(BaseModel):
    games: List[GameResponse]

class ScoreUpdate(BaseModel):
    team_id: int
    points: int
    quarter: int = Field(ge=1, le=4, description="Quarter number (1-4)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "team_id": 1,
                "points": 25,
                "quarter": 1
            }
        }
