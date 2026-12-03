from enum import StrEnum


class AccountStatus(StrEnum):
    PENDING_CONFIRMATION = 'pending-confirmation'
    AWAITING_GUARDIAN = 'awaiting-guardian'
    ACTIVE = 'active'
    DELETED = 'deleted'
