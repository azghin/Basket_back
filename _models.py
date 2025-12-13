from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON, Time
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    shortcut = Column(String, unique=True, index=True, nullable=True)
    coach = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    city = Column(String, nullable=True)
    # league_id = Column(Integer, ForeignKey("leagues.id"), nullable=False) # to be used in future

    players = relationship("Player", back_populates="team")
    # league = relationship("League", back_populates="teams") # to be used in future
class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    number = Column(Integer, nullable=True)
    position = Column(Enum("Point Guard", "Shooting Guard", "Small Forward", "Power Forward", "Center", name='player_position'), nullable=True)
    birth_date = Column(DateTime, nullable=True)
    start_year = Column(Integer, nullable=True)
    weight = Column(Float , nullable=True)
    height = Column(Float , nullable=True)
    picture_url = Column(String, nullable=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    team = relationship("Team", back_populates="players")
    
class Game(Base):
    __tablename__ = "games"
    # league_id = Column(Integer, ForeignKey("leagues.id"), nullable=False)
    id = Column(Integer, primary_key=True, index=True)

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

class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=True)
    address = Column(String, nullable=True)
    capacity = Column(Integer, nullable=True)
    
    games = relationship("Game", back_populates="venue")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=True)
    event_type = Column(Enum("Score",name='event_type'), nullable=False)
    quarter = Column(Integer, nullable=True)
    game_clock = Column(Time, nullable=True)
    additional_info = Column(MutableDict.as_mutable(JSON), nullable=True)

    game = relationship("Game",foreign_keys=[game_id])
    team = relationship('Team',foreign_keys=[team_id])


# class League(Base): #to be added in the future
#     __tablename__ = "leagues"
#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String, nullable=False)
#     country = Column(String, nullable=True)
#     teams = relationship("Team", back_populates="league")
#     games = relationship("Game", back_populates="league")

# class PlayByPlay(Base):
#     __tablename__ = "play_by_play"
#     id = Column(Integer, primary_key=True, index=True)
#     game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
#     team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
#     player_id = Column(Integer, ForeignKey("players.id"), nullable=True)


# class PlayerEvent(Base):
#     __tablename__ = "player_events"
#     id = Column(Integer, primary_key=True, index=True)
#     event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
#     player_id = Column(Integer, ForeignKey("players.id"), nullable=False)