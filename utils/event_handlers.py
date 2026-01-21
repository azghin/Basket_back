from typing import Dict, Any, Protocol
from sqlalchemy.orm import Session
import models
from schemas import events as schemas
from crud.games import update_game_score
from crud.playerStat import increment_stat


class EventHandler(Protocol):
    """Protocol for event handlers."""
    def handle(self, db: Session, event: models.Event) -> None:
        """Handle the event and perform side effects."""
        ...


class ScoreEventHandler:
    """Handle scoring events - update game score and player stats."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.additional_info is None:
            return
            
        points = event.additional_info.get("points", 0)
        if points <= 0:
            return
        
        # Update game score
        update_game_score(
            db, 
            event.game_id,  # type: ignore
            event.team_id,  # type: ignore
            points, 
            event.quarter  # type: ignore
        )
        
        # Update player stats if player_id exists
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="points",
                value=points,
                team_id=event.team_id  # type: ignore
            )
            # Track field goals - increment attempted BEFORE made to satisfy constraint
            if points == 2:
                increment_stat(db, event.player_id, event.game_id, "field_goals_attempted", 1, event.team_id)  # type: ignore
                increment_stat(db, event.player_id, event.game_id, "field_goals_made", 1, event.team_id)  # type: ignore
            elif points == 3:
                increment_stat(db, event.player_id, event.game_id, "field_goals_attempted", 1, event.team_id)  # type: ignore
                increment_stat(db, event.player_id, event.game_id, "field_goals_made", 1, event.team_id)  # type: ignore
                increment_stat(db, event.player_id, event.game_id, "three_point_attempted", 1, event.team_id)  # type: ignore
                increment_stat(db, event.player_id, event.game_id, "three_point_made", 1, event.team_id)  # type: ignore
            elif points == 1:
                increment_stat(db, event.player_id, event.game_id, "free_throws_attempted", 1, event.team_id)  # type: ignore
                increment_stat(db, event.player_id, event.game_id, "free_throws_made", 1, event.team_id)  # type: ignore


class MissedShotHandler:
    """Handle missed shot events - update shot attempts."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is None:
            return
        
        event_type = str(event.event_type.value) if hasattr(event.event_type, 'value') else str(event.event_type)
        
        if event_type == "FIELD_GOAL_2PT_MISS":
            increment_stat(db, event.player_id, event.game_id, "field_goals_attempted", 1, event.team_id)  # type: ignore
        elif event_type == "FIELD_GOAL_3PT_MISS":
            increment_stat(db, event.player_id, event.game_id, "field_goals_attempted", 1, event.team_id)  # type: ignore
            increment_stat(db, event.player_id, event.game_id, "three_point_attempted", 1, event.team_id)  # type: ignore
        elif event_type == "FREE_THROW_MISS":
            increment_stat(db, event.player_id, event.game_id, "free_throws_attempted", 1, event.team_id)  # type: ignore


class AssistEventHandler:
    """Handle assist events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="assists",
                value=1,
                team_id=event.team_id  # type: ignore
            )


class ReboundEventHandler:
    """Handle rebound events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is None:
            return
        
        event_type = str(event.event_type.value) if hasattr(event.event_type, 'value') else str(event.event_type)
        
        if event_type == "OFFENSIVE_REBOUND":
            increment_stat(db, event.player_id, event.game_id, "offensive_rebounds", 1, event.team_id)  # type: ignore
        elif event_type == "DEFENSIVE_REBOUND":
            increment_stat(db, event.player_id, event.game_id, "defensive_rebounds", 1, event.team_id)  # type: ignore


class StealEventHandler:
    """Handle steal events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="steals",
                value=1,
                team_id=event.team_id  # type: ignore
            )


class BlockEventHandler:
    """Handle block events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="blocks",
                value=1,
                team_id=event.team_id  # type: ignore
            )


class TurnoverEventHandler:
    """Handle turnover events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="turnovers",
                value=1,
                team_id=event.team_id  # type: ignore
            )


class FoulEventHandler:
    """Handle foul events."""
    
    def handle(self, db: Session, event: models.Event) -> None:
        if event.player_id is not None:
            increment_stat(
                db,
                player_id=event.player_id,  # type: ignore
                game_id=event.game_id,  # type: ignore
                stat_name="fouls",
                value=1,
                team_id=event.team_id  # type: ignore
            )


# Event handler registry - maps event type values to handlers
EVENT_HANDLERS: Dict[str, EventHandler] = {
    # Scoring events
    "FIELD_GOAL_2PT": ScoreEventHandler(),
    "FIELD_GOAL_3PT": ScoreEventHandler(),
    "FREE_THROW": ScoreEventHandler(),
    
    # Missed shots
    "FIELD_GOAL_2PT_MISS": MissedShotHandler(),
    "FIELD_GOAL_3PT_MISS": MissedShotHandler(),
    "FREE_THROW_MISS": MissedShotHandler(),
    
    # Other events
    "ASSIST": AssistEventHandler(),
    "OFFENSIVE_REBOUND": ReboundEventHandler(),
    "DEFENSIVE_REBOUND": ReboundEventHandler(),
    "STEAL": StealEventHandler(),
    "BLOCK": BlockEventHandler(),
    "TURNOVER": TurnoverEventHandler(),
    "FOUL": FoulEventHandler(),
    "TECHNICAL_FOUL": FoulEventHandler(),
    "FLAGRANT_FOUL": FoulEventHandler(),
}


def handle_event(db: Session, event: models.Event) -> None:
    """
    Process an event by calling the appropriate handler.
    """
    # Get the event type value (handle both enum and string)
    event_type = event.event_type.value if hasattr(event.event_type, 'value') else str(event.event_type)
    
    handler = EVENT_HANDLERS.get(event_type)
    if handler:
        try:
            handler.handle(db, event)
        except Exception as e:
            # Log the error but don't fail the event creation
            print(f"Error handling event {event.id} of type {event_type}: {e}")
            raise  # Re-raise to allow transaction rollback
    else:
        # Not all events need handlers (e.g., TIMEOUT, SUBSTITUTION, QUARTER_START, etc.)
        pass