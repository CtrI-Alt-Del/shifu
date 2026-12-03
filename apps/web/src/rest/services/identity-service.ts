import type { AccountAppearance } from '@/core/identity/account-appearance'
import type { RestClient } from '@/core/shared/interfaces/rest-client'
import type { RestResponse } from '@/core/shared/responses/rest-response'

export type IdentityProfile = {
  account_id: string
  display_name: string
  email: string
  time_zone: string | null
  appearance: AccountAppearance
  status: string
  created_at: string
  confirmed_at: string | null
}

export type IdentityAuthentication = {
  profile: IdentityProfile
  access: 'protected' | 'activation-only' | 'guardian-pending'
  access_version: number
  pending_handle?: string
}

export type CurrentIdentitySession = {
  account_id: string
  display_name: string
  time_zone: string | null
  appearance: AccountAppearance
}

export type AccountErasureResult = {
  state: 'closed'
  closed_at: string
  erasure: 'pending' | 'completed'
}

export type AccountErasureTarget = {
  account_id: string
  erasure_id: string
}

export type BrowserDataCapabilityStatus = {
  state: 'active' | 'revoked'
}

export type PendingConfirmationStatus = {
  state: 'ready' | 'cooldown' | 'delivery_issue'
  retry_after_seconds: number | null
}

export type ResendConfirmationResult = {
  result: 'accepted' | 'cooldown'
  retry_after_seconds: number | null
}

export type PasswordRecoveryStatus = {
  state: 'ready' | 'cooldown' | 'delivery_issue'
  retry_after_seconds: number | null
}

export type PasswordRecoveryRequestResult = {
  recovery_handle: string
  is_decoy: boolean
}

export type PasswordResetResult =
  | {
      result: 'reset'
      account_id: string
      requires_email_confirmation: boolean
    }
  | { result: 'expired' | 'used' | 'invalid' }

export type PasswordResetLinkStatus = {
  result: 'valid' | 'expired' | 'used' | 'invalid'
}

type ConfirmedIdentityAccount = {
  profile: Pick<IdentityProfile, 'account_id' | 'display_name' | 'email' | 'time_zone'>
  access_version: number
}

export type EmailConfirmationResult =
  | (ConfirmedIdentityAccount & { result: 'activated' })
  | (ConfirmedIdentityAccount & { result: 'awaiting-guardian' })
  | { result: 'expired' | 'used' | 'invalid' }

export type IdentityService = ReturnType<typeof IdentityService>

