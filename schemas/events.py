from pydantic import BaseModel, validator
from typing import Optional, List 
from datetime import time

class EventBase(BaseModel):
    game_id: int
    team_id: int
    player_id: int | None = None
    event_type: str
    quarter: int | None = None
    game_clock: time | None = None
    additional_info: dict | None = None

class EventCreate(EventBase):
    pass

class EventResponse(BaseModel):
    id: int
    game_id: int
    team_id: int
    player_id: int | None = None
    event_type: str
    quarter: int | None = None
    game_clock: time | None = None
    additional_info: dict | None = None

    team: str | None = None
    player: str | None = None

    @validator("team", pre=True, always=True)
    def extract_team_name(cls, value):
        return getattr(value, "name", value)

    @validator("player", pre=True, always=True)
    def extract_player_name(cls, value):
        return getattr(value, "name", value)

class Event(EventResponse):
    class Config:
        from_attributes = True