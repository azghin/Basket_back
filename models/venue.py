from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    city = Column(String,nullable=True)
    address = Column(String,nullable=True)
    capacity = Column(Integer,nullable=True)

    games = relationship("Game",back_populates="venue")
