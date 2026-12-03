from enum import StrEnum


class AccountDeletionReason(StrEnum):
    USER_REQUESTED = 'user-requested'
    UNCONFIRMED_ACCOUNT_EXPIRED = 'unconfirmed-account-expired'
    GUARDIAN_REFUSED = 'guardian-refused'
    GUARDIAN_REVOKED = 'guardian-revoked'
    GUARDIAN_CONSENT_EXPIRED = 'guardian-consent-expired'
