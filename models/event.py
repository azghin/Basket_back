import enum
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Float, JSON, Time, CheckConstraint
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from database import Base

class EventType(enum.Enum):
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

class Event(Base):
    __tablename__ = 'events'
    
    # Add comprehensive constraints
    __table_args__ = (
        CheckConstraint('quarter >= 1 AND quarter <= 8', name='valid_quarter'),  # Regular + overtime
        CheckConstraint(
            "(event_type IN ('TIMEOUT', 'QUARTER_START', 'QUARTER_END', 'GAME_START', 'GAME_END', 'JUMP_BALL') AND player_id IS NULL) OR "
            "(event_type NOT IN ('TIMEOUT', 'QUARTER_START', 'QUARTER_END', 'GAME_START', 'GAME_END', 'JUMP_BALL') AND player_id IS NOT NULL)",
            name='player_required_for_player_events'
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True, index=True)  # Some events like jump ball may not have team
    player_id = Column(Integer, ForeignKey('players.id'), nullable=True, index=True)
    event_type = Column(Enum(EventType), nullable=False)
    quarter = Column(Integer, nullable=False)
    game_clock = Column(Time, nullable=True)  # Time remaining in quarter
    additional_info = Column(MutableDict.as_mutable(JSON), nullable=True)

    # Relationships
    game = relationship("Game", foreign_keys=[game_id])
    team = relationship('Team', foreign_keys=[team_id])
    player = relationship('Player', foreign_keys=[player_id])
