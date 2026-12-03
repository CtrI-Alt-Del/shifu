from datetime import datetime, timedelta
from typing import ClassVar

from shifu.identity.core.domain.entities import (
    Account,
    AccountActionToken,
    GuardianConsent,
)
from shifu.identity.core.domain.enums import (
    AccountActionTokenCancellationReason,
    AccountActionTokenDeliveryStatus,
    AccountActionTokenStatus,
    AccountActionTokenType,
    DeliveryQueueStatus,
)
from shifu.identity.core.domain.errors import (
    GuardianConsentNotAllowedError,
    GuardianEmailMatchesAccountError,
    InvalidEmailError,
)
from shifu.identity.core.domain.events import (
    AccountActionTokenCancelledEvent,
    AccountActionTokenCancelledPayload,
)
from shifu.identity.core.domain.structures import (
    GuardianConsentRequest,
    GuardianConsentRequestResult,
)
from shifu.identity.core.interfaces import (
    ActionTokenProvider,
    GuardianAuthorizationDelivery,
    GuardianConsentDeliveryGateway,
    IdentityDatabase,
    IdentityDatabaseRepositories,
)
from shifu.identity.core.use_cases.guardian_request_window import (
    GuardianRequestWindow,
)
from shifu.shared.core.domain.structures import EmailAddress
from shifu.shared.core.interfaces import ClockProvider, IdentifierProvider


class RequestGuardianConsentUseCase:
    LINK_LIFETIME: ClassVar[timedelta] = timedelta(days=7)

    def __init__(
        self,
        identity_database: IdentityDatabase,
        id_provider: IdentifierProvider,
        clock_provider: ClockProvider,
        action_token_provider: ActionTokenProvider,
        pending_confirmation_handle_provider: ActionTokenProvider,
        delivery_gateway: GuardianConsentDeliveryGateway,
    ) -> None:
        self._identity_database = identity_database
        self._id_provider = id_provider
        self._clock_provider = clock_provider
        self._action_token_provider = action_token_provider
        self._pending_confirmation_handle_provider = (
            pending_confirmation_handle_provider
        )
        self._delivery_gateway = delivery_gateway

    def execute(self, request: GuardianConsentRequest) -> GuardianConsentRequestResult:
        guardian_email = EmailAddress.create(
            request.guardian_email, error_type=InvalidEmailError
        ).value
        outcome = self._issue(request.pending_handle, guardian_email)
        if isinstance(outcome, GuardianConsentRequestResult):
            return outcome

        retry_after = int(GuardianRequestWindow.COOLDOWN.total_seconds())
        result = self._delivery_gateway.queue_authorization_request(outcome)
        if result.status is DeliveryQueueStatus.QUEUED:
            return GuardianConsentRequestResult(
                result='sent', retry_after_seconds=retry_after
            )

        self._record_unavailable_delivery(outcome.identity_action_token_id)
        return GuardianConsentRequestResult(
            result='delivery-unavailable', retry_after_seconds=retry_after
        )

    def _issue(
        self, pending_handle: str, guardian_email: str
    ) -> GuardianAuthorizationDelivery | GuardianConsentRequestResult:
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
                # The same neutral answer the other pending endpoints give.
                return GuardianConsentRequestResult(
                    result='sent',
                    retry_after_seconds=int(
                        GuardianRequestWindow.COOLDOWN.total_seconds()
                    ),
                )

            # The row lock serializes concurrent requests of the same account.
            account = repositories.accounts.find_by_id_for_update(account_id)
            if account is None or not account.is_awaiting_guardian(now):
                raise GuardianConsentNotAllowedError
            if guardian_email.casefold() == account.email.casefold():
                raise GuardianEmailMatchesAccountError

            refusal = self._refusal(repositories, account_id, now)
            if refusal is not None:
                return refusal

            self._invalidate_previous_links(repositories, account_id, now)
            self._save_consent(repositories, account_id, guardian_email, now)
            return self._add_link(repositories, account, guardian_email, now)

    @staticmethod
    def _refusal(
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> GuardianConsentRequestResult | None:
        retry_after = GuardianRequestWindow.cooldown_seconds(
            repositories, account_id, now
        )
        if retry_after:
            return GuardianConsentRequestResult(
                result='cooldown', retry_after_seconds=retry_after
            )
        if GuardianRequestWindow.sends_remaining(repositories, account_id, now) == 0:
            return GuardianConsentRequestResult(
                result='limit-reached',
                retry_after_seconds=GuardianRequestWindow.limit_seconds(
                    repositories, account_id, now
                ),
            )
        return None

    @staticmethod
    def _invalidate_previous_links(
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        now: datetime,
    ) -> None:
        tokens = repositories.account_action_tokens
        for token in tokens.find_many_pending_by_account_id_and_type(
            account_id, AccountActionTokenType.GUARDIAN_AUTHORIZATION
        ):
            token.invalidate(now)
            tokens.update(token)
            if token.communication_id is None:
                continue
            repositories.events.add(
                AccountActionTokenCancelledEvent(
                    payload=AccountActionTokenCancelledPayload(
                        communication_id=token.communication_id,
                        identity_action_token_id=token.id,
                        reason=AccountActionTokenCancellationReason.REISSUED,
                    )
                )
            )

    @staticmethod
    def _save_consent(
        repositories: IdentityDatabaseRepositories,
        account_id: str,
        guardian_email: str,
        now: datetime,
    ) -> None:
        consent = repositories.guardian_consents.find_by_account_id(account_id)
        if consent is None:
            repositories.guardian_consents.add(
                GuardianConsent.create(account_id, guardian_email, now)
            )
            return
        consent.change_guardian_email(guardian_email, now)
        repositories.guardian_consents.update(consent)

    def _add_link(
        self,
        repositories: IdentityDatabaseRepositories,
        account: Account,
        guardian_email: str,
        now: datetime,
    ) -> GuardianAuthorizationDelivery:
        token_id = self._id_provider.generate()
        communication_id = self._id_provider.generate()
        authorization_token = self._action_token_provider.generate()
        expires_at = now + self.LINK_LIFETIME
        repositories.account_action_tokens.add(
            AccountActionToken(
                id=token_id,
                account_id=account.id,
                type=AccountActionTokenType.GUARDIAN_AUTHORIZATION,
                status=AccountActionTokenStatus.PENDING,
                token_hash=self._action_token_provider.hash(authorization_token),
                issued_at=now,
                expires_at=expires_at,
                updated_at=now,
                communication_id=communication_id,
            )
        )
        return GuardianAuthorizationDelivery(
            communication_id=communication_id,
            identity_action_token_id=token_id,
            account_id=account.id,
            guardian_email=guardian_email,
            display_name=account.display_name,
            authorization_token=authorization_token,
            expires_at=expires_at,
        )

    def _record_unavailable_delivery(self, identity_action_token_id: str) -> None:
        recorded_at = self._clock_provider.now()
        with self._identity_database.transaction() as repositories:
            tokens = repositories.account_action_tokens
            token = tokens.find_by_id(identity_action_token_id)
            if token is not None and token.record_delivery_status(
                AccountActionTokenDeliveryStatus.DELIVERY_UNAVAILABLE, recorded_at
            ):
                tokens.update(token)
