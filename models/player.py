from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON
from sqlalchemy.orm import relationship
from database import Base

class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    number = Column(Integer, nullable=True)
    position = Column(String, nullable=True)
    birth_date = Column(DateTime, nullable=True)
    start_year = Column(Integer, nullable=True)
    weight = Column(Float , nullable=True)
    height = Column(Float , nullable=True)
    picture_url = Column(String, nullable=True)
    
    team = relationship("Team", back_populates="players")
    player_stats = relationship("PlayerStat", back_populates="player")
