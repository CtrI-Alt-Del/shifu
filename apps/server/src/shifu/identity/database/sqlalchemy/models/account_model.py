from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from shifu.shared.database.sqlalchemy.model import Model


class AccountModel(Model):
    __tablename__ = 'identity_accounts'
    __table_args__ = (
        CheckConstraint(
            '(retained_session_id IS NULL AND retained_session_access_version IS NULL) OR '
            "(retained_session_id IS NOT NULL AND retained_session_id <> '' AND "
            'retained_session_access_version IS NOT NULL AND '
            'retained_session_access_version > 0 AND retained_session_access_version < access_version)',
            name='ck_identity_accounts_retained_session',
        ),
        CheckConstraint(
            "appearance IN ('dark', 'light', 'system')",
            name='ck_identity_accounts_appearance',
        ),
        CheckConstraint(
            "age_range IN ('adult', 'teen')",
            name='ck_identity_accounts_age_range',
        ),
        CheckConstraint(
            '(age_range IS NULL AND privacy_policy_accepted_at IS NULL AND '
            'privacy_policy_version IS NULL) OR '
            '(age_range IS NOT NULL AND privacy_policy_accepted_at IS NOT NULL AND '
            'privacy_policy_version IS NOT NULL)',
            name='ck_identity_accounts_privacy_acceptance',
        ),
        Index(
            'uq_identity_accounts_active_email',
            'email',
            unique=True,
            postgresql_where=text('deleted_at IS NULL'),
        ),
    )

    id: Mapped[str] = mapped_column(String(26), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    access_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retained_session_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    retained_session_access_version: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    time_zone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    appearance: Mapped[str] = mapped_column(
        String(16), nullable=False, server_default='system'
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    deletion_reason: Mapped[str | None] = mapped_column(String(64), nullable=True)
    age_range: Mapped[str | None] = mapped_column(String(16), nullable=True)
    privacy_policy_accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    privacy_policy_version: Mapped[str | None] = mapped_column(
        String(16), nullable=True
    )
