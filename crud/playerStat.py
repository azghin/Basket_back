from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func
from typing import Literal
import models
from schemas import playerStat as schemas
from crud.players import get_team_id_by_player


# Valid stat field names for type safety
StatField = Literal[
    'points', 'minutes_played', 
    'field_goals_made', 'field_goals_attempted',
    'three_point_made', 'three_point_attempted',
    'free_throws_made', 'free_throws_attempted',
    'rebounds', 'offensive_rebounds', 'defensive_rebounds',
    'assists', 'steals', 'blocks', 'turnovers', 'fouls'
]


def get_player_stat(db: Session, player_id: int, game_id: int) -> models.PlayerStat | None:
    """Get player stats for a specific game."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.player),
        selectinload(models.PlayerStat.team),
        selectinload(models.PlayerStat.game)
    ).filter(
        models.PlayerStat.player_id == player_id,
        models.PlayerStat.game_id == game_id
    ).first()


def get_player_all_stats(db: Session, player_id: int, skip: int = 0, limit: int = 100) -> list[models.PlayerStat]:
    """Get all stats for a player across all games."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.team),
        selectinload(models.PlayerStat.game)
    ).filter(
        models.PlayerStat.player_id == player_id
    ).offset(skip).limit(limit).all()


def get_team_player_stats(db: Session, team_id: int, skip: int = 0, limit: int = 100) -> list[models.PlayerStat]:
    """Get all player stats for a team across all games."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.player),
        selectinload(models.PlayerStat.game)
    ).filter(
        models.PlayerStat.team_id == team_id
    ).offset(skip).limit(limit).all()


def get_game_player_stats(db: Session, game_id: int) -> list[models.PlayerStat]:
    """Get all player stats for a specific game."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.player),
        selectinload(models.PlayerStat.team)
    ).filter(
        models.PlayerStat.game_id == game_id
    ).all()


