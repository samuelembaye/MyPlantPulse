"""Add sensor functionality and device association

Revision ID: 20250120_120000
Revises: dce4acc7ff9d
Create Date: 2025-01-20 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '20250120_120000'
down_revision: Union[str, None] = 'dce4acc7ff9d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add device_id and last_sensor_reading columns to plants table
    op.add_column('plants', sa.Column('device_id', sa.String(length=255), nullable=True))
    op.add_column('plants', sa.Column('last_sensor_reading', sa.DateTime(), nullable=True))
    op.create_index(op.f('ix_plants_device_id'), 'plants', ['device_id'], unique=False)
    
    # Create sensor_readings table
    op.create_table('sensor_readings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('device_id', sa.String(length=255), nullable=False),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('humidity', sa.Float(), nullable=True),
        sa.Column('soil_moisture', sa.Float(), nullable=True),
        sa.Column('battery_level', sa.Integer(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('plant_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['plant_id'], ['plants.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_sensor_readings_device_id'), 'sensor_readings', ['device_id'], unique=False)
    op.create_index(op.f('ix_sensor_readings_timestamp'), 'sensor_readings', ['timestamp'], unique=False)


def downgrade() -> None:
    # Drop sensor_readings table
    op.drop_index(op.f('ix_sensor_readings_timestamp'), table_name='sensor_readings')
    op.drop_index(op.f('ix_sensor_readings_device_id'), table_name='sensor_readings')
    op.drop_table('sensor_readings')
    
    # Remove columns from plants table
    op.drop_index(op.f('ix_plants_device_id'), table_name='plants')
    op.drop_column('plants', 'last_sensor_reading')
    op.drop_column('plants', 'device_id')
