from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON
from sqlalchemy.orm import relationship
from database import Base

class PlayerStat(Base):
    __tablename__ = "player_stats"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    points = Column(Integer, nullable=True)
    minutes_played = Column(Float, nullable=True)
    field_goals_made = Column(Integer, nullable=True)
    field_goals_attempted = Column(Integer, nullable=True)
    three_point_made = Column(Integer, nullable=True)
    three_point_attempted = Column(Integer, nullable=True)
    free_throws_made = Column(Integer, nullable=True)
    free_throws_attempted = Column(Integer, nullable=True)
    rebounds = Column(Integer, nullable=True)
    offensive_rebounds = Column(Integer, nullable=True)
    defensive_rebounds = Column(Integer, nullable=True)
    assists = Column(Integer, nullable=True)
    steals = Column(Integer, nullable=True)
    blocks = Column(Integer, nullable=True)
    turnovers = Column(Integer, nullable=True)
    fouls = Column(Integer, nullable=True)

    player = relationship("Player", back_populates="player_stats")
    game = relationship("Game", back_populates="player_stats")
    team = relationship("Team", back_populates="player_stats")

