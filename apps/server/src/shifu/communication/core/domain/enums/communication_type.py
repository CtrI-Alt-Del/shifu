from enum import StrEnum


class CommunicationType(StrEnum):
    ACCOUNT_CONFIRMATION = 'account-confirmation'
    PASSWORD_RECOVERY = 'password-recovery'
    ACCOUNT_ERASURE_ALERT = 'account-erasure-alert'
    GUARDIAN_AUTHORIZATION_REQUEST = 'guardian-authorization-request'
    GUARDIAN_AUTHORIZATION_CONFIRMATION = 'guardian-authorization-confirmation'
    ACCOUNT_CLOSURE_NOTICE = 'account-closure-notice'
