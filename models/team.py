from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON
from sqlalchemy.orm import relationship
from database import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    shortcut = Column(String, unique=True, index=True, nullable=True)
    nickname = Column(String, nullable=True)
    coach = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    city = Column(String, nullable=True)

    players = relationship("Player", back_populates="team")
    player_stats = relationship("PlayerStat", back_populates="team")
    
    home_games = relationship("Game", foreign_keys="Game.home_team_id", back_populates="home_team")
    away_games = relationship("Game", foreign_keys="Game.away_team_id", back_populates="away_team")