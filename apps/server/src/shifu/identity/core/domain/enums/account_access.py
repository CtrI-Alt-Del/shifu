from enum import StrEnum


class AccountAccess(StrEnum):
    ACTIVATION_ONLY = 'activation-only'
    GUARDIAN_PENDING = 'guardian-pending'
    PROTECTED = 'protected'
