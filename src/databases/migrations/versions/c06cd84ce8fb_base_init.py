from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import text

revision: str = 'c06cd84ce8fb'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('questions',
                    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
                    sa.Column('text', sa.String(length=100), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False,
                              comment='Дата регистрации в UTC'),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_table('users',
                    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
                    sa.Column('name', sa.String(length=100), nullable=False),
                    sa.Column('uuid', sa.Uuid(), nullable=False, server_default=sa.text("gen_random_uuid()")),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False,
                              comment='Дата регистрации в UTC'),
                    sa.PrimaryKeyConstraint('id'),
                    sa.UniqueConstraint('uuid')
                    )
    op.create_table('answers',
                    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
                    sa.Column('question_id', sa.Integer(), nullable=False),
                    sa.Column('user_id', sa.Integer(), nullable=False),
                    sa.Column('text', sa.String(length=500), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False,
                              comment='Дата регистрации в UTC'),
                    sa.ForeignKeyConstraint(['question_id'], ['questions.id'], ondelete='CASCADE'),
                    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
                    sa.PrimaryKeyConstraint('id')
                    )
    connection = op.get_bind()
    test_users = [
        {"name": "TestUser_1"},
        {"name": "TestUser_2"},
        {"name": "TestUser_3"},
        {"name": "TestUser_4"},
        {"name": "TestUser_5"},
        {"name": "TestUser_6"},
        {"name": "TestUser_7"},
        {"name": "TestUser_8"},
        {"name": "TestUser_9"},
        {"name": "TestUser_10"},
    ]
    connection.execute(
        statement=text(
            """
                INSERT INTO users (name) VALUES (:name)
            """
        ),
        parameters=test_users
    )


def downgrade() -> None:
    op.drop_table('answers')
    op.drop_table('users')
    op.drop_table('questions')
