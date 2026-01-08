from sqlalchemy import Column, Integer, String , Enum,DateTime,ForeignKey ,JSON, CheckConstraint
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Game (Base):
    __tablename__ = "games"
    
    # Add table-level constraints
    __table_args__ = (
        CheckConstraint('home_team_id != away_team_id', name='different_teams_constraint'),
        CheckConstraint('home_team_score >= 0', name='home_score_non_negative'),
        CheckConstraint('away_team_score >= 0', name='away_score_non_negative'),
    )

    id = Column(Integer,primary_key=True,index=True)

    date = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum("Scheduled", "Ongoing", "Completed",name='game_status'), default="Scheduled")
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    home_team_score = Column(Integer, nullable=True)
    away_team_score = Column(Integer, nullable=True)
    # Track in-place mutations on the JSON column so nested updates persist.
    quarter_scores = Column(MutableDict.as_mutable(JSON), nullable=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)

    
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    venue = relationship("Venue", back_populates="games")
    # player_stats = relationship("PlayerStat", back_populates="game")