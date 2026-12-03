from enum import StrEnum


class AccountConfirmationResultStatus(StrEnum):
    ACTIVATED = 'activated'
    AWAITING_GUARDIAN = 'awaiting-guardian'
    EXPIRED = 'expired'
    USED = 'used'
    INVALID = 'invalid'
