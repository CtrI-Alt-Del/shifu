from datetime import datetime

from shifu.identity.core.domain.enums import GuardianConsentStatus
from shifu.identity.core.domain.errors import (
    GuardianConsentNotAllowedError,
    InvalidEmailError,
)
from shifu.shared.core.domain.entities import entity
from shifu.shared.core.domain.structures import EmailAddress


@entity
class GuardianConsent:
    """The guardian authorization of one teen account."""

    id: str
    account_id: str
    guardian_email: str
    status: GuardianConsentStatus
    requested_at: datetime
    updated_at: datetime
    authorized_at: datetime | None = None
    policy_version: str | None = None
    revocation_token_hash: str | None = None
    # Sealed confirmation still owed to Communication; only after authorization.
    revocation_link_envelope: str | None = None

    def __post_init__(self) -> None:
        self.guardian_email = EmailAddress.create(
            self.guardian_email, error_type=InvalidEmailError
        ).value
        authorization = (
            self.authorized_at,
            self.policy_version,
            self.revocation_token_hash,
        )
        if self.status is GuardianConsentStatus.AUTHORIZED:
            if any(value is None for value in authorization):
                raise GuardianConsentNotAllowedError
        elif any(
            value is not None
            for value in (*authorization, self.revocation_link_envelope)
        ):
            raise GuardianConsentNotAllowedError

    @classmethod
    def create(
        cls, account_id: str, guardian_email: str, requested_at: datetime
    ) -> 'GuardianConsent':
        return cls(
            id=account_id,
            account_id=account_id,
            guardian_email=guardian_email,
            status=GuardianConsentStatus.REQUESTED,
            requested_at=requested_at,
            updated_at=requested_at,
        )

    def change_guardian_email(self, guardian_email: str, changed_at: datetime) -> None:
        if self.status is not GuardianConsentStatus.REQUESTED:
            raise GuardianConsentNotAllowedError

        self.guardian_email = EmailAddress.create(
            guardian_email, error_type=InvalidEmailError
        ).value
        self.requested_at = changed_at
        self.updated_at = changed_at

    def authorize(
        self,
        authorized_at: datetime,
        policy_version: str,
        revocation_token_hash: str,
        revocation_link_envelope: str,
    ) -> None:
        if self.status is not GuardianConsentStatus.REQUESTED:
            raise GuardianConsentNotAllowedError

        self.status = GuardianConsentStatus.AUTHORIZED
        self.authorized_at = authorized_at
        self.policy_version = policy_version
        self.revocation_token_hash = revocation_token_hash
        self.revocation_link_envelope = revocation_link_envelope
        self.updated_at = authorized_at
