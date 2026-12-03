"""several sections of a document, as what a summary, a quiz, a deck or a comprehension check is of

Revision ID: 0026
Revises: 0024
Create Date: 2026-12-03 12:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# 0026, not 0025: the Pro edition has a 0025 of its own, after 0024, which it merges with this
revision: str = "0026"
down_revision: str | None = "0024"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = ("summaries", "quizzes", "flashcard_decks", "comprehension_checks")


def upgrade() -> None:
    for table in TABLES:
        with op.batch_alter_table(table) as batch:
            batch.add_column(sa.Column("sections", sa.String(), nullable=True))


def downgrade() -> None:
    for table in TABLES:
        with op.batch_alter_table(table) as batch:
            batch.drop_column("sections")
