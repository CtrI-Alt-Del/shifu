from datetime import UTC, datetime

from shifu.identity.core.domain.entities import GuardianConsent
from shifu.identity.core.domain.enums import GuardianConsentStatus


class GuardianConsentFaker:
    @staticmethod
    def fake(
        *,
        account_id: str = '01JACCOUNT000000000000000001',
        guardian_email: str = 'guardian@example.com',
        status: GuardianConsentStatus = GuardianConsentStatus.REQUESTED,
        requested_at: datetime | None = None,
        revocation_token_hash: str = 'revocation-hash',  # noqa: S107 - fake hash.
        revocation_link_envelope: str | None = None,
    ) -> GuardianConsent:
        requested = requested_at or datetime(2026, 1, 1, tzinfo=UTC)
        authorized = status is GuardianConsentStatus.AUTHORIZED
        return GuardianConsent(
            id=account_id,
            account_id=account_id,
            guardian_email=guardian_email,
            status=status,
            requested_at=requested,
            updated_at=requested,
            authorized_at=requested if authorized else None,
            policy_version='1.1' if authorized else None,
            revocation_token_hash=revocation_token_hash if authorized else None,
            revocation_link_envelope=revocation_link_envelope,
        )
