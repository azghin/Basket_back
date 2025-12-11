from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Enum ,Float,JSON
from sqlalchemy.orm import relationship
from database import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    shortcut = Column(String, unique=True, index=True, nullable=True)
    coach = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    city = Column(String, nullable=True)

    players = relationship("Player", back_populates="team")