def get_team_game_stats(db: Session, team_id: int, game_id: int) -> list[models.PlayerStat]:
    """Get all player stats for a team in a specific game."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.player)
    ).filter(
        models.PlayerStat.team_id == team_id,
        models.PlayerStat.game_id == game_id
    ).all()


def create_player_stat(db: Session, player_id: int, game_id: int, team_id: int | None = None) -> models.PlayerStat:
    """Create a new player stat record for a specific game.
    
    If team_id is not provided, it will be fetched from the player's current team.
    """
    if team_id is None:
        team_id = get_team_id_by_player(db, player_id)
    if team_id is None:
        raise ValueError(f"Cannot determine team_id for player {player_id}")
    
    db_player_stat = models.PlayerStat(
        player_id=player_id,
        team_id=team_id,
        game_id=game_id
    )
    db.add(db_player_stat)
    # Use flush instead of commit - let caller manage transaction
    db.flush()
    return db_player_stat


def get_or_create_player_stat(db: Session, player_id: int, game_id: int, team_id: int | None = None) -> models.PlayerStat:
    """Get existing player stat or create a new one if it doesn't exist.
    
    This is the preferred method for event handlers to ensure a stat record exists.
    """
    db_player_stat = get_player_stat(db, player_id, game_id)
    if db_player_stat:
        return db_player_stat
    return create_player_stat(db, player_id, game_id, team_id)


def update_player_stat(db: Session, player_id: int, game_id: int, stat_update: schemas.PlayerStatUpdate) -> models.PlayerStat | None:
    """Update player stats with partial data.
    
    Only updates fields that are explicitly set in stat_update.
    """
    db_player_stat = get_player_stat(db, player_id, game_id)
    if not db_player_stat:
        return None
    
    for k, v in stat_update.model_dump(exclude_unset=True).items():
        setattr(db_player_stat, k, v)
    
    db.add(db_player_stat)
    db.commit()
    db.refresh(db_player_stat)
    return db_player_stat


def increment_stat(db: Session, player_id: int, game_id: int, stat_name: StatField, value: int = 1, team_id: int | None = None) -> models.PlayerStat:
    """Increment a specific stat by a value (default 1).
    
    This is the primary method for event handlers to update stats.
    Creates the stat record if it doesn't exist.
    
    Args:
        db: Database session
        player_id: Player ID
        game_id: Game ID
        stat_name: Name of the stat field to increment
        value: Amount to increment by (can be negative to decrement)
        team_id: Optional team ID (will be fetched from player if not provided)
    
    Returns:
        Updated PlayerStat record
    """
    db_player_stat = get_or_create_player_stat(db, player_id, game_id, team_id)
    
    current_value = getattr(db_player_stat, stat_name, 0) or 0
    new_value = max(0, current_value + value)  # Ensure non-negative
    setattr(db_player_stat, stat_name, new_value)
    
    # Handle special cases for derived stats
    if stat_name == 'offensive_rebounds' or stat_name == 'defensive_rebounds':
        # Update total rebounds
        off_reb = db_player_stat.offensive_rebounds or 0
        def_reb = db_player_stat.defensive_rebounds or 0
        db_player_stat.rebounds = off_reb + def_reb
    
    db.add(db_player_stat)
    # Use flush instead of commit - let caller manage transaction
    db.flush()
    return db_player_stat


def decrement_stat(db: Session, player_id: int, game_id: int, stat_name: StatField, value: int = 1) -> models.PlayerStat | None:
    """Decrement a specific stat by a value (default 1).
    
    Used when reversing an event (e.g., deleting a scoring event).
    Returns None if the stat record doesn't exist.
    """
    db_player_stat = get_player_stat(db, player_id, game_id)
    if not db_player_stat:
        return None
    
    current_value = getattr(db_player_stat, stat_name, 0) or 0
    new_value = max(0, current_value - value)  # Ensure non-negative
    setattr(db_player_stat, stat_name, new_value)
    
    # Handle special cases for derived stats
    if stat_name == 'offensive_rebounds' or stat_name == 'defensive_rebounds':
        off_reb = db_player_stat.offensive_rebounds or 0
        def_reb = db_player_stat.defensive_rebounds or 0
        db_player_stat.rebounds = off_reb + def_reb
    
    db.add(db_player_stat)
    # Use flush instead of commit - let caller manage transaction
    db.flush()
    return db_player_stat


def delete_player_stat(db: Session, player_id: int, game_id: int) -> models.PlayerStat | None:
    """Delete a player stat record for a specific game."""
    db_player_stat = get_player_stat(db, player_id, game_id)
    if not db_player_stat:
        return None
    db.delete(db_player_stat)
    db.commit()
    return db_player_stat


def reset_player_stat(db: Session, player_id: int, game_id: int) -> models.PlayerStat | None:
    """Reset all stats to 0 for a player in a specific game."""
    db_player_stat = get_player_stat(db, player_id, game_id)
    if not db_player_stat:
        return None
    
    db_player_stat.points = 0
    db_player_stat.minutes_played = 0.0
    db_player_stat.field_goals_made = 0
    db_player_stat.field_goals_attempted = 0
    db_player_stat.three_point_made = 0
    db_player_stat.three_point_attempted = 0
    db_player_stat.free_throws_made = 0
    db_player_stat.free_throws_attempted = 0
    db_player_stat.rebounds = 0
    db_player_stat.offensive_rebounds = 0
    db_player_stat.defensive_rebounds = 0
    db_player_stat.assists = 0
    db_player_stat.steals = 0
    db_player_stat.blocks = 0
    db_player_stat.turnovers = 0
    db_player_stat.fouls = 0
    
    db.add(db_player_stat)
    db.commit()
    db.refresh(db_player_stat)
    return db_player_stat


def get_player_career_stats(db: Session, player_id: int) -> dict:
    """Get aggregated career stats for a player across all games.
    
    Returns a dictionary with totals and averages.
    """
    stats = db.query(
        func.count(models.PlayerStat.game_id).label('games_played'),
        func.sum(models.PlayerStat.points).label('total_points'),
        func.sum(models.PlayerStat.rebounds).label('total_rebounds'),
        func.sum(models.PlayerStat.assists).label('total_assists'),
        func.sum(models.PlayerStat.steals).label('total_steals'),
        func.sum(models.PlayerStat.blocks).label('total_blocks'),
        func.sum(models.PlayerStat.turnovers).label('total_turnovers'),
        func.sum(models.PlayerStat.fouls).label('total_fouls'),
        func.sum(models.PlayerStat.field_goals_made).label('total_fg_made'),
        func.sum(models.PlayerStat.field_goals_attempted).label('total_fg_attempted'),
        func.sum(models.PlayerStat.three_point_made).label('total_3pt_made'),
        func.sum(models.PlayerStat.three_point_attempted).label('total_3pt_attempted'),
        func.sum(models.PlayerStat.free_throws_made).label('total_ft_made'),
        func.sum(models.PlayerStat.free_throws_attempted).label('total_ft_attempted'),
        func.sum(models.PlayerStat.minutes_played).label('total_minutes'),
    ).filter(
        models.PlayerStat.player_id == player_id
    ).first()
    
    if not stats or not stats.games_played:
        return {
            'games_played': 0,
            'totals': {},
            'averages': {}
        }
    
    games = stats.games_played or 1
    
    return {
        'games_played': games,
        'totals': {
            'points': stats.total_points or 0,
            'rebounds': stats.total_rebounds or 0,
            'assists': stats.total_assists or 0,
            'steals': stats.total_steals or 0,
            'blocks': stats.total_blocks or 0,
            'turnovers': stats.total_turnovers or 0,
            'fouls': stats.total_fouls or 0,
            'field_goals_made': stats.total_fg_made or 0,
            'field_goals_attempted': stats.total_fg_attempted or 0,
            'three_point_made': stats.total_3pt_made or 0,
            'three_point_attempted': stats.total_3pt_attempted or 0,
            'free_throws_made': stats.total_ft_made or 0,
            'free_throws_attempted': stats.total_ft_attempted or 0,
            'minutes_played': stats.total_minutes or 0,
        },
        'averages': {
            'points': round((stats.total_points or 0) / games, 1),
            'rebounds': round((stats.total_rebounds or 0) / games, 1),
            'assists': round((stats.total_assists or 0) / games, 1),
            'steals': round((stats.total_steals or 0) / games, 1),
            'blocks': round((stats.total_blocks or 0) / games, 1),
            'turnovers': round((stats.total_turnovers or 0) / games, 1),
            'minutes_played': round((stats.total_minutes or 0) / games, 1),
        },
        'percentages': {
            'field_goal_pct': round((stats.total_fg_made or 0) / (stats.total_fg_attempted or 1) * 100, 1),
            'three_point_pct': round((stats.total_3pt_made or 0) / (stats.total_3pt_attempted or 1) * 100, 1),
            'free_throw_pct': round((stats.total_ft_made or 0) / (stats.total_ft_attempted or 1) * 100, 1),
        }
    }


def get_game_leaders(db: Session, game_id: int, stat_name: StatField = 'points', limit: int = 5) -> list[models.PlayerStat]:
    """Get the top players for a specific stat in a game."""
    return db.query(models.PlayerStat).options(
        selectinload(models.PlayerStat.player),
        selectinload(models.PlayerStat.team)
    ).filter(
        models.PlayerStat.game_id == game_id
    ).order_by(
        getattr(models.PlayerStat, stat_name).desc()
    ).limit(limit).all()


def bulk_create_player_stats(db: Session, game_id: int, player_ids: list[int], team_id: int) -> list[models.PlayerStat]:
    """Create stat records for multiple players in a game (e.g., for a starting lineup)."""
    db_stats = []
    for player_id in player_ids:
        # Check if already exists
        existing = get_player_stat(db, player_id, game_id)
        if existing:
            db_stats.append(existing)
            continue
        
        db_stat = models.PlayerStat(
            player_id=player_id,
            team_id=team_id,
            game_id=game_id
        )
        db.add(db_stat)
        db_stats.append(db_stat)
    
    db.commit()
    for stat in db_stats:
        db.refresh(stat)
    return db_stats 

