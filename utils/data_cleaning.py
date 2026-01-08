from typing import Dict, List, Any, Optional
import re
from datetime import datetime
from crud.teams import   get_id_by_shortcut
from sqlalchemy.orm import Session

def clean_player_data(raw_player: Dict[str, Any] , db: Session) -> Optional[Dict[str, Any]]:
    """
    Clean and transform a single player record from CSV/external source.
    Returns None if record should be skipped.
    """
    if not raw_player:
        return None
    
    # Skip if missing required fields
    if not raw_player.get('first_name') and not raw_player.get('last_name'):
        return None
    
    cleaned = {}
    
    # Name fields
    cleaned['first_name'] = clean_name_field(raw_player.get('first_name', ''))
    cleaned['last_name'] = clean_name_field(raw_player.get('last_name', ''))
    
    # Handle jersey number mapping
    cleaned['number'] = raw_player.get('number') or raw_player.get('jersey')
    if cleaned['number']:
        cleaned['number'] = safe_int_convert(cleaned['number'])
    
    # Position mapping
    cleaned['position'] = map_position(raw_player.get('position', ''))

    # Height conversion (e.g., "6-10" -> centimeters)
    cleaned['height'] = convert_height(raw_player.get('height'))
    
    # Weight conversion
    cleaned['weight'] = convert_weight(raw_player.get('weight'))
    
    # Date fields
    cleaned['birth_date'] = parse_date(raw_player.get('birthdate'))
    
    # Team mapping
    cleaned['team_id'] = get_team_id_by_shorcut(raw_player.get('team_abbreviation', ''), db)

    # Remove None/empty values
    return {k: v for k, v in cleaned.items() if v is not None and v != ''}

def clean_team_data(raw_team: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Clean and transform a single team record."""
    if not raw_team.get('name') and not raw_team.get('full_name'):
        return None
    
    cleaned = {}
    
    # Handle name field mapping
    cleaned['name'] = raw_team.get('name') or raw_team.get('full_name', '').strip()
    cleaned['shortcut'] = raw_team.get('shortcut') or raw_team.get('abbreviation', '').strip()
    cleaned['city'] = clean_name_field(raw_team.get('city', ''))
    cleaned['coach'] = clean_name_field(raw_team.get('coach', ''))
    
    return {k: v for k, v in cleaned.items() if v is not None and v != ''}

# Helper functions
def clean_name_field(name: str) -> str:
    """Clean name fields - trim, title case, remove extra spaces."""
    if not name:
        return ''
    return ' '.join(name.strip().title().split())

def safe_int_convert(value: Any) -> Optional[int]:
    """Safely convert value to int, return None if conversion fails."""
    if value is None or value == '':
        return None
    try:
        return int(float(str(value)))  # Handle "30.0" -> 30
    except (ValueError, TypeError):
        return None

def map_position(position: str) -> str:
    """Map position abbreviations to full names."""
    position_map = {
        'PG': 'Point Guard',
        'SG': 'Shooting Guard', 
        'SF': 'Small Forward',
        'PF': 'Power Forward',
        'C': 'Center',
        'G': 'Guard',
        'F': 'Forward'
    }
    return position_map.get(position.upper().strip(), position)

def convert_height(height_str: str | None) -> Optional[float]:
    """Convert height string like '6-10' to centimeters (208)."""
    if not height_str:
        return None

    # Pattern for feet-centimeters (6-10, 6'10", etc.)
    match = re.match(r"(\d+)['-](\d+)", str(height_str).strip())
    if match:
        feet, centimeters = int(match.group(1)), int(match.group(2))
        return (feet * 12 + centimeters) * 2.54
    return None


def convert_weight(weight_str: str | None) -> Optional[float]:
    """Convert weight string to float (pounds to kg)."""
    if not weight_str:
        return None
    try:
        pounds = float(weight_str)
        return pounds * 0.453592  # Convert pounds to kg
    except ValueError:
        return None
def parse_date(date_str: str | None) -> Optional[str]:
    """Parse various date formats to ISO format."""
    if not date_str:
        return None
    
    date_formats = [
        '%Y-%m-%d %H:%M:%S',  # 1968-06-24 00:00:00
        '%Y-%m-%d',           # 1968-06-24
        '%m/%d/%Y',           # 06/24/1968
        '%d-%m-%Y'            # 24-06-1968
    ]
    
    for fmt in date_formats:
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt.date().isoformat()
        except ValueError:
            continue
    
    return None


def get_team_id_by_shorcut(shortcut: str, db: Session) -> Optional[int]:
    team = get_id_by_shortcut(db, shortcut)
    if team:
        return team
    return None

def validate_cleaned_data(data: Dict[str, Any], required_fields: List[str]) -> bool:
    """Validate that cleaned data has required fields."""
    return all(data.get(field) for field in required_fields)