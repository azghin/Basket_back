from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Team(Base):
    __tablename__ = "teams"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    shortcut = Column(String, unique=True, index=True, nullable=True)
    coach = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    city = Column(String, nullable=True)

    players = relationship("Player", back_populates="team")
    
class Player(Base):
    __tablename__ = "players"
    
    id = Column(String, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    number = Column(Integer, nullable=True)
    position = Column(Enum("Point Guard", "Shooting Guard", "Small Forward", "Power Forward", "Center", name='player_position'), nullable=True)
    birth_date = Column(DateTime, nullable=True)
    start_year = Column(Integer, nullable=True)
    weight = Column(Float , nullable=True)
    height = Column(Float , nullable=True)
    picture_url = Column(String, nullable=True)
    team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    
    team = relationship("Team", back_populates="players")
    
class Game(Base):
    __tablename__ = "games"
    
    id = Column(String, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum("Scheduled", "Ongoing", "Completed",name='game_status'), default="Scheduled")
    home_team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    home_team_score = Column(Integer, nullable=True)
    away_team_score = Column(Integer, nullable=True)
    quarter_scores = Column(JSON, nullable=True)  # JSON string to store quarter scores
    venue_id = Column(String, ForeignKey("venues.id"), nullable=True)
    
    
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    venue = relationship("Venue", back_populates="games")

class Venue(Base):
    __tablename__ = "venues"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=True)
    address = Column(String, nullable=True)
    capacity = Column(Integer, nullable=True)
    
    games = relationship("Game", back_populates="venue")
    

