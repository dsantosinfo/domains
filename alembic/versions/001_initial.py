"""Initial migration - Create users, domain_searches, domain_results, and jobs tables."""

import uuid
from datetime import datetime
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all tables."""
    
    # Create users table
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False, default=uuid.uuid4),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("plan", sa.Enum("free", "pro", "enterprise", name="plantype"), nullable=False, default="free"),
        sa.Column("is_active", sa.Boolean(), nullable=False, default=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("daily_checks", sa.Integer(), nullable=False, default=0),
        sa.Column("daily_checks_reset_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    
    # Create domain_searches table
    op.create_table(
        "domain_searches",
        sa.Column("id", sa.UUID(), nullable=False, default=uuid.uuid4),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("keywords", sa.JSON(), nullable=False),
        sa.Column("tlds", sa.JSON(), nullable=True),
        sa.Column("options", sa.JSON(), nullable=True),
        sa.Column("total_domains", sa.Integer(), nullable=False, default=0),
        sa.Column("available_count", sa.Integer(), nullable=False, default=0),
        sa.Column("taken_count", sa.Integer(), nullable=False, default=0),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_domain_searches_id", "domain_searches", ["id"], unique=False)
    op.create_index("ix_domain_searches_user_id", "domain_searches", ["user_id"], unique=False)
    
    # Create domain_results table
    op.create_table(
        "domain_results",
        sa.Column("id", sa.UUID(), nullable=False, default=uuid.uuid4),
        sa.Column("search_id", sa.UUID(), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("status", sa.Enum("available", "taken", "premium", "error", name="domainstatus"), nullable=False),
        sa.Column("method", sa.String(length=50), nullable=True),
        sa.Column("checked_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["search_id"], ["domain_searches.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_domain_results_id", "domain_results", ["id"], unique=False)
    op.create_index("ix_domain_results_search_id", "domain_results", ["search_id"], unique=False)
    op.create_index("ix_domain_results_domain", "domain_results", ["domain"], unique=False)
    
    # Create jobs table
    op.create_table(
        "jobs",
        sa.Column("id", sa.UUID(), nullable=False, default=uuid.uuid4),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("task_type", sa.String(length=100), nullable=False),
        sa.Column("status", sa.Enum("pending", "processing", "done", "failed", name="jobstatus"), nullable=False, default="pending"),
        sa.Column("progress", sa.Integer(), nullable=False, default=0),
        sa.Column("result_data", sa.JSON(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_jobs_id", "jobs", ["id"], unique=False)
    op.create_index("ix_jobs_user_id", "jobs", ["user_id"], unique=False)
    op.create_index("ix_jobs_status", "jobs", ["status"], unique=False)


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table("jobs")
    op.drop_table("domain_results")
    op.drop_table("domain_searches")
    op.drop_table("users")
    
    # Drop enums
    op.execute("DROP TYPE IF EXISTS jobstatus")
    op.execute("DROP TYPE IF EXISTS domainstatus")
    op.execute("DROP TYPE IF EXISTS plantype")
