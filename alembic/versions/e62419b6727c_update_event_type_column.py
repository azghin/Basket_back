"""update event type column

Revision ID: e62419b6727c
Revises: dca21ddca7c6
Create Date: 2025-12-22 09:47:34.439617

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e62419b6727c'
down_revision: Union[str, Sequence[str], None] = 'dca21ddca7c6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE events
        ALTER COLUMN event_type TYPE VARCHAR,
        ALTER COLUMN event_type SET DEFAULT 'Score';
    """)


def downgrade() -> None:
    """Downgrade schema."""
    pass
