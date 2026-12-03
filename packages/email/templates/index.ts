export { EmailLayout } from './email-layout.js'
export type { EmailLayoutProps } from './email-layout.js'

export {
  ACCOUNT_ERASURE_ALERT_SUBJECT,
  ACCOUNT_ERASURE_ALERT_TEXT,
  AccountErasureAlertEmail,
  renderAccountErasureAlertEmail,
} from './identity/account-erasure-alert-email.js'
export type { AccountErasureAlertEmailProps } from './identity/account-erasure-alert-email.js'

export {
  ACCOUNT_CONFIRMATION_SUBJECT,
  AccountConfirmationEmail,
  renderAccountConfirmationEmail,
} from './identity/account-confirmation-email.js'
export type { AccountConfirmationEmailProps } from './identity/account-confirmation-email.js'

export {
  PASSWORD_RECOVERY_SUBJECT,
  PasswordRecoveryEmail,
  renderPasswordRecoveryEmail,
} from './identity/password-recovery-email.js'
export type { PasswordRecoveryEmailProps } from './identity/password-recovery-email.js'

export {
  GUARDIAN_AUTHORIZATION_REQUEST_SUBJECT,
  GuardianAuthorizationRequestEmail,
  renderGuardianAuthorizationRequestEmail,
} from './identity/guardian-authorization-request-email.js'
export type { GuardianAuthorizationRequestEmailProps } from './identity/guardian-authorization-request-email.js'

export {
  GUARDIAN_AUTHORIZATION_CONFIRMATION_SUBJECT,
  GuardianAuthorizationConfirmationEmail,
  renderGuardianAuthorizationConfirmationEmail,
} from './identity/guardian-authorization-confirmation-email.js'
export type { GuardianAuthorizationConfirmationEmailProps } from './identity/guardian-authorization-confirmation-email.js'

export {
  ACCOUNT_CLOSURE_NOTICE_SUBJECT,
  AccountClosureNoticeEmail,
  renderAccountClosureNoticeEmail,
} from './identity/account-closure-notice-email.js'
export type { AccountClosureNoticeEmailProps } from './identity/account-closure-notice-email.js'
