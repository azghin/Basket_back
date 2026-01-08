from sqlalchemy import Column, Integer, String, CheckConstraint
from sqlalchemy.orm import relationship
from database import Base

class Venue(Base):
    __tablename__ = "venues"
    
    # Add table-level constraints
    __table_args__ = (
        CheckConstraint('capacity > 0', name='positive_capacity'),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    city = Column(String(100), nullable=True)
    address = Column(String(500), nullable=True)
    capacity = Column(Integer, nullable=True)

    games = relationship("Game", back_populates="venue")
