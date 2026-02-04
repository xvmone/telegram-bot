import enum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)

from .base import Base


class ReferralStatus(enum.Enum):
    pending = "pending"
    real = "real"


class ContestState(enum.Enum):
    draft = "draft"
    active = "active"
    ended = "ended"


class BroadcastStatus(enum.Enum):
    pending = "pending"
    sent = "sent"
    failed = "failed"


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False, unique=True, index=True)
    username = Column(String(255), nullable=True)
    joined_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    subscribed_at = Column(DateTime(timezone=True), nullable=True)
    real_referrals = Column(Integer, nullable=False, server_default="0")
    pending_referrals = Column(Integer, nullable=False, server_default="0")


class Referrals(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True)
    referrer_id = Column(
        BigInteger,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
    )
    referred_user_id = Column(
        BigInteger,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
    )
    status = Column(
        Enum(ReferralStatus, name="referral_status"),
        nullable=False,
        server_default=ReferralStatus.pending.value,
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("referred_user_id", name="uq_referrals_referred_user"),
        UniqueConstraint(
            "referrer_id",
            "referred_user_id",
            name="uq_referrals_referrer_referred",
        ),
        CheckConstraint(
            "referrer_id != referred_user_id",
            name="ck_referrals_no_self_referral",
        ),
        Index("ix_referrals_referrer_id", "referrer_id"),
        Index("ix_referrals_status", "status"),
    )


class Contest(Base):
    __tablename__ = "contest"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    state = Column(
        Enum(ContestState, name="contest_state"),
        nullable=False,
        server_default=ContestState.draft.value,
        index=True,
    )
    starts_at = Column(DateTime(timezone=True), nullable=True)
    ends_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class ChannelRequirements(Base):
    __tablename__ = "channel_requirements"

    id = Column(Integer, primary_key=True)
    channel_id = Column(BigInteger, nullable=False)
    channel_username = Column(String(255), nullable=True)
    is_required = Column(Boolean, nullable=False, server_default="1")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class AdminActions(Base):
    __tablename__ = "admin_actions"

    id = Column(Integer, primary_key=True)
    admin_user_id = Column(BigInteger, nullable=False, index=True)
    action = Column(String(255), nullable=False)
    target_user_id = Column(BigInteger, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class BroadcastQueue(Base):
    __tablename__ = "broadcast_queue"

    id = Column(Integer, primary_key=True)
    message_text = Column(Text, nullable=False)
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(
        Enum(BroadcastStatus, name="broadcast_status"),
        nullable=False,
        server_default=BroadcastStatus.pending.value,
        index=True,
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Banlist(Base):
    __tablename__ = "banlist"

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False, unique=True, index=True)
    reason = Column(String(255), nullable=True)
    banned_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
