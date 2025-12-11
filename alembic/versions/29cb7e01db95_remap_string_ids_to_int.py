"""remap string ids to int

Revision ID: 29cb7e01db95
Revises: 
Create Date: 2025-11-28 17:13:09.310818

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '29cb7e01db95'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
BEGIN;

-- 1) Add new integer id columns and sequences for parent tables
ALTER TABLE teams ADD COLUMN IF NOT EXISTS new_id integer;
CREATE SEQUENCE IF NOT EXISTS teams_new_id_seq;
UPDATE teams SET new_id = nextval('teams_new_id_seq') WHERE new_id IS NULL;

ALTER TABLE venues ADD COLUMN IF NOT EXISTS new_id integer;
CREATE SEQUENCE IF NOT EXISTS venues_new_id_seq;
UPDATE venues SET new_id = nextval('venues_new_id_seq') WHERE new_id IS NULL;

ALTER TABLE games ADD COLUMN IF NOT EXISTS new_id integer;
CREATE SEQUENCE IF NOT EXISTS games_new_id_seq;
UPDATE games SET new_id = nextval('games_new_id_seq') WHERE new_id IS NULL;

ALTER TABLE players ADD COLUMN IF NOT EXISTS new_id integer;
CREATE SEQUENCE IF NOT EXISTS players_new_id_seq;
UPDATE players SET new_id = nextval('players_new_id_seq') WHERE new_id IS NULL;

-- 2) Add new FK columns to children
ALTER TABLE players ADD COLUMN IF NOT EXISTS new_team_id integer;
UPDATE players SET new_team_id = t.new_id FROM teams t WHERE players.team_id = t.id;

ALTER TABLE games ADD COLUMN IF NOT EXISTS new_home_team_id integer;
ALTER TABLE games ADD COLUMN IF NOT EXISTS new_away_team_id integer;
UPDATE games SET new_home_team_id = t.new_id FROM teams t WHERE games.home_team_id = t.id;
UPDATE games SET new_away_team_id = t.new_id FROM teams t WHERE games.away_team_id = t.id;

ALTER TABLE games ADD COLUMN IF NOT EXISTS new_venue_id integer;
UPDATE games SET new_venue_id = v.new_id FROM venues v WHERE games.venue_id = v.id;

-- 3) Drop (likely) foreign key constraints referencing the old string ids
-- Note: constraint names may differ; IF EXISTS prevents fatal error if name not present.
ALTER TABLE players DROP CONSTRAINT IF EXISTS players_team_id_fkey;
ALTER TABLE games DROP CONSTRAINT IF EXISTS games_home_team_id_fkey;
ALTER TABLE games DROP CONSTRAINT IF EXISTS games_away_team_id_fkey;
ALTER TABLE games DROP CONSTRAINT IF EXISTS games_venue_id_fkey;

-- 4) Drop old primary key constraints (common default names)
ALTER TABLE teams DROP CONSTRAINT IF EXISTS teams_pkey;
ALTER TABLE venues DROP CONSTRAINT IF EXISTS venues_pkey;
ALTER TABLE games DROP CONSTRAINT IF EXISTS games_pkey;
ALTER TABLE players DROP CONSTRAINT IF EXISTS players_pkey;

-- 5) Preserve old string id columns by renaming them (safer than DROP)
-- rename child FK columns we no longer need (we kept new_* columns)
ALTER TABLE players RENAME COLUMN team_id TO old_team_id;
ALTER TABLE games RENAME COLUMN home_team_id TO old_home_team_id;
ALTER TABLE games RENAME COLUMN away_team_id TO old_away_team_id;
ALTER TABLE games RENAME COLUMN venue_id TO old_venue_id;

-- rename old PK columns to keep data for verification
ALTER TABLE teams RENAME COLUMN id TO old_id;
ALTER TABLE venues RENAME COLUMN id TO old_id;
ALTER TABLE games RENAME COLUMN id TO old_id;
ALTER TABLE players RENAME COLUMN id TO old_id;

-- 6) Rename new columns into place
ALTER TABLE teams RENAME COLUMN new_id TO id;
ALTER TABLE venues RENAME COLUMN new_id TO id;
ALTER TABLE games RENAME COLUMN new_id TO id;
ALTER TABLE players RENAME COLUMN new_id TO id;

ALTER TABLE players RENAME COLUMN new_team_id TO team_id;
ALTER TABLE games RENAME COLUMN new_home_team_id TO home_team_id;
ALTER TABLE games RENAME COLUMN new_away_team_id TO away_team_id;
ALTER TABLE games RENAME COLUMN new_venue_id TO venue_id;

-- 7) Enforce NOT NULL where appropriate (adjust if any column must remain nullable)
ALTER TABLE teams ALTER COLUMN id SET NOT NULL;
ALTER TABLE venues ALTER COLUMN id SET NOT NULL;
ALTER TABLE games ALTER COLUMN id SET NOT NULL;
ALTER TABLE players ALTER COLUMN id SET NOT NULL;
ALTER TABLE players ALTER COLUMN team_id SET NOT NULL;
ALTER TABLE games ALTER COLUMN home_team_id SET NOT NULL;
ALTER TABLE games ALTER COLUMN away_team_id SET NOT NULL;

-- 8) Attach sequences to new PKs and set defaults
ALTER SEQUENCE teams_new_id_seq OWNED BY teams.id;
ALTER TABLE teams ALTER COLUMN id SET DEFAULT nextval('teams_new_id_seq');
SELECT setval('teams_new_id_seq', COALESCE((SELECT MAX(id) FROM teams), 1), true);

ALTER SEQUENCE venues_new_id_seq OWNED BY venues.id;
ALTER TABLE venues ALTER COLUMN id SET DEFAULT nextval('venues_new_id_seq');
SELECT setval('venues_new_id_seq', COALESCE((SELECT MAX(id) FROM venues), 1), true);

ALTER SEQUENCE games_new_id_seq OWNED BY games.id;
ALTER TABLE games ALTER COLUMN id SET DEFAULT nextval('games_new_id_seq');
SELECT setval('games_new_id_seq', COALESCE((SELECT MAX(id) FROM games), 1), true);

ALTER SEQUENCE players_new_id_seq OWNED BY players.id;
ALTER TABLE players ALTER COLUMN id SET DEFAULT nextval('players_new_id_seq');
SELECT setval('players_new_id_seq', COALESCE((SELECT MAX(id) FROM players), 1), true);

-- 9) Recreate primary keys
ALTER TABLE teams ADD CONSTRAINT teams_pkey PRIMARY KEY (id);
ALTER TABLE venues ADD CONSTRAINT venues_pkey PRIMARY KEY (id);
ALTER TABLE games ADD CONSTRAINT games_pkey PRIMARY KEY (id);
ALTER TABLE players ADD CONSTRAINT players_pkey PRIMARY KEY (id);

-- 10) Recreate foreign key constraints to point to the new integer PKs
ALTER TABLE players ADD CONSTRAINT players_team_id_fkey FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE;
ALTER TABLE games ADD CONSTRAINT games_home_team_id_fkey FOREIGN KEY (home_team_id) REFERENCES teams(id) ON DELETE CASCADE;
ALTER TABLE games ADD CONSTRAINT games_away_team_id_fkey FOREIGN KEY (away_team_id) REFERENCES teams(id) ON DELETE CASCADE;
ALTER TABLE games ADD CONSTRAINT games_venue_id_fkey FOREIGN KEY (venue_id) REFERENCES venues(id) ON DELETE SET NULL;

COMMIT;
""")


def downgrade() -> None:
    """Downgrade schema."""
    pass
