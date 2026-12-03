from shifu.identity.core.domain.errors import GuardianConsentNotAllowedError
from shifu.identity.core.domain.structures import GuardianConsentStatusResult
from shifu.identity.core.interfaces import ActionTokenProvider, IdentityDatabase
from shifu.identity.core.use_cases.guardian_request_window import (
    GuardianRequestWindow,
)
from shifu.shared.core.interfaces import ClockProvider


class GetGuardianConsentStatusUseCase:
    def __init__(
        self,
        identity_database: IdentityDatabase,
        clock_provider: ClockProvider,
        pending_confirmation_handle_provider: ActionTokenProvider,
    ) -> None:
        self._identity_database = identity_database
        self._clock_provider = clock_provider
        self._pending_confirmation_handle_provider = (
            pending_confirmation_handle_provider
        )

    def execute(self, pending_handle: str) -> GuardianConsentStatusResult:
        handle_hash = self._pending_confirmation_handle_provider.hash(pending_handle)
        now = self._clock_provider.now()

        with self._identity_database.transaction() as repositories:
            tokens = repositories.account_action_tokens
            account_id = (
                tokens.find_email_confirmation_account_id_by_pending_handle_hash(
                    handle_hash
                )
            )
            if account_id is None:
                return GuardianConsentStatusResult(
                    state='not-requested',
                    guardian_email=None,
                    retry_after_seconds=0,
                    sends_remaining=0,
                )

            account = repositories.accounts.find_by_id(account_id)
            if account is None or not account.is_awaiting_guardian(now):
                raise GuardianConsentNotAllowedError

            consent = repositories.guardian_consents.find_by_account_id(account_id)
            retry_after = GuardianRequestWindow.cooldown_seconds(
                repositories, account_id, now
            )
            remaining = GuardianRequestWindow.sends_remaining(
                repositories, account_id, now
            )
            if consent is None:
                return GuardianConsentStatusResult(
                    state='not-requested',
                    guardian_email=None,
                    retry_after_seconds=retry_after,
                    sends_remaining=remaining,
                )
            return GuardianConsentStatusResult(
                state='cooldown' if retry_after else 'sent',
                guardian_email=consent.guardian_email,
                retry_after_seconds=retry_after,
                sends_remaining=remaining,
            )
