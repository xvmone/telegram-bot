"""initial schema

Revision ID: 0001_initial
Revises: None
Create Date: 2025-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


referral_status = sa.Enum("pending", "real", name="referral_status")
contest_state = sa.Enum("draft", "active", "ended", name="contest_state")
broadcast_status = sa.Enum("pending", "sent", "failed", name="broadcast_status")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=255), nullable=True),
        sa.Column(
            "joined_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("subscribed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "real_referrals",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
        sa.Column(
            "pending_referrals",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
        sa.UniqueConstraint("user_id", name="uq_users_user_id"),
    )
    op.create_index("ix_users_user_id", "users", ["user_id"], unique=False)

    op.create_table(
        "referrals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("referrer_id", sa.BigInteger(), nullable=False),
        sa.Column("referred_user_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "status",
            referral_status,
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["referrer_id"],
            ["users.user_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["referred_user_id"],
            ["users.user_id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "referred_user_id",
            name="uq_referrals_referred_user",
        ),
        sa.UniqueConstraint(
            "referrer_id",
            "referred_user_id",
            name="uq_referrals_referrer_referred",
        ),
        sa.CheckConstraint(
            "referrer_id != referred_user_id",
            name="ck_referrals_no_self_referral",
        ),
    )
    op.create_index(
        "ix_referrals_referrer_id",
        "referrals",
        ["referrer_id"],
        unique=False,
    )
    op.create_index(
        "ix_referrals_status",
        "referrals",
        ["status"],
        unique=False,
    )

    op.create_table(
        "contest",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "state",
            contest_state,
            server_default="draft",
            nullable=False,
        ),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_contest_state", "contest", ["state"], unique=False)

    op.create_table(
        "channel_requirements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("channel_id", sa.BigInteger(), nullable=False),
        sa.Column("channel_username", sa.String(length=255), nullable=True),
        sa.Column(
            "is_required",
            sa.Boolean(),
            server_default="1",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "admin_actions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("admin_user_id", sa.BigInteger(), nullable=False),
        sa.Column("action", sa.String(length=255), nullable=False),
        sa.Column("target_user_id", sa.BigInteger(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_admin_actions_admin_user_id",
        "admin_actions",
        ["admin_user_id"],
        unique=False,
    )

    op.create_table(
        "broadcast_queue",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("message_text", sa.Text(), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "status",
            broadcast_status,
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_broadcast_queue_status",
        "broadcast_queue",
        ["status"],
        unique=False,
    )

    op.create_table(
        "banlist",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.Column(
            "banned_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.UniqueConstraint("user_id", name="uq_banlist_user_id"),
    )
    op.create_index("ix_banlist_user_id", "banlist", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_banlist_user_id", table_name="banlist")
    op.drop_table("banlist")
    op.drop_index("ix_broadcast_queue_status", table_name="broadcast_queue")
    op.drop_table("broadcast_queue")
    op.drop_index("ix_admin_actions_admin_user_id", table_name="admin_actions")
    op.drop_table("admin_actions")
    op.drop_table("channel_requirements")
    op.drop_index("ix_contest_state", table_name="contest")
    op.drop_table("contest")
    op.drop_index("ix_referrals_status", table_name="referrals")
    op.drop_index("ix_referrals_referrer_id", table_name="referrals")
    op.drop_table("referrals")
    op.drop_index("ix_users_user_id", table_name="users")
    op.drop_table("users")
    broadcast_status.drop(op.get_bind(), checkfirst=True)
    contest_state.drop(op.get_bind(), checkfirst=True)
    referral_status.drop(op.get_bind(), checkfirst=True)
