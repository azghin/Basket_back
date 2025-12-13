import enum
from os import name
from sqlalchemy import Column,Integer,String,ForeignKey,DateTime,Enum,Float,JSON,Time, null
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import relationship
from database import Base

class Event(Base):
    __tablename__ = 'events'

    id = Column(Integer,primary_key=True,index=True)
    game_id = Column(Integer,ForeignKey("games.id"),nullable=False)
    team_id = Column(Integer,ForeignKey("teams.id"),nullable=False)
    player_id = Column(Integer,ForeignKey('players.id'),nullable=True)
    event_type = Column(Enum("Score","Assist",name="event_type"),nullable=False)
    quarter = Column(Integer,nullable=False)
    game_clock = Column(Time,nullable=False)
    additional_info = Column(MutableDict.as_mutable(JSON),nullable=False)

    game = relationship("Game",foreign_keys=[game_id])
    team =relationship('Team',foreign_keys=[team_id])
    player = relationship('Player',foreign_keys=[player_id])
