"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # Create employer_profiles table
    op.create_table('employer_profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('company', sa.String(length=255), nullable=False),
        sa.Column('contact_name', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_employer_profiles_id'), 'employer_profiles', ['id'], unique=False)

    # Create vacancies table
    op.create_table('vacancies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('employer_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('work_format', sa.String(length=50), nullable=True),
        sa.Column('exp_min_years', sa.Integer(), nullable=True),
        sa.Column('education_levels', sa.JSON(), nullable=True),
        sa.Column('languages', sa.JSON(), nullable=True),
        sa.Column('salary_min', sa.Integer(), nullable=True),
        sa.Column('salary_max', sa.Integer(), nullable=True),
        sa.Column('currency', sa.String(length=10), nullable=True),
        sa.Column('must_skills', sa.JSON(), nullable=True),
        sa.Column('nice_skills', sa.JSON(), nullable=True),
        sa.Column('hard_filters', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['employer_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_vacancies_id'), 'vacancies', ['id'], unique=False)
    op.create_index('idx_vacancy_employer', 'vacancies', ['employer_id'], unique=False)
    op.create_index('idx_vacancy_created', 'vacancies', ['created_at'], unique=False)

    # Create candidates table
    op.create_table('candidates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('city', sa.String(length=255), nullable=True),
        sa.Column('work_permit', sa.JSON(), nullable=True),
        sa.Column('work_format', sa.String(length=50), nullable=True),
        sa.Column('experience_years', sa.Integer(), nullable=True),
        sa.Column('education_levels', sa.JSON(), nullable=True),
        sa.Column('languages', sa.JSON(), nullable=True),
        sa.Column('salary_desired', sa.Integer(), nullable=True),
        sa.Column('currency', sa.String(length=10), nullable=True),
        sa.Column('skills', sa.JSON(), nullable=True),
        sa.Column('notable_projects', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_candidates_id'), 'candidates', ['id'], unique=False)
    op.create_index('idx_candidate_created', 'candidates', ['created_at'], unique=False)

    # Create dialogs table
    op.create_table('dialogs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('candidate_id', sa.Integer(), nullable=False),
        sa.Column('vacancy_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['candidate_id'], ['candidates.id'], ),
        sa.ForeignKeyConstraint(['vacancy_id'], ['vacancies.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_dialogs_id'), 'dialogs', ['id'], unique=False)
    op.create_index('idx_dialog_candidate', 'dialogs', ['candidate_id'], unique=False)
    op.create_index('idx_dialog_vacancy', 'dialogs', ['vacancy_id'], unique=False)
    op.create_index('idx_dialog_status', 'dialogs', ['status'], unique=False)

    # Create messages table
    op.create_table('messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dialog_id', sa.Integer(), nullable=False),
        sa.Column('sender', sa.String(length=20), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('lang', sa.String(length=10), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['dialog_id'], ['dialogs.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_messages_id'), 'messages', ['id'], unique=False)
    op.create_index('idx_message_dialog', 'messages', ['dialog_id'], unique=False)
    op.create_index('idx_message_created', 'messages', ['created_at'], unique=False)

    # Create match_results table
    op.create_table('match_results',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('candidate_id', sa.Integer(), nullable=False),
        sa.Column('vacancy_id', sa.Integer(), nullable=False),
        sa.Column('score', sa.Float(), nullable=False),
        sa.Column('reasons_positive', sa.JSON(), nullable=True),
        sa.Column('reasons_negative', sa.JSON(), nullable=True),
        sa.Column('hard_blocks', sa.JSON(), nullable=True),
        sa.Column('clarified_answers', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['candidate_id'], ['candidates.id'], ),
        sa.ForeignKeyConstraint(['vacancy_id'], ['vacancies.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('candidate_id', 'vacancy_id', name='uq_match_candidate_vacancy')
    )
    op.create_index(op.f('ix_match_results_id'), 'match_results', ['id'], unique=False)
    op.create_index('idx_match_candidate', 'match_results', ['candidate_id'], unique=False)
    op.create_index('idx_match_vacancy', 'match_results', ['vacancy_id'], unique=False)
    op.create_index('idx_match_score', 'match_results', ['score'], unique=False)

    # Create reason_tags table
    op.create_table('reason_tags',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('match_result_id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(length=100), nullable=False),
        sa.Column('value', sa.String(length=255), nullable=False),
        sa.Column('severity', sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(['match_result_id'], ['match_results.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reason_tags_id'), 'reason_tags', ['id'], unique=False)
    op.create_index('idx_reason_match', 'reason_tags', ['match_result_id'], unique=False)
    op.create_index('idx_reason_key', 'reason_tags', ['key'], unique=False)
    op.create_index('idx_reason_severity', 'reason_tags', ['severity'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_reason_severity', table_name='reason_tags')
    op.drop_index('idx_reason_key', table_name='reason_tags')
    op.drop_index('idx_reason_match', table_name='reason_tags')
    op.drop_index(op.f('ix_reason_tags_id'), table_name='reason_tags')
    op.drop_table('reason_tags')
    op.drop_index('idx_match_score', table_name='match_results')
    op.drop_index('idx_match_vacancy', table_name='match_results')
    op.drop_index('idx_match_candidate', table_name='match_results')
    op.drop_index(op.f('ix_match_results_id'), table_name='match_results')
    op.drop_table('match_results')
    op.drop_index('idx_message_created', table_name='messages')
    op.drop_index('idx_message_dialog', table_name='messages')
    op.drop_index(op.f('ix_messages_id'), table_name='messages')
    op.drop_table('messages')
    op.drop_index('idx_dialog_status', table_name='dialogs')
    op.drop_index('idx_dialog_vacancy', table_name='dialogs')
    op.drop_index('idx_dialog_candidate', table_name='dialogs')
    op.drop_index(op.f('ix_dialogs_id'), table_name='dialogs')
    op.drop_table('dialogs')
    op.drop_index('idx_candidate_created', table_name='candidates')
    op.drop_index(op.f('ix_candidates_id'), table_name='candidates')
    op.drop_table('candidates')
    op.drop_index('idx_vacancy_created', table_name='vacancies')
    op.drop_index('idx_vacancy_employer', table_name='vacancies')
    op.drop_index(op.f('ix_vacancies_id'), table_name='vacancies')
    op.drop_table('vacancies')
    op.drop_index(op.f('ix_employer_profiles_id'), table_name='employer_profiles')
    op.drop_table('employer_profiles')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
