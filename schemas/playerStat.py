from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from schemas.players import PlayerBase


class PlayerStatBase(BaseModel):
    """Base schema for player stats - all fields are optional with defaults."""
    points: int = Field(default=0, ge=0)
    minutes_played: float = Field(default=0.0, ge=0)
    field_goals_made: int = Field(default=0, ge=0)
    field_goals_attempted: int = Field(default=0, ge=0)
    three_point_made: int = Field(default=0, ge=0)
    three_point_attempted: int = Field(default=0, ge=0)
    free_throws_made: int = Field(default=0, ge=0)
    free_throws_attempted: int = Field(default=0, ge=0)
    rebounds: int = Field(default=0, ge=0)
    offensive_rebounds: int = Field(default=0, ge=0)
    defensive_rebounds: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    steals: int = Field(default=0, ge=0)
    blocks: int = Field(default=0, ge=0)
    turnovers: int = Field(default=0, ge=0)
    fouls: int = Field(default=0, ge=0)


class PlayerStatCreate(BaseModel):
    """Schema for creating a new player stat record."""
    player_id: int
    team_id: int
    game_id: int


class PlayerStatUpdate(BaseModel):
    """Schema for updating player stats - all fields optional."""
    points: int | None = Field(default=None, ge=0)
    minutes_played: float | None = Field(default=None, ge=0)
    field_goals_made: int | None = Field(default=None, ge=0)
    field_goals_attempted: int | None = Field(default=None, ge=0)
    three_point_made: int | None = Field(default=None, ge=0)
    three_point_attempted: int | None = Field(default=None, ge=0)
    free_throws_made: int | None = Field(default=None, ge=0)
    free_throws_attempted: int | None = Field(default=None, ge=0)
    rebounds: int | None = Field(default=None, ge=0)
    offensive_rebounds: int | None = Field(default=None, ge=0)
    defensive_rebounds: int | None = Field(default=None, ge=0)
    assists: int | None = Field(default=None, ge=0)
    steals: int | None = Field(default=None, ge=0)
    blocks: int | None = Field(default=None, ge=0)
    turnovers: int | None = Field(default=None, ge=0)
    fouls: int | None = Field(default=None, ge=0)


class PlayerStatResponse(PlayerStatBase):
    """Response schema for player stats with identifiers and related data."""
    player_id: int
    team_id: int
    game_id: int
    player: Optional[PlayerBase] = None

    class Config:
        from_attributes = True


class PlayerStatGameResponse(BaseModel):
    """Response schema for all player stats in a game."""
    game_id: int
    stats: List[PlayerStatResponse] = []


class PlayerCareerStats(BaseModel):
    """Response schema for aggregated career stats."""
    games_played: int
    totals: dict
    averages: dict
    percentages: dict


class GameLeader(BaseModel):
    """Response schema for game leaders."""
    player_id: int
    player_name: str | None = None
    team_id: int
    value: int | float