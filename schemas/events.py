from pydantic import BaseModel, field_validator, Field
from typing import List, Dict, Any
from datetime import time
from enum import Enum

class EventType(str, Enum):
    # Scoring events
    FIELD_GOAL_2PT = "FIELD_GOAL_2PT"
    FIELD_GOAL_3PT = "FIELD_GOAL_3PT"
    FREE_THROW = "FREE_THROW"
    
    # Missed shots
    FIELD_GOAL_2PT_MISS = "FIELD_GOAL_2PT_MISS"
    FIELD_GOAL_3PT_MISS = "FIELD_GOAL_3PT_MISS"
    FREE_THROW_MISS = "FREE_THROW_MISS"
    
    # Rebounds
    OFFENSIVE_REBOUND = "OFFENSIVE_REBOUND"
    DEFENSIVE_REBOUND = "DEFENSIVE_REBOUND"
    
    # Other events
    ASSIST = "ASSIST"
    STEAL = "STEAL"
    BLOCK = "BLOCK"
    TURNOVER = "TURNOVER"
    FOUL = "FOUL"
    TECHNICAL_FOUL = "TECHNICAL_FOUL"
    FLAGRANT_FOUL = "FLAGRANT_FOUL"
    
    # Game events
    TIMEOUT = "TIMEOUT"
    SUBSTITUTION = "SUBSTITUTION"
    JUMP_BALL = "JUMP_BALL"
    
    # Quarter events
    QUARTER_START = "QUARTER_START"
    QUARTER_END = "QUARTER_END"
    GAME_START = "GAME_START"
    GAME_END = "GAME_END"

class EventBase(BaseModel):
    game_id: int
    team_id: int | None = None
    player_id: int | None = None
    event_type: EventType
    quarter: int = Field(ge=1, le=8, description="Quarter number (1-4 regular, 5-8 overtime)")
    game_clock: time | None = None
    additional_info: Dict[str, Any] | None = None

class Event(EventBase):
    id: int
    
    class Config:
        from_attributes = True

class EventUpdate(BaseModel):
    game_id: int | None = None
    team_id: int | None = None
    player_id: int | None = None
    event_type: EventType | None = None
    quarter: int | None = Field(None, ge=1, le=8, description="Quarter number (1-4 regular, 5-8 overtime)")
    game_clock: time | None = None
    additional_info: Dict[str, Any] | None = None

class EventResponse(BaseModel):
    id: int
    game_id: int
    team_id: int | None = None
    player_id: int | None = None
    event_type: EventType
    quarter: int
    game_clock: time | None = None
    additional_info: Dict[str, Any] | None = None
    team: str | None = None
    player: str | None = None

    @field_validator("team", mode="before")
    @classmethod
    def extract_team_name(cls, value):
        if value is None:
            return None
        return getattr(value, "name", value)

    @field_validator("player", mode="before")
    @classmethod
    def extract_player_name(cls, value):
        if value is None:
            return None
        # Combine first_name and last_name if it's a player object
        if hasattr(value, 'first_name') and hasattr(value, 'last_name'):
            return f"{value.first_name} {value.last_name}".strip()
        return getattr(value, "name", value)

    class Config:
        from_attributes = True

class EventList(BaseModel):
    events: List[EventResponse]