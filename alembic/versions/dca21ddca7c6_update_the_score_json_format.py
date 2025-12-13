"""update the score json format

Revision ID: dca21ddca7c6
Revises: 29cb7e01db95
Create Date: 2025-12-11 10:54:01.587013

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dca21ddca7c6'
down_revision: Union[str, Sequence[str], None] = '29cb7e01db95'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
    BEGIN;
    ALTER TABLE games
      ALTER COLUMN quarter_scores
      TYPE JSONB
      USING quarter_scores::JSONB;

    UPDATE games
    SET quarter_scores = jsonb_build_object(
        'quarter_1', jsonb_build_object('team_home', 0, 'team_away', 0),
        'quarter_2', jsonb_build_object('team_home', 0, 'team_away', 0),
        'quarter_3', jsonb_build_object('team_home', 0, 'team_away', 0),
        'quarter_4', jsonb_build_object('team_home', 0, 'team_away', 0)
    )

    COMMIT;
    """)


def downgrade() -> None:
    """Downgrade schema."""
    pass
