"""Widen the prescription allergy and current-medicine status columns

Revision ID: 0013
Revises: 0012
Create Date: 2026-12-26

'none_reported' is 13 characters but both columns were VARCHAR(12). SQLite ignores the length; PostgreSQL
rejects the row, so a doctor could not save "None reported" on a real deployment.
"""
import sqlalchemy as sa
from alembic import op

revision = '0013'
down_revision = '0012'
branch_labels = None
depends_on = None

_COLUMNS = ('allergies_status', 'current_meds_status')


def _resize(old, new):
    with op.batch_alter_table('prescriptions') as batch:
        for name in _COLUMNS:
            batch.alter_column(name, existing_type=sa.String(length=old), type_=sa.String(length=new),
                               existing_nullable=True)


def upgrade():
    _resize(12, 20)


def downgrade():
    """Fails on PostgreSQL if any row already holds 'none_reported', which is intended: no silent truncation."""
    _resize(20, 12)
