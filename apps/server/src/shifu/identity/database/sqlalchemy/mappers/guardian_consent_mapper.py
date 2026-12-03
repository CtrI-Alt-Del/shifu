from shifu.identity.core.domain.entities import GuardianConsent
from shifu.identity.core.domain.enums import GuardianConsentStatus
from shifu.identity.database.sqlalchemy.models import GuardianConsentModel


class GuardianConsentMapper:
    @staticmethod
    def to_domain(model: GuardianConsentModel) -> GuardianConsent:
        return GuardianConsent(
            id=model.account_id,
            account_id=model.account_id,
            guardian_email=model.guardian_email,
            status=GuardianConsentStatus(model.status),
            requested_at=model.requested_at,
            updated_at=model.updated_at,
            authorized_at=model.authorized_at,
            policy_version=model.policy_version,
            revocation_token_hash=model.revocation_token_hash,
            revocation_link_envelope=model.revocation_link_envelope,
        )

    @staticmethod
    def to_model(consent: GuardianConsent) -> GuardianConsentModel:
        return GuardianConsentModel(
            account_id=consent.account_id,
            guardian_email=consent.guardian_email,
            status=consent.status.value,
            requested_at=consent.requested_at,
            updated_at=consent.updated_at,
            authorized_at=consent.authorized_at,
            policy_version=consent.policy_version,
            revocation_token_hash=consent.revocation_token_hash,
            revocation_link_envelope=consent.revocation_link_envelope,
        )
