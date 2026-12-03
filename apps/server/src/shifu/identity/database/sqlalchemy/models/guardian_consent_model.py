from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from shifu.shared.database.sqlalchemy.model import Model


class GuardianConsentModel(Model):
    __tablename__ = 'identity_guardian_consents'
    __table_args__ = (
        CheckConstraint(
            "status IN ('requested', 'authorized')",
            name='ck_identity_guardian_consents_status',
        ),
        CheckConstraint(
            "(status = 'requested' AND authorized_at IS NULL AND "
            'policy_version IS NULL AND revocation_token_hash IS NULL) OR '
            "(status = 'authorized' AND authorized_at IS NOT NULL AND "
            'policy_version IS NOT NULL AND revocation_token_hash IS NOT NULL)',
            name='ck_identity_guardian_consents_authorization',
        ),
        CheckConstraint(
            "revocation_link_envelope IS NULL OR status = 'authorized'",
            name='ck_identity_guardian_consents_envelope',
        ),
        Index(
            'uq_identity_guardian_consents_revocation_token_hash',
            'revocation_token_hash',
            unique=True,
            postgresql_where=text('revocation_token_hash IS NOT NULL'),
        ),
    )

    account_id: Mapped[str] = mapped_column(
        String(26),
        ForeignKey('identity_accounts.id', ondelete='CASCADE'),
        primary_key=True,
    )
    guardian_email: Mapped[str] = mapped_column(String(320), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    authorized_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    policy_version: Mapped[str | None] = mapped_column(String(16), nullable=True)
    revocation_token_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    revocation_link_envelope: Mapped[str | None] = mapped_column(Text, nullable=True)
