from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum, Float, JSON, CheckConstraint
from sqlalchemy.orm import relationship
from database import Base

class PlayerStat(Base):
    __tablename__ = "player_stats"
    
    # Add comprehensive constraints for basketball stat validation
    __table_args__ = (
        # Non-negative constraints
        CheckConstraint('points >= 0', name='points_non_negative'),
        CheckConstraint('minutes_played >= 0', name='minutes_non_negative'),
        CheckConstraint('field_goals_made >= 0', name='fg_made_non_negative'),
        CheckConstraint('field_goals_attempted >= 0', name='fg_attempted_non_negative'),
        CheckConstraint('three_point_made >= 0', name='three_made_non_negative'),
        CheckConstraint('three_point_attempted >= 0', name='three_attempted_non_negative'),
        CheckConstraint('free_throws_made >= 0', name='ft_made_non_negative'),
        CheckConstraint('free_throws_attempted >= 0', name='ft_attempted_non_negative'),
        CheckConstraint('rebounds >= 0', name='rebounds_non_negative'),
        CheckConstraint('offensive_rebounds >= 0', name='off_rebounds_non_negative'),
        CheckConstraint('defensive_rebounds >= 0', name='def_rebounds_non_negative'),
        CheckConstraint('assists >= 0', name='assists_non_negative'),
        CheckConstraint('steals >= 0', name='steals_non_negative'),
        CheckConstraint('blocks >= 0', name='blocks_non_negative'),
        CheckConstraint('turnovers >= 0', name='turnovers_non_negative'),
        CheckConstraint('fouls >= 0', name='fouls_non_negative'),
        
        # Logical basketball constraints
        CheckConstraint('field_goals_made <= field_goals_attempted', name='fg_made_lte_attempted'),
        CheckConstraint('three_point_made <= three_point_attempted', name='three_made_lte_attempted'),
        CheckConstraint('free_throws_made <= free_throws_attempted', name='ft_made_lte_attempted'),
        CheckConstraint('three_point_made <= field_goals_made', name='three_is_subset_of_fg'),
        CheckConstraint('three_point_attempted <= field_goals_attempted', name='three_attempted_is_subset_of_fg'),
        CheckConstraint('offensive_rebounds + defensive_rebounds <= rebounds + 5', name='total_rebounds_logic'),  # Allow some tolerance
        CheckConstraint('minutes_played <= 60', name='reasonable_minutes_limit'),  # Game can't exceed ~60 mins with OT
    )

    # CRITICAL: Add game_id to tie stats to specific games
    player_id = Column(Integer, ForeignKey("players.id"), primary_key=True, nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), primary_key=True, nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), primary_key=True, nullable=False)
    points = Column(Integer, nullable=True, default=0)
    minutes_played = Column(Float, nullable=True, default=0.0)
    field_goals_made = Column(Integer, nullable=True, default=0)
    field_goals_attempted = Column(Integer, nullable=True, default=0)
    three_point_made = Column(Integer, nullable=True, default=0)
    three_point_attempted = Column(Integer, nullable=True, default=0)
    free_throws_made = Column(Integer, nullable=True, default=0)
    free_throws_attempted = Column(Integer, nullable=True, default=0)
    rebounds = Column(Integer, nullable=True, default=0)
    offensive_rebounds = Column(Integer, nullable=True, default=0)
    defensive_rebounds = Column(Integer, nullable=True, default=0)
    assists = Column(Integer, nullable=True, default=0)
    steals = Column(Integer, nullable=True, default=0)
    blocks = Column(Integer, nullable=True, default=0)
    turnovers = Column(Integer, nullable=True, default=0)
    fouls = Column(Integer, nullable=True, default=0)

    # Relationships
    player = relationship("Player", back_populates="player_stats")
    team = relationship("Team", back_populates="player_stats")
    game = relationship("Game")  # Add game relationship

