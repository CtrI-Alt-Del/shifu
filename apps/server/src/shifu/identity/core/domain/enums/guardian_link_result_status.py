from enum import StrEnum


class GuardianLinkResultStatus(StrEnum):
    VALID = 'valid'
    AUTHORIZED = 'authorized'
    REFUSED = 'refused'
    REVOKED = 'revoked'
    EXPIRED = 'expired'
    USED = 'used'
    INVALID = 'invalid'