export const IdentityService = (restClient: RestClient) => {
  return {
    async validateCredentials(
      email: string,
      password: string,
    ): Promise<IdentityAuthentication> {
      const response = await restClient.post<IdentityAuthentication>(
        '/identity/sign-in',
        { email, password },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async getCurrentSession(accessToken: string): Promise<CurrentIdentitySession> {
      const response = await restClient.get<CurrentIdentitySession>('/identity/session', {
        headers: { Authorization: `Bearer ${accessToken}` },
      })

      if (response.isFailure) response.throwError()

      return response.body
    },

    async getAccountProfile(accessToken: string): Promise<IdentityProfile> {
      const response = await restClient.get<IdentityProfile>('/identity/accounts/me', {
        headers: { Authorization: `Bearer ${accessToken}` },
      })
      if (response.isFailure) response.throwError()
      return response.body
    },
    async exportAccountData(
      accessToken: string,
      signal?: AbortSignal,
    ): Promise<RestResponse<Blob>> {
      const response = await restClient.getFile('/identity/accounts/me/data-export', {
        headers: { Authorization: `Bearer ${accessToken}` },
        signal,
      })
      if (response.isFailure) response.throwError()
      return response
    },
    async updateAccountProfile(
      accessToken: string,
      input: { displayName: string; timeZone: string; appearance: AccountAppearance },
    ): Promise<IdentityProfile> {
      const response = await restClient.patch<IdentityProfile>(
        '/identity/accounts/me',
        {
          display_name: input.displayName,
          time_zone: input.timeZone,
          appearance: input.appearance,
        },
        { headers: { Authorization: `Bearer ${accessToken}` } },
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async changeAccountPassword(
      accessToken: string,
      input: { currentPassword: string; newPassword: string },
    ): Promise<{ changed: true }> {
      const response = await restClient.post<{ changed: true }>(
        '/identity/accounts/me/password',
        {
          current_password: input.currentPassword,
          new_password: input.newPassword,
        },
        { headers: { Authorization: `Bearer ${accessToken}` } },
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async deleteAccount(
      accessToken: string,
      input: { erasureId: string; currentPassword: string; confirmed: true },
    ): Promise<AccountErasureResult> {
      const response = await restClient.post<AccountErasureResult>(
        '/identity/account-deletions',
        {
          erasure_id: input.erasureId,
          current_password: input.currentPassword,
          confirmed: input.confirmed,
        },
        { headers: { Authorization: `Bearer ${accessToken}` } },
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async getInternalAccountErasureStatus(
      erasureId: string,
    ): Promise<AccountErasureResult> {
      const response = await restClient.get<AccountErasureResult>(
        `/identity/internal/account-erasures/${encodeURIComponent(erasureId)}/status`,
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async getInternalAccountErasureTarget(
      erasureId: string,
    ): Promise<AccountErasureTarget> {
      const response = await restClient.get<AccountErasureTarget>(
        `/identity/internal/account-erasures/${encodeURIComponent(erasureId)}/target`,
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async acknowledgeAccountErasure(erasureId: string): Promise<void> {
      const response = await restClient.post<void>(
        `/identity/internal/account-erasures/${encodeURIComponent(erasureId)}/acknowledgements`,
        { participant: 'identity-bff' },
      )
      if (response.isFailure) response.throwError()
    },
    async issueBrowserDataCapability(
      accessToken: string,
    ): Promise<{ capability: string }> {
      const response = await restClient.post<{ capability: string }>(
        '/identity/browser-data-capabilities',
        {},
        { headers: { Authorization: `Bearer ${accessToken}` } },
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async validateBrowserDataCapability(
      capability: string,
    ): Promise<BrowserDataCapabilityStatus> {
      const response = await restClient.post<BrowserDataCapabilityStatus>(
        '/identity/browser-data-validations',
        { capability },
      )
      if (response.isFailure) response.throwError()
      return response.body
    },
    async admitAccountActivity(
      accountId: string,
      accessVersion: number,
      sessionId?: string,
    ): Promise<void> {
      const response = await restClient.post<void>(
        '/identity/internal/account-activity-admissions',
        {
          account_id: accountId,
          access_version: accessVersion,
          ...(sessionId ? { session_id: sessionId } : {}),
        },
      )
      if (response.isFailure) response.throwError()
    },
    async publishMainPageEntered(accessToken: string): Promise<void> {
      const response = await restClient.post<void>(
        '/identity/main-page-entries',
        undefined,
        { headers: { Authorization: `Bearer ${accessToken}` } },
      )

      if (response.isFailure) response.throwError()
    },

    async registerAccount(input: {
      displayName: string
      email: string
      password: string
      ageRange: 'adult' | 'teen'
      privacyPolicyAccepted: true
      privacyPolicyVersion: string
    }) {
      const response = await restClient.post<{
        result: 'pending'
        pending_handle: string
        is_decoy: boolean
      }>('/identity/registrations', {
        display_name: input.displayName,
        email: input.email,
        password: input.password,
        age_range: input.ageRange,
        privacy_policy_accepted: input.privacyPolicyAccepted,
        privacy_policy_version: input.privacyPolicyVersion,
      })

      if (response.isFailure) response.throwError()

      return response.body
    },

    async getPendingConfirmationStatus(pendingHandle: string) {
      const response = await restClient.post<PendingConfirmationStatus>(
        '/identity/pending-confirmations/status',
        { pending_handle: pendingHandle },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async resendConfirmation(pendingHandle: string) {
      const response = await restClient.post<ResendConfirmationResult>(
        '/identity/pending-confirmations/resend',
        { pending_handle: pendingHandle },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async confirmEmail(token: string) {
      const response = await restClient.post<EmailConfirmationResult>(
        '/identity/email-confirmations',
        { token },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async requestPasswordRecovery(email: string) {
      const response = await restClient.post<PasswordRecoveryRequestResult>(
        '/identity/password-recovery-requests',
        { email },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async getPasswordRecoveryStatus(recoveryHandle: string) {
      const response = await restClient.post<PasswordRecoveryStatus>(
        '/identity/password-recoveries/status',
        { recovery_handle: recoveryHandle },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async retryPasswordRecovery(recoveryHandle: string) {
      const response = await restClient.post<PasswordRecoveryRequestResult>(
        '/identity/password-recoveries/retry',
        { recovery_handle: recoveryHandle },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async resetPassword(token: string, password: string, passwordConfirmation: string) {
      const response = await restClient.post<PasswordResetResult>(
        '/identity/password-resets',
        {
          password,
          password_confirmation: passwordConfirmation,
          token,
        },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async getPasswordResetLinkStatus(token: string) {
      const response = await restClient.post<PasswordResetLinkStatus>(
        '/identity/password-reset-links/status',
        { token },
      )

      if (response.isFailure) response.throwError()

      return response.body
    },

    async verifyPendingConfirmationContext(
      pendingHandle: string,
      accountId: string,
    ): Promise<boolean> {
      const response = await restClient.post<{ valid: boolean }>(
        '/identity/pending-confirmations/validate',
        { account_id: accountId, pending_handle: pendingHandle },
      )

      if (response.isFailure) response.throwError()

      return response.body.valid
    },
  }
}
