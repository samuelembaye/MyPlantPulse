"""Transform to plant app schema

Revision ID: dce4acc7ff9d
Revises: 42814cc770f8
Create Date: 2025-07-13 19:46:38.090434

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dce4acc7ff9d'
down_revision: Union[str, None] = '42814cc770f8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create plants table
    op.create_table('plants',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('species', sa.String(length=255), nullable=True),
        sa.Column('care_level', sa.String(length=50), nullable=True),
        sa.Column('light_requirements', sa.String(length=100), nullable=True),
        sa.Column('water_frequency', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('last_watered', sa.DateTime(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_plants_name'), 'plants', ['name'], unique=False)
    
    # Drop old fitness-related tables if they exist
    # Note: These tables may not exist in the current schema, but we include them for completeness
    
    # Drop association tables first (to avoid FK constraints)
    op.execute("DROP TABLE IF EXISTS plant_user_association CASCADE")
    op.execute("DROP TABLE IF EXISTS saved_exercises_association CASCADE")
    op.execute("DROP TABLE IF EXISTS workout_exercise_association CASCADE")
    op.execute("DROP TABLE IF EXISTS profile_liked_exercise_types CASCADE")
    op.execute("DROP TABLE IF EXISTS profile_disliked_exercise_types CASCADE")
    
    # Drop main tables
    op.execute("DROP TABLE IF EXISTS exercise_performance CASCADE")
    op.execute("DROP TABLE IF EXISTS workouts CASCADE")
    op.execute("DROP TABLE IF EXISTS exercises CASCADE")
    op.execute("DROP TABLE IF EXISTS exercise_types CASCADE")
    op.execute("DROP TABLE IF EXISTS user_profiles CASCADE")
    op.execute("DROP TABLE IF EXISTS genders CASCADE")
    op.execute("DROP TABLE IF EXISTS sources CASCADE")


def downgrade() -> None:
    # Drop plants table
    op.drop_index(op.f('ix_plants_name'), table_name='plants')
    op.drop_table('plants')
    
    # Note: Downgrade would need to recreate the fitness app tables
    # This is a simplified downgrade - in production you'd want to recreate all tables
    pass
