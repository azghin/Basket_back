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


# Shot events that require x, y coordinates
SHOT_EVENTS = {
    EventType.FIELD_GOAL_2PT,
    EventType.FIELD_GOAL_3PT,
    EventType.FREE_THROW,
    EventType.FIELD_GOAL_2PT_MISS,
    EventType.FIELD_GOAL_3PT_MISS,
    EventType.FREE_THROW_MISS,
}

# Scoring events that also require points
SCORING_EVENTS = {
    EventType.FIELD_GOAL_2PT,
    EventType.FIELD_GOAL_3PT,
    EventType.FREE_THROW,
}


class EventBase(BaseModel):
    game_id: int
    team_id: int | None = None
    player_id: int | None = None
    event_type: EventType
    quarter: int = Field(ge=1, le=8, description="Quarter number (1-4 regular, 5-8 overtime)")
    game_clock: time | None = None
    additional_info: Dict[str, Any] | None = Field(
        default=None,
        description="Additional event data. For shot events, requires 'x' and 'y' court coordinates. For made shots, also requires 'points'."
    )

    @field_validator('additional_info', mode='after')
    @classmethod
    def validate_shot_coordinates(cls, v, info):
        """Validate that shot events have required x, y coordinates and points."""
        event_type = info.data.get('event_type')
        if event_type is None:
            return v
        
        if event_type in SHOT_EVENTS:
            if v is None:
                raise ValueError("Shot events require 'additional_info' with 'x', 'y' coordinates")
            if 'x' not in v:
                raise ValueError("Shot events require 'x' coordinate in additional_info")
            if 'y' not in v:
                raise ValueError("Shot events require 'y' coordinate in additional_info")
            if not isinstance(v.get('x'), (int, float)):
                raise ValueError("'x' must be a number")
            if not isinstance(v.get('y'), (int, float)):
                raise ValueError("'y' must be a number")
            
            # Validate points for scoring events (made shots)
            if event_type in SCORING_EVENTS:
                if 'points' not in v:
                    raise ValueError("Scoring events require 'points' in additional_info")
                if not isinstance(v.get('points'), int):
                    raise ValueError("'points' must be an integer")
        
        return v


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
        if hasattr(value, "first_name") and hasattr(value, "last_name"):
            return f"{value.first_name} {value.last_name}"
        return getattr(value, "name", value)
    
    class Config:
        from_attributes = True

class EventList(BaseModel):
    events: List[EventResponse]
    total: int