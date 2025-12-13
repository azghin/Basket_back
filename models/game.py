from sqlalchemy import Column, Integer, String , Enum,DateTime,ForeignKey ,JSON
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Game (Base):
    __tablename__ = "games"

    id = Column(Integer,primary_key=True,index=True)

    date = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum("Scheduled", "Ongoing", "Completed",name='game_status'), default="Scheduled")
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    home_team_score = Column(Integer, nullable=True)
    away_team_score = Column(Integer, nullable=True)
    # Track in-place mutations on the JSON column so nested updates persist.
    quarter_scores = Column(MutableDict.as_mutable(JSON), nullable=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)

    
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    venue = relationship("Venue", back_populates="games")