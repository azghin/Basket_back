from pydantic import BaseModel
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

class Event(EventResponse):
    class Config:
        from_attributes = True