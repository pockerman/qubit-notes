"""the materials each student has marked as finished

Revision ID: 0024
Revises: 0023
Create Date: 2026-12-01 14:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0024"
down_revision: str | None = "0023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "finished_materials",
        sa.Column("student", sa.String(), nullable=False),
        sa.Column("course_id", sa.String(), nullable=False),
        sa.Column("document_id", sa.String(), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("student", "document_id", name=op.f("pk_finished_materials")),
    )
    op.create_index(op.f("ix_finished_materials_course_id"), "finished_materials", ["course_id"])
    op.create_index(op.f("ix_finished_materials_document_id"), "finished_materials", ["document_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_finished_materials_document_id"), table_name="finished_materials")
    op.drop_index(op.f("ix_finished_materials_course_id"), table_name="finished_materials")
    op.drop_table("finished_materials")
